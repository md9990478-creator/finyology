"""Load Home Credit tables and define the thin-file (no credit history) segment."""

from __future__ import annotations

import pandas as pd

from src.config import HOME_CREDIT_DIR


def load_application(split: str = "train") -> pd.DataFrame:
    """Main application table: one row per loan application (SK_ID_CURR)."""
    if split not in {"train", "test"}:
        raise ValueError("split must be 'train' or 'test'")
    return pd.read_csv(HOME_CREDIT_DIR / f"application_{split}.csv")


def load_table(name: str, usecols: list[str] | None = None) -> pd.DataFrame:
    """Any other Home Credit table by file name without .csv, e.g. 'bureau'."""
    return pd.read_csv(HOME_CREDIT_DIR / f"{name}.csv", usecols=usecols)


def load_column_descriptions() -> pd.DataFrame:
    """Kaggle's data dictionary (the file is not UTF-8)."""
    return pd.read_csv(HOME_CREDIT_DIR / "HomeCredit_columns_description.csv", encoding="latin-1")


def client_ids(table: str) -> pd.Index:
    """Unique SK_ID_CURR values that appear in a side table such as 'bureau'."""
    return pd.Index(load_table(table, usecols=["SK_ID_CURR"])["SK_ID_CURR"].unique())


def thin_file_mask(app: pd.DataFrame, bureau_ids: pd.Index | None = None) -> pd.Series:
    """True for applicants with no record at all in bureau.csv.

    This is the project's proxy for "clients with no credit history": the lender
    cannot see any credit-bureau record for them.
    """
    if bureau_ids is None:
        bureau_ids = client_ids("bureau")
    return (~app["SK_ID_CURR"].isin(bureau_ids)).rename("THIN_FILE")
