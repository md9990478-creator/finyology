"""Applicant features available at application time (decision 1), and the model feature sets.

Feature sets (PLAN.md decisions 2 and 4):
    real            application-time Home Credit data only. Headline results use this set.
    real_ext2       real + EXT_SOURCE_2. A labelled variant showing what an external score adds.
    real_synthetic  real + SYN_ columns. Proof of concept only: the synthetic link to default is designed.
"""

from __future__ import annotations

import pandas as pd

from src.data.synthetic import SYN_FEATURES

DOC_PREFIX = "FLAG_DOCUMENT_"

# Columns that are never model inputs, with the reason. Kept as data so notebooks can show it.
EXCLUSION_RULES = [
    {"rule": "SK_ID_CURR, TARGET", "reason": "Identifier and label."},
    {"rule": "EXT_SOURCE_*", "reason": "Decision 2: external scores of unknown origin. EXT_SOURCE_2 appears only in the labelled real_ext2 variant."},
    {"rule": "AMT_REQ_CREDIT_BUREAU_*", "reason": "Decision 1: numbers of credit-bureau enquiries are bureau data."},
    {"rule": "*_SOCIAL_CIRCLE", "reason": "Defaults among the applicant's social circle: social-network data we chose not to use (PLAN.md 7.1)."},
    {"rule": "CODE_GENDER", "reason": "Protected attribute: used only for fairness checks (FAIR_GENDER)."},
    {"rule": "WEEKDAY_APPR_PROCESS_START, HOUR_APPR_PROCESS_START", "reason": "When the application was filed: a process artefact, not applicant risk."},
    {"rule": "DAYS_*", "reason": "Replaced by the YEARS_* versions."},
    {"rule": "FLAG_DOCUMENT_*", "reason": "Summarized as N_DOCUMENTS."},
    {"rule": "THIN_FILE, NEVER_BORROWED, SPLIT, FAIR_*", "reason": "Segment and bookkeeping columns, used for evaluation only."},
    {"rule": "SYN_*", "reason": "Synthetic data: only in the real_synthetic proof-of-concept set."},
]

_EXCLUDED_EXACT = {
    "SK_ID_CURR", "TARGET", "CODE_GENDER", "WEEKDAY_APPR_PROCESS_START", "HOUR_APPR_PROCESS_START",
    "THIN_FILE", "NEVER_BORROWED", "SPLIT",
}
_EXCLUDED_PREFIXES = ("EXT_SOURCE_", "AMT_REQ_CREDIT_BUREAU_", "DAYS_", DOC_PREFIX, "FAIR_", "SYN_")
_EXCLUDED_SUFFIXES = ("_SOCIAL_CIRCLE",)


def engineer(df: pd.DataFrame) -> pd.DataFrame:
    """Add readable durations and ratios. Expects the output of clean_application()."""
    out = df.copy()

    def years(col: str) -> pd.Series:
        return -out[col] / 365.25

    out["AGE_YEARS"] = years("DAYS_BIRTH")
    out["YEARS_EMPLOYED"] = years("DAYS_EMPLOYED")  # missing when NOT_EMPLOYED = 1
    out["YEARS_SINCE_REGISTRATION"] = years("DAYS_REGISTRATION")
    out["YEARS_SINCE_ID_PUBLISH"] = years("DAYS_ID_PUBLISH")
    out["YEARS_SINCE_PHONE_CHANGE"] = years("DAYS_LAST_PHONE_CHANGE")

    out["CREDIT_TO_INCOME"] = out["AMT_CREDIT"] / out["AMT_INCOME_TOTAL"]
    out["ANNUITY_TO_INCOME"] = out["AMT_ANNUITY"] / out["AMT_INCOME_TOTAL"]  # affordability proxy
    out["ANNUITY_TO_CREDIT"] = out["AMT_ANNUITY"] / out["AMT_CREDIT"]  # roughly the inverse of the term
    out["GOODS_TO_CREDIT"] = out["AMT_GOODS_PRICE"] / out["AMT_CREDIT"]
    out["EMPLOYED_TO_AGE"] = out["YEARS_EMPLOYED"] / out["AGE_YEARS"]
    out["INCOME_PER_PERSON"] = out["AMT_INCOME_TOTAL"] / out["CNT_FAM_MEMBERS"]

    doc_cols = [c for c in out.columns if c.startswith(DOC_PREFIX)]
    out["N_DOCUMENTS"] = out[doc_cols].sum(axis=1)
    return out


def add_fairness_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Columns for fairness monitoring (Phase 4). Never model inputs."""
    out = df.copy()
    out["FAIR_GENDER"] = out["CODE_GENDER"]
    out["FAIR_AGE_BAND"] = pd.cut(
        out["AGE_YEARS"], [20, 25, 30, 35, 40, 45, 50, 55, 60, 70], right=False,
        labels=["20-24", "25-29", "30-34", "35-39", "40-44", "45-49", "50-54", "55-59", "60+"],
    )
    out["FAIR_REGION_RATING"] = out["REGION_RATING_CLIENT"]
    return out


def is_excluded(col: str) -> bool:
    return (
        col in _EXCLUDED_EXACT
        or col.startswith(_EXCLUDED_PREFIXES)
        or col.endswith(_EXCLUDED_SUFFIXES)
    )


def real_feature_columns(df: pd.DataFrame) -> list[str]:
    return [c for c in df.columns if not is_excluded(c)]


def feature_sets(df: pd.DataFrame) -> dict[str, list[str]]:
    real = real_feature_columns(df)
    return {
        "real": real,
        "real_ext2": real + ["EXT_SOURCE_2"],
        "real_synthetic": real + list(SYN_FEATURES),
    }


def exclusion_report(df: pd.DataFrame) -> pd.DataFrame:
    """Which columns each exclusion rule removes from the real feature set."""
    excluded = [c for c in df.columns if is_excluded(c)]
    rows = []
    for rule in EXCLUSION_RULES:
        patterns = [p.strip() for p in rule["rule"].split(",")]
        matched = [
            c for c in excluded
            if any(
                (p.endswith("*") and c.startswith(p[:-1]))
                or (p.startswith("*") and c.endswith(p[1:]))
                or c == p
                for p in patterns
            )
        ]
        rows.append({"rule": rule["rule"], "columns": len(matched), "reason": rule["reason"]})
    return pd.DataFrame(rows)
