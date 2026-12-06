"""Fairness review of the website model and the full model (Phase 4). The test split is never loaded.

Run from the repo root (needs the Phase 2 features and the Phase 3 results):
    python -m src.explain.fairness                 # website model, about 4 minutes
    python -m src.explain.fairness --model full    # full model, about 45 minutes or more; can be resumed

The text below describes the website review. The full model review works in the same way, with the
differences listed under "Full model".

Method
- Data: train + validation rows. Every prediction comes from 5-fold cross-validation, so no model
  scores a row it was trained on. A small part of each training fold is used only for early stopping.
- Calibration and cut-offs are learned on the other folds' applicants with no bureau record, then
  applied to the held-out fold. All results are for applicants with no record. They come from models
  like the website model, retrained in each fold, not from the saved website model itself.
- XGBoost settings are the website model's chosen settings. They are not tuned again, so they may
  suit the current features slightly better than the alternatives.

Measures for each group
- within_limit: share of people at or below the trial approval limit.
- good_within_limit: the same share among people who repaid. This asks whether good payers get the
  same chance ("equal opportunity").
- high_risk and good_high_risk: share in the "high" level (the riskiest 10%), among everyone and among
  good payers. When this review first ran, the website recommended declining for this level. Since
  decision 10 (30 Nov 2026), it recommends employee review.
- pd_gap: average predicted PD minus the actual default rate. Above 0 means the model overstates the
  group's risk; below 0 means it understates it.
- default_within_limit and auc: the default rate below the limit, and how well the model ranks people
  in that group.
When groups default at different rates, these measures cannot normally all be equal at once, so we
report them side by side. Ratios below 0.8 are flagged as a screening signal only. This comes from a
US guideline for employment selection; it is not an Egyptian rule and does not prove unfairness.

Alternatives (chosen before seeing results)
- no_family_status, no_age, no_age_no_family: leave the question(s) out.
- age_from_30: treat everyone under 30 as 30, so younger people are not penalised further for age.
- tenure_for_age: no age or family status; years in the job become a share of the years since age 18,
  so young people are not penalised for having had less time to build a work history.
- young_calibration: the current model with a separate calibration adjustment for ages 20-24 and 25-29.
Gender is never used in a model, calibration or cut-off.

Rules for recommending a change (fixed before seeing results). An alternative must pass all of them:
1. no-record AUC falls by no more than 0.005;
2. the approved group's default rate is at most 0.25 percentage points above the benchmark;
3. the share of good payers aged 20-29 within the limit rises by at least 5 points;
4. the difference between women and men among good payers within the limit grows by at most 1 point;
5. no age band's risk is understated by more than 1.5 points.
If none passes, keep the current model and manage the gaps through review and monitoring. Either way,
the team decides; this script never changes the website model.

Full model (CatBoost, 45 features), with everything fixed before its results were seen
- It is not used on the website, so "high" only means the riskiest 10%; nothing is recommended for it.
- Region ratings are inputs here. Decision 7 kept age and region as inputs on condition that their
  effects are checked in this phase.
- Alternatives: no_family_status, no_age (without AGE_YEARS and EMPLOYED_TO_AGE, which contains age),
  no_region (without the region ratings and REGION_POPULATION_RELATIVE) and young_calibration.
- The same rules apply, with two differences. Rule 3 checks the group the alternative is meant to
  help: for no_region, good payers in the weakest-rated regions (rating 3) instead of those aged
  20-29. Rule 6 is added: no region rating's risk is understated by more than 1.5 points.
- Predictions for each fold are saved in models/ (git-ignored), so an interrupted run can continue.

Outputs: reports/fairness_groups.csv, reports/fairness_variants.csv and reports/fairness_review.json.
The full model's files have the same names, starting with fairness_full_.
"""

from __future__ import annotations

import argparse
import json
import time

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold, train_test_split
import pyarrow.parquet as pq

from src.config import REPORTS_DIR, SEED, set_seed
from src.features.build import FEATURES_PATH
from src.features.engineer import real_feature_columns
from src.features.website import HOME_CREDIT_COLUMNS, from_home_credit
from src.models.evaluate import cutoff_for_default_rate, wilson_interval
from src.models.gbm import fit_model, predict_pd
from src.models import gbm
from src.models.train import HIGH_RISK_SHARE, SELECTION_PATH, data_stamp, log, saved_step, stop_if_disk_is_low

N_FOLDS = 5
STOPPING_SHARE = 0.10
N_BOOT = 300
SCREENING_RATIO = 0.8
VARIANTS = ["current", "no_family_status", "no_age", "no_age_no_family", "age_from_30", "tenure_for_age",
            "young_calibration"]
GROUPS = ["gender", "age_band", "family_status", "region_rating", "young_men"]
RULES = {
    "max_auc_loss": 0.005,
    "max_default_above_benchmark": 0.0025,
    "min_young_good_gain": 0.05,
    "max_gender_gap_growth": 0.01,
    "max_age_band_understatement": 0.015,
}

# Full model only
FULL_VARIANTS = ["current", "no_family_status", "no_age", "no_region", "young_calibration"]
FULL_DROPS = {
    "no_family_status": ["NAME_FAMILY_STATUS"],
    "no_age": ["AGE_YEARS", "EMPLOYED_TO_AGE"],
    "no_region": ["REGION_RATING_CLIENT", "REGION_RATING_CLIENT_W_CITY", "REGION_POPULATION_RELATIVE"],
}
WEAKEST_REGION = "3"
FULL_RULES = {**RULES, "max_region_understatement": 0.015}


# ---------------------------------------------------------------- data and alternatives

def load_development(full: bool = False) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Train + validation only: (labels and groups, website features), or all 45 features if `full`."""
    needed = {*HOME_CREDIT_COLUMNS, "SPLIT", "TARGET", "THIN_FILE", "FAIR_GENDER", "FAIR_AGE_BAND",
              "FAIR_REGION_RATING"}
    real = real_feature_columns(pd.DataFrame(columns=pq.read_schema(FEATURES_PATH).names)) if full else []
    columns = sorted(needed | set(real))
    df = pd.read_parquet(FEATURES_PATH, columns=columns, filters=[("SPLIT", "in", ["train", "valid"])])
    df = df.reset_index(drop=True)
    if not df["SPLIT"].isin(["train", "valid"]).all():
        raise RuntimeError("the fairness review must never load the test split")
    features = from_home_credit(df)
    info = pd.DataFrame({
        "y": df["TARGET"].astype(int),
        "thin": df["THIN_FILE"] == 1,
        "gender": df["FAIR_GENDER"].astype(object),
        "age_band": df["FAIR_AGE_BAND"].astype(object),
        "family_status": features["FAMILY_STATUS"].astype(object),
        "region_rating": df["FAIR_REGION_RATING"].astype(object),
        "under_25": df["AGE_YEARS"] < 25,
        "age_25_29": df["AGE_YEARS"].between(25, 30, inclusive="left"),
    })
    young = info["under_25"] | info["age_25_29"]
    info["young_men"] = np.where(young & (info["gender"] == "M"), "men 20-29",
                                 np.where(young & (info["gender"] == "F"), "women 20-29", None))
    if full:
        for column in real:
            if df[column].dtype == "float64":
                df[column] = df[column].astype("float32")  # the same precision as in training
        features = df[real]  # the same columns, in the same order, as in training
    return info, features


def variant_features(features: pd.DataFrame, variant: str, full: bool = False) -> pd.DataFrame:
    if full:
        return features.drop(columns=FULL_DROPS.get(variant, []))
    X = features.copy()
    if variant in ("no_family_status", "no_age_no_family", "tenure_for_age"):
        X = X.drop(columns="FAMILY_STATUS")
    if variant == "age_from_30":
        X["AGE"] = X["AGE"].clip(lower=30)
    if variant == "tenure_for_age":
        adult_years = (X["AGE"] - 18).clip(lower=1)
        X["YEARS_EMPLOYED"] = (X["YEARS_EMPLOYED"] / adult_years).clip(0, 1).astype("float32")
    if variant in ("no_age", "no_age_no_family", "tenure_for_age"):
        X = X.drop(columns="AGE")
    return X


# ---------------------------------------------------------------- cross-validated results

def out_of_fold_pd(X: pd.DataFrame, y: pd.Series, folds: list, params: dict, seed: int,
                   library: str = "xgboost", save_as: str | None = None) -> np.ndarray:
    """One prediction per row, from a model that did not train on it. `save_as` saves each fold."""
    predictions = np.full(len(y), np.nan)
    for k, (train_rows, held_out) in enumerate(folds):
        def run() -> np.ndarray:
            start = time.perf_counter()
            fit_rows, stop_rows = train_test_split(train_rows, test_size=STOPPING_SHARE,
                                                   stratify=y.iloc[train_rows], random_state=seed)
            model = fit_model(library, params, X.iloc[fit_rows], y.iloc[fit_rows],
                              X.iloc[stop_rows], y.iloc[stop_rows], seed)
            result = predict_pd(model, X.iloc[held_out], library)
            if save_as:
                log(f"  {save_as}, fold {k + 1} of {len(folds)}: {time.perf_counter() - start:.0f}s")
            return result

        if save_as:
            settings = {"params": params, "seed": seed, "library": library, "features": list(X.columns), "fold": k,
                        "folds": len(folds), "stopping": STOPPING_SHARE, "data": data_stamp(),
                        "rounds": [gbm.MAX_ROUNDS, gbm.EARLY_STOP],
                        "model": str(gbm.make_model(library, params, seed).get_params())}
            predictions[held_out] = saved_step(f"{save_as}__fold{k + 1}", settings, False, run)
        else:
            predictions[held_out] = run()
    return predictions


def apply_rules_across_folds(thin: pd.DataFrame, raw_pd: np.ndarray, benchmark: float,
                             extra: pd.DataFrame | None = None) -> pd.DataFrame:
    """Calibrated PD, approval limit and high level for each row, learned from the other folds only.

    Cut-offs differ a little between folds. `relative` is the PD divided by its own fold's limit; it is
    used only to rank people from different folds together.
    """
    p = np.clip(raw_pd, 1e-6, 1 - 1e-6)
    design = np.log(p / (1 - p)).reshape(-1, 1)
    if extra is not None:
        design = np.hstack([design, extra.to_numpy(dtype=float)])
    y, fold = thin["y"].to_numpy(), thin["fold"].to_numpy()
    out = pd.DataFrame({"pd": np.nan, "within_limit": False, "high_risk": False, "relative": np.nan}, index=thin.index)
    for k in np.unique(fold):
        other, held_out = fold != k, fold == k
        calibration = LogisticRegression(C=1e6, max_iter=1000).fit(design[other], y[other])
        pd_values = calibration.predict_proba(design)[:, 1]
        limit = cutoff_for_default_rate(y[other], pd_values[other], benchmark)
        if limit is None:
            raise RuntimeError("no group is safe enough for an approval limit")
        high = np.quantile(pd_values[other], 1 - HIGH_RISK_SHARE)
        out.loc[held_out, "pd"] = pd_values[held_out]
        out.loc[held_out, "within_limit"] = pd_values[held_out] <= limit
        out.loc[held_out, "high_risk"] = pd_values[held_out] >= high
        out.loc[held_out, "relative"] = pd_values[held_out] / limit
    return out


# ---------------------------------------------------------------- measures

def group_measures(data: pd.DataFrame, column: str) -> pd.DataFrame:
    """Fairness measures for every group in one column. Rows with no group are left out."""
    rows = []
    for group, part in data.dropna(subset=[column]).groupby(column, observed=True):
        good = part[part["y"] == 0]
        defaults = int(part["y"].sum())
        low, high = wilson_interval(defaults, len(part))
        approved = part[part["within_limit"]]
        rows.append({
            "attribute": column, "group": str(group), "n": len(part), "default_rate": defaults / len(part),
            "default_ci_low": low, "default_ci_high": high, "mean_pd": part["pd"].mean(),
            "pd_gap": part["pd"].mean() - defaults / len(part),
            "within_limit": part["within_limit"].mean(), "good_within_limit": good["within_limit"].mean(),
            "high_risk": part["high_risk"].mean(), "good_high_risk": good["high_risk"].mean(),
            "default_within_limit": approved["y"].mean() if len(approved) else np.nan,
            "auc": roc_auc_score(part["y"], part["pd"]) if 0 < defaults < len(part) else np.nan,
        })
    out = pd.DataFrame(rows)
    out["ratio_to_highest"] = out["good_within_limit"] / out["good_within_limit"].max()
    out["below_screening_ratio"] = out["ratio_to_highest"] < SCREENING_RATIO
    return out


def paired_auc_difference(y: np.ndarray, new: np.ndarray, current: np.ndarray, seed: int) -> tuple[float, float]:
    """95% bootstrap interval for the AUC change, using the same resampled people for both models."""
    rng = np.random.default_rng(seed)
    differences = []
    for _ in range(N_BOOT):
        rows = rng.integers(0, len(y), len(y))
        differences.append(roc_auc_score(y[rows], new[rows]) - roc_auc_score(y[rows], current[rows]))
    return tuple(float(v) for v in np.quantile(differences, [0.025, 0.975]))


def region_summary(data: pd.DataFrame) -> dict:
    """Extra measures for the full model, where region is an input."""
    regions = group_measures(data, "region_rating").set_index("group")
    return {
        "good_weakest_region_within_limit": regions.loc[WEAKEST_REGION, "good_within_limit"],
        "pd_gap_weakest_region": regions.loc[WEAKEST_REGION, "pd_gap"],
        "largest_region_understatement": max(0.0, -regions["pd_gap"].min()),
    }


def summarize(variant: str, data: pd.DataFrame, benchmark: float) -> dict:
    good = data[data["y"] == 0]
    young = good["under_25"] | good["age_25_29"]
    women, men = good["gender"] == "F", good["gender"] == "M"
    ages = group_measures(data, "age_band").set_index("group")
    approved = data[data["within_limit"]]
    women_good, men_good = good.loc[women, "within_limit"].mean(), good.loc[men, "within_limit"].mean()
    return {
        "variant": variant,
        "auc": roc_auc_score(data["y"], data["relative"]),
        "approved": data["within_limit"].mean(),
        "approved_default_rate": approved["y"].mean(),
        "default_above_benchmark": approved["y"].mean() - benchmark,
        "good_20_29_within_limit": good.loc[young, "within_limit"].mean(),
        "good_60_plus_within_limit": ages.loc["60+", "good_within_limit"],
        "good_20_29_high_risk": good.loc[young, "high_risk"].mean(),
        "women_good_within_limit": women_good,
        "men_good_within_limit": men_good,
        "gender_gap": women_good - men_good,
        "pd_gap_20_24": ages.loc["20-24", "pd_gap"],
        "pd_gap_25_29": ages.loc["25-29", "pd_gap"],
        "largest_age_band_understatement": max(0.0, -ages["pd_gap"].min()),
    }


def check_rules(results: pd.DataFrame, full: bool = False) -> pd.DataFrame:
    """Compare every alternative with the current model using the fixed rules.

    For the full model, `rule_young` checks the group each alternative is meant to help (see the module
    text), and `rule_region` is added.
    """
    current = results.set_index("variant").loc["current"]
    out = results.copy()
    out["auc_change"] = out["auc"] - current["auc"]
    out["young_good_gain"] = out["good_20_29_within_limit"] - current["good_20_29_within_limit"]
    out["gender_gap_growth"] = out["gender_gap"] - current["gender_gap"]
    out["rule_auc"] = out["auc_change"] >= -RULES["max_auc_loss"]
    out["rule_default"] = out["default_above_benchmark"] <= RULES["max_default_above_benchmark"]
    target_gain = out["young_good_gain"]
    if full:
        out["weakest_region_good_gain"] = (
            out["good_weakest_region_within_limit"] - current["good_weakest_region_within_limit"])
        target_gain = out["target_gain"] = np.where(
            out["variant"] == "no_region", out["weakest_region_good_gain"], out["young_good_gain"])
        out["rule_region"] = out["largest_region_understatement"] <= FULL_RULES["max_region_understatement"]
    out["rule_young"] = target_gain >= RULES["min_young_good_gain"]
    out["rule_gender"] = out["gender_gap_growth"] <= RULES["max_gender_gap_growth"]
    out["rule_understatement"] = out["largest_age_band_understatement"] <= RULES["max_age_band_understatement"]
    rules = [c for c in out.columns if c.startswith("rule_")]
    out["passes_all"] = out[rules].all(axis=1) & (out["variant"] != "current")
    return out


def main(model: str = "website", seed: int = SEED) -> None:
    set_seed(seed)
    stop_if_disk_is_low()
    full = model == "full"
    selection = json.loads(SELECTION_PATH.read_text(encoding="utf-8"))
    if selection["winners"]["website"] != "xgboost":
        raise RuntimeError("this review expects XGBoost to be the website model")
    library = selection["winners"]["real"] if full else "xgboost"
    set_name, prefix = ("real", "fairness_full") if full else ("website", "fairness")
    params, benchmark = selection["best_params"][f"{library}__{set_name}"], selection["benchmark_default_rate"]
    variants = FULL_VARIANTS if full else VARIANTS

    info, features = load_development(full)
    strata = info["y"] * 2 + info["thin"].astype(int)
    folds = list(StratifiedKFold(N_FOLDS, shuffle=True, random_state=seed).split(features, strata))
    info["fold"] = -1
    for k, (_, held_out) in enumerate(folds):
        info.loc[held_out, "fold"] = k
    thin = info[info["thin"]]
    log(f"train + validation: {len(info):,} rows, {len(thin):,} with no bureau record. Test is not loaded.")

    raw, groups, summaries, scores = {}, [], [], {}
    for variant in variants:
        start = time.perf_counter()
        if variant == "young_calibration":
            raw[variant] = raw["current"]  # the same models; only the calibration changes
            extra = thin[["under_25", "age_25_29"]]
        else:
            raw[variant] = out_of_fold_pd(
                variant_features(features, variant, full), info["y"], folds, params, seed, library,
                save_as=f"fairness_oof__{library}__{variant}" if full else None)
            extra = None
        data = thin.join(apply_rules_across_folds(thin, raw[variant][thin.index], benchmark, extra))
        if data["pd"].isna().any():
            raise RuntimeError(f"{variant}: some rows have no out-of-fold result")
        scores[variant] = data["relative"].to_numpy()
        summaries.append(summarize(variant, data, benchmark) | (region_summary(data) if full else {}))
        groups.append(pd.concat([group_measures(data, g) for g in GROUPS]).assign(variant=variant))
        log(f"{variant}: AUC {summaries[-1]['auc']:.4f}, approved {summaries[-1]['approved']:.1%} "
            f"({time.perf_counter() - start:.0f}s)")

    results = check_rules(pd.DataFrame(summaries), full)
    y = thin["y"].to_numpy()
    intervals = {v: (0.0, 0.0) if v == "current" else paired_auc_difference(y, scores[v], scores["current"], seed)
                 for v in variants}
    results["auc_change_ci_low"] = [intervals[v][0] for v in results["variant"]]
    results["auc_change_ci_high"] = [intervals[v][1] for v in results["variant"]]
    results.to_csv(REPORTS_DIR / f"{prefix}_variants.csv", index=False)
    pd.concat(groups, ignore_index=True).to_csv(REPORTS_DIR / f"{prefix}_groups.csv", index=False)

    passing = results.loc[results["passes_all"], "variant"].tolist()
    (REPORTS_DIR / f"{prefix}_review.json").write_text(json.dumps({
        "data": "train + validation applicants with no bureau record; 5-fold cross-validation; test never loaded",
        "rows": {"all": len(info), "no_record": len(thin)},
        "benchmark_default_rate": benchmark,
        "rules": FULL_RULES if full else RULES,
        "screening_ratio": SCREENING_RATIO,
        "variants": variants,
        "passing_variants": passing,
        ("full_model_changed" if full else "website_model_changed"): False,
    }, indent=2), encoding="utf-8")
    log(f"alternatives that pass every rule: {passing or 'none'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fairness review (the test split is never loaded)")
    parser.add_argument("--model", choices=["website", "full"], default="website")
    main(parser.parse_args().model)
