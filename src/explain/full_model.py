"""Explain the full model (CatBoost, 45 features). It loads no test data and trains nothing.

Run from the repo root (needs the Phase 2 features and the trained full model):
    python -m src.explain.full_model

Data: validation applicants with no bureau record. The saved model used validation data for early
stopping and model choice, but did not train on it.

Method
- SHAP values (CatBoost's own method) split each prediction into one effect per feature, in log-odds.
  Positive effects raise the predicted default risk; negative effects lower it.
- Many features are related, such as years in the job and its share of the applicant's age. SHAP can
  divide an effect between related features, so features are added up into 11 themes. Themes are used
  for the main results and for each applicant's reasons.
- Reasons: up to 3 themes that raise the estimate and 3 that lower it, each with its strongest
  feature. Very small effects (below 0.03 in log-odds) are not shown.
- Reasons about age, family or location are marked "needs care". They need a careful review and must
  never be used alone to decide. EMPLOYED_TO_AGE is included because it is calculated from age.

- Reasons led by Home Credit-specific features are marked "home_credit_specific". These are loan and
  income amounts and their ratios, loan type, region ratings and population, documents and other
  application details, phone and email fields, and time since the ID or address registration changed.
  They can reflect Home Credit's currency, pricing, process or country rules, and may mean something
  different, or nothing, at another bank. They are features the website model leaves out for similar
  reasons, except loan type, which is always a cash loan there. This mark was ADDED AFTER the first
  results: an example showed "0 documents" as lowering risk. It does not change any rule, effect,
  check or reason order.

What reasons do NOT mean
- They explain the model, not what causes default. Changing one value, such as the loan amount, would
  not necessarily change the real risk in the same way, so this module never suggests changes.
- They are for the bank's employee, to understand the estimate. They are not a message to a customer
  and not a reason to decline. The model alone never leads to a decline (PLAN.md decision 10), so a
  decline needs bank-rule or verified reasons that the bank has checked.

Checks, all fixed before results were seen
1. Effects plus the model's average must equal the model's prediction, for every applicant.
2. The theme order should be stable: Spearman rank correlation between two random halves >= 0.9.
3. Reasons should match how the model behaves. For each applicant, the values of the theme that
   raises their estimate most are replaced with values from other applicants (the same 10 random
   donors in each test). The average PD should fall for at least 80% of applicants, and more often
   than when a random other theme is replaced.

Outputs: reports/explain_features.csv, explain_themes.csv, explain_curves.csv, explain_categories.csv
and explain_review.json. Example applicants have no IDs or outcomes.
"""

from __future__ import annotations

import json

import joblib
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from src.config import MODELS_DIR, REPORTS_DIR, SEED, set_seed
from src.features.build import FEATURES_PATH
from src.features.engineer import real_feature_columns
from src.models.gbm import predict_pd
from src.models.train import SELECTION_PATH, log
from src.models.website_model import contributions

MAX_REASONS = 3
MIN_EFFECT = 0.03  # log-odds
N_DONORS = 10
N_CURVES = 6
N_CATEGORY_FEATURES = 3
MIN_CATEGORY_ROWS = 50
RULES = {"max_sum_error": 1e-6, "min_theme_stability": 0.9, "min_reason_success": 0.8}

# theme: (English name, Arabic name, features). Every model feature is in exactly one theme.
THEMES: dict[str, tuple[str, str, list[str]]] = {
    "loan": ("Loan amount and terms", "القرض وشروطه",
             ["NAME_CONTRACT_TYPE", "AMT_CREDIT", "AMT_ANNUITY", "AMT_GOODS_PRICE", "ANNUITY_TO_CREDIT",
              "GOODS_TO_CREDIT"]),
    "income": ("Income and affordability", "الدخل والقدرة على السداد",
               ["AMT_INCOME_TOTAL", "CREDIT_TO_INCOME", "ANNUITY_TO_INCOME", "INCOME_PER_PERSON"]),
    "work": ("Work", "الشغل",
             ["NAME_INCOME_TYPE", "OCCUPATION_TYPE", "ORGANIZATION_TYPE", "NOT_EMPLOYED", "YEARS_EMPLOYED",
              "EMPLOYED_TO_AGE", "FLAG_EMP_PHONE"]),
    "age": ("Age", "السن", ["AGE_YEARS"]),
    "education": ("Education", "التعليم", ["NAME_EDUCATION_TYPE"]),
    "family": ("Family", "الأسرة", ["NAME_FAMILY_STATUS", "CNT_CHILDREN", "CNT_FAM_MEMBERS"]),
    "region": ("Home region rating", "تصنيف منطقة السكن",
               ["REGION_RATING_CLIENT", "REGION_RATING_CLIENT_W_CITY", "REGION_POPULATION_RELATIVE"]),
    "address": ("Home and work addresses", "عناوين السكن والشغل",
                ["REG_REGION_NOT_LIVE_REGION", "REG_REGION_NOT_WORK_REGION", "LIVE_REGION_NOT_WORK_REGION",
                 "REG_CITY_NOT_LIVE_CITY", "REG_CITY_NOT_WORK_CITY", "LIVE_CITY_NOT_WORK_CITY"]),
    "stability": ("Contact and registration history", "التواصل والتسجيل",
                  ["YEARS_SINCE_PHONE_CHANGE", "YEARS_SINCE_REGISTRATION", "YEARS_SINCE_ID_PUBLISH",
                   "FLAG_MOBIL", "FLAG_WORK_PHONE", "FLAG_CONT_MOBILE", "FLAG_PHONE", "FLAG_EMAIL"]),
    "assets": ("Housing and car", "السكن والعربية",
               ["NAME_HOUSING_TYPE", "FLAG_OWN_REALTY", "FLAG_OWN_CAR", "OWN_CAR_AGE"]),
    "application": ("Application details", "تفاصيل الطلب", ["N_DOCUMENTS", "NAME_TYPE_SUITE"]),
}
THEME_OF = {feature: theme for theme, (_, _, features) in THEMES.items() for feature in features}
CARE_THEMES = {"age", "family", "region", "address"}
CARE_FEATURES = {"EMPLOYED_TO_AGE"}  # calculated from age, although it is in the "work" theme
HOME_CREDIT_THEMES = {"loan", "income", "region", "application"}
HOME_CREDIT_SPECIFIC = {f for theme in HOME_CREDIT_THEMES for f in THEMES[theme][2]} | {
    "YEARS_SINCE_REGISTRATION", "YEARS_SINCE_ID_PUBLISH", "FLAG_EMP_PHONE", "FLAG_MOBIL", "FLAG_WORK_PHONE",
    "FLAG_CONT_MOBILE", "FLAG_PHONE", "FLAG_EMAIL"}

# feature: (plain name, how to show its value)
FEATURE_TEXTS: dict[str, tuple[str, str]] = {
    "NAME_CONTRACT_TYPE": ("loan type", "text"),
    "AMT_CREDIT": ("loan amount", "money"),
    "AMT_ANNUITY": ("instalment", "money"),
    "AMT_GOODS_PRICE": ("price of the goods", "money"),
    "ANNUITY_TO_CREDIT": ("instalment as a share of the loan", "share"),
    "GOODS_TO_CREDIT": ("price of the goods as a share of the loan", "share"),
    "AMT_INCOME_TOTAL": ("income", "money"),
    "CREDIT_TO_INCOME": ("loan amount divided by income", "number"),
    "ANNUITY_TO_INCOME": ("instalment as a share of income", "share"),
    "INCOME_PER_PERSON": ("income per family member", "money"),
    "NAME_INCOME_TYPE": ("income source", "text"),
    "OCCUPATION_TYPE": ("occupation", "text"),
    "ORGANIZATION_TYPE": ("type of employer", "text"),
    "NOT_EMPLOYED": ("not employed", "yes_no"),
    "YEARS_EMPLOYED": ("years in the job", "number"),
    "EMPLOYED_TO_AGE": ("years in the job as a share of age", "share"),
    "FLAG_EMP_PHONE": ("gave a work phone", "yes_no"),
    "AGE_YEARS": ("age", "number"),
    "NAME_EDUCATION_TYPE": ("education", "text"),
    "NAME_FAMILY_STATUS": ("family status", "text"),
    "CNT_CHILDREN": ("children", "count"),
    "CNT_FAM_MEMBERS": ("family members", "count"),
    "REGION_RATING_CLIENT": ("Home Credit region rating", "count"),
    "REGION_RATING_CLIENT_W_CITY": ("Home Credit region rating, with city", "count"),
    "REGION_POPULATION_RELATIVE": ("relative population of the region", "small"),
    "REG_REGION_NOT_LIVE_REGION": ("permanent and contact addresses in different regions", "yes_no"),
    "REG_REGION_NOT_WORK_REGION": ("permanent address and work in different regions", "yes_no"),
    "LIVE_REGION_NOT_WORK_REGION": ("contact address and work in different regions", "yes_no"),
    "REG_CITY_NOT_LIVE_CITY": ("permanent and contact addresses in different cities", "yes_no"),
    "REG_CITY_NOT_WORK_CITY": ("permanent address and work in different cities", "yes_no"),
    "LIVE_CITY_NOT_WORK_CITY": ("contact address and work in different cities", "yes_no"),
    "YEARS_SINCE_PHONE_CHANGE": ("years since changing phone", "number"),
    "YEARS_SINCE_REGISTRATION": ("years since changing address registration", "number"),
    "YEARS_SINCE_ID_PUBLISH": ("years since changing the ID document", "number"),
    "FLAG_MOBIL": ("gave a mobile number", "yes_no"),
    # Home Credit's column guide describes this field as a home phone, despite its name.
    "FLAG_WORK_PHONE": ("gave a home phone (field FLAG_WORK_PHONE)", "yes_no"),
    "FLAG_CONT_MOBILE": ("mobile phone was reachable", "yes_no"),
    "FLAG_PHONE": ("gave a home phone", "yes_no"),
    "FLAG_EMAIL": ("gave an email", "yes_no"),
    "NAME_HOUSING_TYPE": ("housing", "text"),
    "FLAG_OWN_REALTY": ("owns a home", "yes_no"),
    "FLAG_OWN_CAR": ("owns a car", "yes_no"),
    "OWN_CAR_AGE": ("age of the car", "number"),
    "N_DOCUMENTS": ("documents provided", "count"),
    "NAME_TYPE_SUITE": ("who came with the applicant", "text"),
}


# ---------------------------------------------------------------- data and model

def load_validation() -> pd.DataFrame:
    """The 45 model features for validation applicants with no bureau record. Other rows are filtered out."""
    features = real_feature_columns(pd.DataFrame(columns=pq.read_schema(FEATURES_PATH).names))
    df = pd.read_parquet(FEATURES_PATH, columns=[*features, "SPLIT", "THIN_FILE"],
                         filters=[("SPLIT", "==", "valid"), ("THIN_FILE", "==", 1)]).reset_index(drop=True)
    if not ((df["SPLIT"] == "valid") & (df["THIN_FILE"] == 1)).all():
        raise RuntimeError("explanations must use validation applicants with no record only")
    for column in features:
        if df[column].dtype == "float64":
            df[column] = df[column].astype("float32")  # the same precision as in training
    return df[features]


def load_full_model() -> tuple[object, str]:
    library = json.loads(SELECTION_PATH.read_text(encoding="utf-8"))["winners"]["real"]
    saved = joblib.load(MODELS_DIR / f"{library}__real.joblib")  # our own file, created by src.models.train
    return saved["result"]["model"], library


def shap_table(model, library: str, X: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(contributions(model, library, X), columns=X.columns, index=X.index)


# ---------------------------------------------------------------- reasons

def theme_table(shap: pd.DataFrame) -> pd.DataFrame:
    """Each theme's total effect for every applicant: the sum of its features' effects."""
    return pd.DataFrame({theme: shap[features].sum(axis=1) for theme, (_, _, features) in THEMES.items()})


def show_value(feature: str, value) -> str:
    kind = FEATURE_TEXTS[feature][1]
    if pd.isna(value):
        return "missing"
    if kind == "text":
        return str(value)
    if kind == "yes_no":
        # Home Credit stores some flags as Y/N and some as 1/0.
        return "yes" if value in ("Y", 1, True) else "no"
    number = float(value)
    return {"money": f"{number:,.0f} (Home Credit currency)", "share": f"{number:.1%}", "number": f"{number:.1f}",
            "count": f"{number:.0f}", "small": f"{number:.3f}"}[kind]


def reasons_for(values: pd.Series, shap: pd.Series) -> list[dict]:
    """One applicant's reasons, strongest first. `values` and `shap` have one entry per feature."""
    shap = shap.astype(float)
    totals = pd.Series({theme: float(shap[features].sum()) for theme, (_, _, features) in THEMES.items()})
    reasons = []
    for direction, sign in (("raises", 1), ("lowers", -1)):
        signed = (totals * sign).sort_values(ascending=False)
        for theme, size in signed[signed >= MIN_EFFECT].head(MAX_REASONS).items():
            # The theme's strongest feature in the same direction as the theme.
            lead = (shap[THEMES[theme][2]] * sign).idxmax()
            reasons.append({
                "direction": direction, "theme": theme, "theme_en": THEMES[theme][0], "theme_ar": THEMES[theme][1],
                "effect": float(totals[theme]), "lead_feature": lead,
                "detail": f"{FEATURE_TEXTS[lead][0]}: {show_value(lead, values[lead])}",
                "needs_care": theme in CARE_THEMES or lead in CARE_FEATURES,
                "home_credit_specific": lead in HOME_CREDIT_SPECIFIC,
            })
    return sorted(reasons, key=lambda reason: -abs(reason["effect"]))


# ---------------------------------------------------------------- checks

def log_odds(p: np.ndarray) -> np.ndarray:
    p = np.clip(p, 1e-12, 1 - 1e-12)
    return np.log(p / (1 - p))


def sum_error(pd_values: np.ndarray, shap: pd.DataFrame) -> float:
    """Largest difference between a prediction and its effects plus the model's average."""
    remainder = log_odds(pd_values) - shap.sum(axis=1).to_numpy()
    return float(np.abs(remainder - remainder.mean()).max())


def stability(themes: pd.DataFrame, seed: int) -> float:
    """Rank correlation of theme importance between two random halves."""
    half = np.random.default_rng(seed).permutation(len(themes)) < len(themes) // 2
    return float(themes[half].abs().mean().corr(themes[~half].abs().mean(), method="spearman"))


def replace_theme(X: pd.DataFrame, theme_of_row: np.ndarray, donors: np.ndarray) -> pd.DataFrame:
    """Copy X, taking each row's chosen theme from its donor row. All features in the theme move together."""
    out, donor_rows = X.copy(), X.iloc[donors].reset_index(drop=True)
    donor_rows.index = X.index
    for theme, (_, _, features) in THEMES.items():
        rows = theme_of_row == theme
        if rows.any():
            for feature in features:
                out[feature] = out[feature].where(~rows, donor_rows[feature])
    return out


def reason_test(model, library: str, X: pd.DataFrame, themes: pd.DataFrame, pd_values: np.ndarray, seed: int) -> dict:
    """Does replacing each applicant's top risk-raising theme lower their PD more often than another theme?"""
    rng = np.random.default_rng(seed)
    names = np.array(list(THEMES))
    top = themes[names].to_numpy().argmax(axis=1)
    has_reason = themes[names].to_numpy().max(axis=1) >= MIN_EFFECT
    other = (top + rng.integers(1, len(names), len(X))) % len(names)  # a random theme, never the top one
    donors = [rng.integers(0, len(X), len(X)) for _ in range(N_DONORS)]
    averages = {}
    for label, chosen in (("top", names[top]), ("other", names[other])):
        runs = [predict_pd(model, replace_theme(X, chosen, d), library) for d in donors]
        averages[label] = np.mean(runs, axis=0)
    fell = {label: float((value[has_reason] < pd_values[has_reason]).mean()) for label, value in averages.items()}
    change = {label: float((value[has_reason] - pd_values[has_reason]).mean()) for label, value in averages.items()}
    return {"applicants": int(has_reason.sum()), "top_theme_pd_fell": fell["top"], "other_theme_pd_fell": fell["other"],
            "top_theme_average_change": change["top"], "other_theme_average_change": change["other"]}


# ---------------------------------------------------------------- results

def feature_curves(X: pd.DataFrame, shap: pd.DataFrame, features: list[str]) -> pd.DataFrame:
    """Average effect for each tenth of a numeric feature's values, plus a row for missing values."""
    rows = []
    for feature in features:
        values = X[feature].astype(float)
        bins = pd.qcut(values, 10, duplicates="drop")
        for interval, index in values.groupby(bins, observed=True).groups.items():
            rows.append({"feature": feature, "value": values[index].median(), "n": len(index),
                         "effect": shap.loc[index, feature].mean()})
        missing = values.index[values.isna()]
        if len(missing):
            rows.append({"feature": feature, "value": np.nan, "n": len(missing),
                         "effect": shap.loc[missing, feature].mean()})
    return pd.DataFrame(rows)


def category_effects(X: pd.DataFrame, shap: pd.DataFrame, features: list[str]) -> pd.DataFrame:
    """Average effect for each category with enough applicants."""
    rows = []
    for feature in features:
        values = X[feature].astype(object).where(X[feature].notna(), "missing")
        for category, index in values.groupby(values).groups.items():
            if len(index) >= MIN_CATEGORY_ROWS:
                rows.append({"feature": feature, "category": category, "n": len(index),
                             "effect": shap.loc[index, feature].mean()})
    return pd.DataFrame(rows).sort_values(["feature", "effect"], ignore_index=True)


def choose_examples(X: pd.DataFrame, pd_values: np.ndarray, limit: float) -> dict[str, int]:
    """Example rows chosen by fixed rules, without looking at outcomes or reasons."""
    position = pd.Series(pd_values, index=X.index)

    def nearest(target: float, rows: pd.Series) -> int:
        return int((rows - target).abs().idxmin())

    young = position[X["AGE_YEARS"] < 25]
    return {
        "Low estimate (10th percentile)": nearest(position.quantile(0.10), position),
        "Just above the approval limit": int(position[position > limit].idxmin()),
        "High estimate (95th percentile)": nearest(position.quantile(0.95), position),
        "Typical applicant aged 20-24": nearest(young.median(), young),
    }


def main(seed: int = SEED) -> None:
    set_seed(seed)
    X = load_validation()
    model, library = load_full_model()
    if list(X.columns) != list(model.feature_names_) or set(X.columns) != set(THEME_OF):
        raise RuntimeError("the model features and the themes do not match")
    pd_values = predict_pd(model, X, library)
    shap = shap_table(model, library, X)
    themes = theme_table(shap)
    log(f"explaining {len(X):,} validation applicants with no bureau record ({library})")

    checks = {"sum_error": sum_error(pd_values, shap), "theme_stability": stability(themes, seed)}
    checks |= reason_test(model, library, X, themes, pd_values, seed)
    checks["passes"] = {
        "effects_add_up": checks["sum_error"] <= RULES["max_sum_error"],
        "themes_are_stable": checks["theme_stability"] >= RULES["min_theme_stability"],
        "reasons_match_the_model": (checks["top_theme_pd_fell"] >= RULES["min_reason_success"]
                                    and checks["top_theme_pd_fell"] > checks["other_theme_pd_fell"]),
    }
    log(f"checks: {checks}")

    features = shap.abs().mean().sort_values(ascending=False).rename("mean_abs_effect").rename_axis("feature").reset_index()
    features["theme"] = features["feature"].map(THEME_OF)
    features["plain_name"] = features["feature"].map(lambda f: FEATURE_TEXTS[f][0])
    features["home_credit_specific"] = features["feature"].isin(HOME_CREDIT_SPECIFIC)
    specific_share = float(features.loc[features["home_credit_specific"], "mean_abs_effect"].sum()
                           / features["mean_abs_effect"].sum())
    features.to_csv(REPORTS_DIR / "explain_features.csv", index=False)

    theme_size = themes.abs().mean()
    theme_results = pd.DataFrame({
        "theme": list(THEMES), "theme_en": [THEMES[t][0] for t in THEMES], "theme_ar": [THEMES[t][1] for t in THEMES],
        "features": [len(THEMES[t][2]) for t in THEMES], "mean_abs_effect": [theme_size[t] for t in THEMES],
        "share": [theme_size[t] / theme_size.sum() for t in THEMES],
        "needs_care": [t in CARE_THEMES for t in THEMES],
    }).sort_values("mean_abs_effect", ascending=False)
    theme_results.to_csv(REPORTS_DIR / "explain_themes.csv", index=False)

    categorical = [c for c in X.columns if isinstance(X[c].dtype, pd.CategoricalDtype)]
    numeric_top = [f for f in features["feature"] if f not in categorical and X[f].nunique() > 10][:N_CURVES]
    category_top = [f for f in features["feature"] if f in categorical][:N_CATEGORY_FEATURES]
    feature_curves(X, shap, numeric_top).to_csv(REPORTS_DIR / "explain_curves.csv", index=False)
    category_effects(X, shap, category_top).to_csv(REPORTS_DIR / "explain_categories.csv", index=False)

    approvals = pd.read_csv(REPORTS_DIR / "model_approvals.csv")
    limit = float(approvals.loc[(approvals.model == f"{library}__real") & (approvals.split == "valid"), "cutoff"].iloc[0])
    all_reasons = [reasons_for(X.loc[i], shap.loc[i]) for i in X.index]
    raises = [[r for r in reasons if r["direction"] == "raises"] for reasons in all_reasons]
    above = pd_values > limit

    def care_share(rows: np.ndarray) -> dict:
        """How often reasons that need care appear, among people with at least one risk-raising reason."""
        chosen = [raises[i] for i in np.flatnonzero(rows) if raises[i]]
        return {"applicants": len(chosen),
                "top_reason_needs_care": float(np.mean([r[0]["needs_care"] for r in chosen])),
                "any_reason_needs_care": float(np.mean([any(x["needs_care"] for x in r) for r in chosen])),
                "every_reason_needs_care": float(np.mean([all(x["needs_care"] for x in r) for r in chosen]))}

    top_reasons = [r[0] for r in raises if r]
    specific_reasons = {
        "features_in_group": len(HOME_CREDIT_SPECIFIC),
        "share_of_total_feature_effect": specific_share,
        "top_risk_raising_reason": float(np.mean([r["home_credit_specific"] for r in top_reasons])),
    }

    examples = [{"example": name, "pd": float(pd_values[i]), "within_limit": bool(pd_values[i] <= limit),
                 "reasons": all_reasons[i]} for name, i in choose_examples(X, pd_values, limit).items()]
    (REPORTS_DIR / "explain_review.json").write_text(json.dumps({
        "data": "validation applicants with no bureau record; test never loaded; nothing trained",
        "applicants": len(X),
        "library": library,
        "approval_limit": limit,
        "rules": RULES,
        "checks": checks,
        "reasons_needing_care": {"all": care_share(np.ones(len(X), dtype=bool)), "above_limit": care_share(above)},
        "home_credit_specific": specific_reasons,
        "examples": examples,
    }, indent=2, ensure_ascii=False), encoding="utf-8")
    log("done")


if __name__ == "__main__":
    main()
