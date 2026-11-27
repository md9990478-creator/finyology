"""Cleaning rules for the Home Credit application table, from the Phase 1 EDA (notebooks/01_eda.ipynb)."""

from __future__ import annotations

import numpy as np
import pandas as pd

# DAYS_EMPLOYED holds this value (about 1,000 years) instead of a duration for pensioners and the
# unemployed. It means "not employed", not "unknown", and it carries information (default 5.4% vs 8.7%).
EMPLOYED_PLACEHOLDER = 365243

# Incomes above this quantile of the training split are capped (one value is 117 million).
INCOME_CAP_QUANTILE = 0.999

# Building-description columns (about 47 of them) are more than half empty; we drop them.
BUILDING_SUFFIXES = ("_AVG", "_MODE", "_MEDI")


def building_columns(df: pd.DataFrame) -> list[str]:
    return [c for c in df.columns if c.endswith(BUILDING_SUFFIXES)]


def fit_income_cap(train: pd.DataFrame) -> float:
    """Income cap learned on the training split only, so validation and test stay untouched."""
    return float(train["AMT_INCOME_TOTAL"].quantile(INCOME_CAP_QUANTILE))


def clean_application(df: pd.DataFrame, income_cap: float) -> pd.DataFrame:
    """Apply the EDA cleaning rules. Returns a new frame; the input is not modified."""
    out = df.drop(columns=building_columns(df)).copy()

    out["NOT_EMPLOYED"] = (out["DAYS_EMPLOYED"] == EMPLOYED_PLACEHOLDER).astype("int8")
    out.loc[out["NOT_EMPLOYED"] == 1, "DAYS_EMPLOYED"] = np.nan

    # Gender is used only for fairness checks, never as a model input. "XNA" (4 rows) means unknown.
    out["CODE_GENDER"] = out["CODE_GENDER"].replace("XNA", np.nan)

    out["AMT_INCOME_TOTAL"] = out["AMT_INCOME_TOTAL"].clip(upper=income_cap)
    return out
