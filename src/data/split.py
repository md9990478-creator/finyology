"""Train / validation / test split: 70 / 15 / 15, stratified by default and thin-file status, fixed seed."""

from __future__ import annotations

import pandas as pd
from sklearn.model_selection import train_test_split

from src.config import SEED


def assign_splits(df: pd.DataFrame, seed: int = SEED) -> pd.Series:
    """Return a SPLIT label ("train", "valid", "test") for every row of df.

    Stratifying on TARGET x THIN_FILE keeps the default rate and the thin-file share the same in
    every split, so thin-file results in validation and test are comparable.
    """
    strata = df["TARGET"].astype(int) * 2 + df["THIN_FILE"].astype(int)
    train_idx, rest_idx = train_test_split(df.index, test_size=0.30, stratify=strata, random_state=seed)
    valid_idx, test_idx = train_test_split(
        rest_idx, test_size=0.50, stratify=strata.loc[rest_idx], random_state=seed
    )
    split = pd.Series("train", index=df.index, name="SPLIT")
    split.loc[valid_idx] = "valid"
    split.loc[test_idx] = "test"
    return split
