"""Phase 3: train the scorecard baseline and compare LightGBM, XGBoost and CatBoost (decision 3).

Run from the repo root (needs data/processed/features.parquet from `python -m src.features.build`):
    python -m src.models.train            # continues from finished steps if it was interrupted
    python -m src.models.train --fresh    # trains everything again

Two models, each chosen in the same way:
- real: the full model, with all 45 application-time Home Credit features. Project results use it.
- website: only the questions a customer can answer (src/features/website.py). The website uses it.

Selection protocol (fixed before training):
1. Tune each library on both feature sets with the same budget (N_TRIALS random-search trials, early
   stopping on validation).
2. For each feature set, pick the library with the highest validation AUC on all applicants. Results
   for applicants with no bureau record are reported too, with bootstrap confidence intervals.
3. Train the winning settings on the comparison sets: real_ext2, real_synthetic and website_ratio
   (website + ANNUITY_TO_CREDIT). These never change which model is chosen.
4. Approval measure: on validation applicants with no bureau record, find the highest PD cut-off
   whose approved group defaults at the benchmark or less. The benchmark is the training default
   rate of applicants who have a record (about 7.7%). Then apply that cut-off to test.
5. Calibrate the website model on validation applicants with no bureau record, the only customers
   the website assesses.
6. Only then score the test split, once, for the final models.

Outputs: models/*.joblib and data/processed/predictions.parquet (git-ignored); reports/model_*.csv,
reports/scorecard_points*.csv, reports/website_levels.csv and reports/model_selection.json.
"""

from __future__ import annotations

import argparse
import gc
import hashlib
import json
import os
import shutil
import threading
import time

import joblib
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from sklearn.linear_model import LogisticRegression

from src.config import MODELS_DIR, PROCESSED_DIR, REPORTS_DIR, ROOT, SEED, set_seed
from src.features.build import FEATURES_PATH
from src.features.engineer import feature_sets
from src.features.website import HOME_CREDIT_COLUMNS, WEBSITE_FEATURES, from_home_credit
from src.models import gbm
from src.models.evaluate import (
    approval_at_cutoff, calibration_table, cutoff_for_default_rate, metrics, segment_metrics,
)
from src.models.gbm import LIBRARIES, fit_model, predict_pd, tune
from src.models.scorecard import fit_scorecard
from src.models.website_model import WEBSITE_MODEL_PATH, calibrated_pd, risk_level

N_TRIALS = 10
TUNED_SETS = ["real", "website"]
VARIANTS = {"real": ["real_ext2", "real_synthetic"], "website": ["website_ratio"]}
HIGH_RISK_SHARE = 0.10  # website: the riskiest 10% of validation applicants with no record are "high"
MIN_FREE_DISK_GB = 0.5
PREDICTIONS_PATH = PROCESSED_DIR / "predictions.parquet"
SELECTION_PATH = REPORTS_DIR / "model_selection.json"
KEEP_COLS = ["SK_ID_CURR", "SPLIT", "TARGET", "THIN_FILE", "NEVER_BORROWED",
             "FAIR_GENDER", "FAIR_AGE_BAND", "FAIR_REGION_RATING", "AMT_INCOME_TOTAL", "AMT_CREDIT", "AMT_ANNUITY"]


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def stop_if_disk_is_low() -> None:
    """Stop before training fills a nearly full disk. Finished steps are saved, so run again later."""
    def watch() -> None:
        while True:
            if shutil.disk_usage(ROOT).free < MIN_FREE_DISK_GB * 2**30:
                log(f"STOPPED: less than {MIN_FREE_DISK_GB} GB of free disk space. Free some space, then run again.")
                os._exit(3)
            time.sleep(0.05)
    threading.Thread(target=watch, daemon=True).start()


# ---------------------------------------------------------------- data

class Data:
    """The feature table in memory, with only the columns we need, and one table per feature set."""

    def __init__(self) -> None:
        names = pq.read_schema(FEATURES_PATH).names
        self.sets = feature_sets(pd.DataFrame(columns=names))
        needed = {*KEEP_COLS, *HOME_CREDIT_COLUMNS, *(c for cols in self.sets.values() for c in cols)}
        df = pd.read_parquet(FEATURES_PATH, columns=[c for c in names if c in needed])
        for column in df.columns:
            if df[column].dtype == "float64":
                df[column] = df[column].astype("float32")
        self.df = df
        self.website = from_home_credit(df)
        self.sets["website"] = WEBSITE_FEATURES
        self.sets["website_ratio"] = [*WEBSITE_FEATURES, "ANNUITY_TO_CREDIT"]

    def mask(self, *splits: str) -> pd.Series:
        return self.df["SPLIT"].isin(splits)

    def features(self, set_name: str, mask) -> pd.DataFrame:
        if set_name == "website":
            return self.website[mask]
        if set_name == "website_ratio":
            return self.website[mask].assign(ANNUITY_TO_CREDIT=self.df.loc[mask, "ANNUITY_TO_CREDIT"])
        return self.df.loc[mask, self.sets[set_name]]

    def target(self, mask) -> pd.Series:
        return self.df.loc[mask, "TARGET"]


# ---------------------------------------------------------------- training steps that can be resumed

def saved_step(name: str, settings: dict, fresh: bool, run):
    """Load a finished step, or run and save it. A change in its settings makes it run again."""
    path = MODELS_DIR / f"{name}.joblib"
    key = hashlib.sha256(json.dumps(settings, sort_keys=True, default=str).encode()).hexdigest()
    if path.exists() and not fresh:
        saved = joblib.load(path)
        if isinstance(saved, dict) and saved.get("key") == key:
            log(f"already done: {name}")
            return saved["result"]
    result = run()
    partial = path.with_suffix(".partial")
    joblib.dump({"key": key, "result": result}, partial, compress=3)
    partial.replace(path)  # never leave a half-written file
    return result


def data_stamp() -> list:
    stat = FEATURES_PATH.stat()
    return [stat.st_size, stat.st_mtime_ns]


def tune_library(data: Data, set_name: str, lib: str, n_trials: int, seed: int, fresh: bool) -> dict:
    settings = {"trials": n_trials, "seed": seed, "space": gbm.SEARCH_SPACE[lib], "features": data.sets[set_name],
                "rounds": [gbm.MAX_ROUNDS, gbm.EARLY_STOP], "threads": gbm.THREADS, "data": data_stamp(),
                "model": str(gbm.make_model(lib, {}, seed).get_params())}

    def run() -> dict:
        log(f"tuning {lib} on {set_name}: {n_trials} trials")
        train, valid = data.mask("train"), data.mask("valid")
        params, table, model = tune(lib, data.features(set_name, train), data.target(train),
                                    data.features(set_name, valid), data.target(valid), n_trials, seed, log)
        return {"params": params, "trials": table.assign(feature_set=set_name), "model": model}

    return saved_step(f"{lib}__{set_name}", settings, fresh, run)


def fit_variant(data: Data, set_name: str, lib: str, params: dict, seed: int, fresh: bool):
    settings = {"params": params, "seed": seed, "features": data.sets[set_name], "data": data_stamp(),
                "model": str(gbm.make_model(lib, params, seed).get_params())}

    def run():
        log(f"training {lib} on {set_name}")
        train, valid = data.mask("train"), data.mask("valid")
        return fit_model(lib, params, data.features(set_name, train), data.target(train),
                         data.features(set_name, valid), data.target(valid), seed)

    return saved_step(f"{lib}__{set_name}", settings, fresh, run)


def fit_baseline(data: Data, set_name: str, fresh: bool):
    def table(mask) -> pd.DataFrame:
        return data.features(set_name, mask).assign(TARGET=data.target(mask))

    def run():
        log(f"scorecard (WoE logistic regression) on {set_name}")
        return fit_scorecard(table(data.mask("train")), table(data.mask("valid")), data.sets[set_name])

    return saved_step(f"scorecard__{set_name}", {"features": data.sets[set_name], "data": data_stamp()}, fresh, run)


# ---------------------------------------------------------------- results

def approval_results(preds: pd.DataFrame, models: list[str], benchmark: float) -> pd.DataFrame:
    """The approval measure for applicants with no record: cut-off from validation, result on both splits."""
    thin = preds[preds["THIN_FILE"] == 1]
    valid, rows = thin[thin["SPLIT"] == "valid"], []
    for model in models:
        cutoff = cutoff_for_default_rate(valid["TARGET"], valid[model], benchmark)
        for split in ["valid", "test"]:
            part = thin[thin["SPLIT"] == split]
            rows.append({"model": model, "split": split, "benchmark": benchmark, "cutoff": cutoff,
                         **approval_at_cutoff(part["TARGET"], part[model], cutoff)})
    return pd.DataFrame(rows)


def save_website_model(preds: pd.DataFrame, lib: str, model, benchmark: float) -> dict:
    """Calibrate the website model for applicants with no record, set its risk levels, and save it."""
    column = f"{lib}__website"
    thin = preds[preds["THIN_FILE"] == 1]
    valid, test = thin[thin["SPLIT"] == "valid"], thin[thin["SPLIT"] == "test"]
    logit = np.log(valid[column] / (1 - valid[column])).to_numpy().reshape(-1, 1)
    calibration = LogisticRegression(C=1e6).fit(logit, valid["TARGET"])  # 2 numbers; the ranking stays the same
    bundle = {
        "library": lib,
        "model": model,
        "features": WEBSITE_FEATURES,
        "calibration": [float(calibration.intercept_[0]), float(calibration.coef_[0][0])],
    }
    if bundle["calibration"][1] <= 0:
        raise RuntimeError("calibration would reverse the ranking, so the website model is not usable")
    pd_valid = calibrated_pd(valid[column], bundle)
    low = cutoff_for_default_rate(valid["TARGET"], pd_valid, benchmark)
    high = float(np.quantile(pd_valid, 1 - HIGH_RISK_SHARE))
    if low is None or low >= high:
        raise RuntimeError(f"unusable risk levels: low cut-off {low}, high cut-off {high}")
    bundle |= {"benchmark": benchmark, "low_up_to": low, "high_from": high}

    levels = []
    for split, part in (("valid", valid), ("test", test)):
        pds = calibrated_pd(part[column], bundle)
        level = pd.Series([risk_level(p, bundle) for p in pds], index=part.index)
        for name in ["low", "medium", "high"]:
            group = (level == name).to_numpy()
            levels.append({"split": split, "level": name, "n": int(group.sum()), "share": float(group.mean()),
                           "mean_pd": float(pds[group].mean()) if group.any() else float("nan"),
                           "default_rate": float(part["TARGET"][group].mean()) if group.any() else float("nan")})
    pd.DataFrame(levels).to_csv(REPORTS_DIR / "website_levels.csv", index=False)

    raw, adjusted = test[column].mean(), calibrated_pd(test[column], bundle).mean()
    summary = {k: v for k, v in bundle.items() if k != "model"} | {
        "test_no_record_default_rate": float(test["TARGET"].mean()),
        "test_no_record_mean_pd_before_calibration": float(raw),
        "test_no_record_mean_pd_after_calibration": float(adjusted),
        "test_no_record_brier_after_calibration": metrics(test["TARGET"], calibrated_pd(test[column], bundle))["brier"],
    }
    joblib.dump(bundle | {"summary": summary}, WEBSITE_MODEL_PATH, compress=3)
    return summary


def main(n_trials: int = N_TRIALS, seed: int = SEED, fresh: bool = False) -> None:
    set_seed(seed)
    stop_if_disk_is_low()
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    data = Data()
    train, valid, scored = data.mask("train"), data.mask("valid"), data.mask("valid", "test")
    preds = data.df.loc[scored, KEEP_COLS].copy()
    benchmark = float(data.df.loc[train & (data.df["THIN_FILE"] == 0), "TARGET"].mean())
    log(f"train {train.sum():,} | valid {valid.sum():,} | test {scored.sum() - valid.sum():,} | "
        f"benchmark default rate {benchmark:.4f}")

    # 1. Bank-style baselines, then every library on both feature sets
    scorecards, tuned = {}, {}
    for set_name in TUNED_SETS:
        card = scorecards[set_name] = fit_baseline(data, set_name, fresh)
        preds[f"scorecard__{set_name}"] = card.predict_pd(data.features(set_name, scored))
        for lib in LIBRARIES:
            result = tune_library(data, set_name, lib, n_trials, seed, fresh)
            preds[f"{lib}__{set_name}"] = predict_pd(result["model"], data.features(set_name, scored), lib)
            tuned[set_name, lib] = {"params": result["params"], "trials": result["trials"]}
            del result
            gc.collect()
    pd.concat([t["trials"] for t in tuned.values()]).to_csv(REPORTS_DIR / "model_trials.csv", index=False)
    scorecards["real"].points_table().to_csv(REPORTS_DIR / "scorecard_points.csv", index=False)
    scorecards["website"].points_table().to_csv(REPORTS_DIR / "scorecard_points_website.csv", index=False)

    # 2. Choose a library for each feature set, using validation only
    on_valid = preds[preds["SPLIT"] == "valid"]
    winners = {}
    for set_name in TUNED_SETS:
        auc = {lib: metrics(on_valid["TARGET"], on_valid[f"{lib}__{set_name}"])["auc"] for lib in LIBRARIES}
        winners[set_name] = max(auc, key=auc.get)
        log(f"validation AUC on {set_name}: " + ", ".join(f"{lib} {value:.4f}" for lib, value in auc.items())
            + f" -> {winners[set_name]}")

    # 3. Comparison sets, with the winning settings
    for set_name, variants in VARIANTS.items():
        lib = winners[set_name]
        for variant in variants:
            model = fit_variant(data, variant, lib, tuned[set_name, lib]["params"], seed, fresh)
            preds[f"{lib}__{variant}"] = predict_pd(model, data.features(variant, scored), lib)
            del model
            gc.collect()

    # 4. Validation results for every model
    on_valid = preds[preds["SPLIT"] == "valid"]
    model_cols = [c for c in preds.columns if "__" in c]
    pd.concat([segment_metrics(on_valid, c, with_ci=True).assign(model=c) for c in model_cols],
              ignore_index=True).to_csv(REPORTS_DIR / "model_validation.csv", index=False)

    # 5. Test results, once, for the final models only
    log("scoring the test split once, for the final models")
    final = ["scorecard__real", *(f"{winners['real']}__{s}" for s in ["real", *VARIANTS["real"]]),
             "scorecard__website", *(f"{winners['website']}__{s}" for s in ["website", *VARIANTS["website"]])]
    on_test = preds[preds["SPLIT"] == "test"]
    pd.concat([segment_metrics(on_test, c, with_ci=True).assign(model=c) for c in final],
              ignore_index=True).to_csv(REPORTS_DIR / "model_test.csv", index=False)
    approval_results(preds, final, benchmark).to_csv(REPORTS_DIR / "model_approvals.csv", index=False)
    pd.concat([calibration_table(on_test["TARGET"], on_test[c]).assign(model=c) for c in final],
              ignore_index=True).to_csv(REPORTS_DIR / "model_calibration.csv", index=False)
    website_model = joblib.load(MODELS_DIR / f"{winners['website']}__website.joblib")["result"]["model"]
    website = save_website_model(preds, winners["website"], website_model, benchmark)

    preds.to_parquet(PREDICTIONS_PATH, index=False)
    SELECTION_PATH.write_text(json.dumps({
        "protocol": "Same tuning budget for every library; highest validation AUC on all applicants wins, "
                    "separately for each feature set; test scored once for the final models.",
        "limits": "Laptop limits: CatBoost used max_ctr_complexity=1 (no combinations of category columns); "
                  "learning rates below 0.05 were not searched.",
        "n_trials_per_library": n_trials,
        "benchmark_default_rate": benchmark,
        "winners": winners,
        "best_params": {f"{lib}__{set_name}": t["params"] for (set_name, lib), t in tuned.items()},
        "scorecards": {name: {"features": card.features, "C": card.C} for name, card in scorecards.items()},
        "final_models": final,
        "website_model": website,
    }, indent=2, default=str), encoding="utf-8")
    log("done")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train and compare the Phase 3 models")
    parser.add_argument("--fresh", action="store_true", help="train everything again")
    parser.add_argument("--trials", type=int, default=N_TRIALS, help="search trials per library")
    args = parser.parse_args()
    main(n_trials=args.trials, fresh=args.fresh)
