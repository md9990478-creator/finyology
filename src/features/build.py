"""Phase 2 pipeline: split, clean, engineer features, add synthetic data, save.

Run from the repo root (with the virtual environment active):
    python -m src.features.build

Outputs (git-ignored, regenerated from the fixed seed):
    data/processed/features.parquet             one row per applicant: features, label, split, segments
    data/processed/build_info.json              income cap, row counts, seed
    data/synthetic/synthetic_alt_data.parquet   the SYN_ columns on their own
"""

from __future__ import annotations

import json

import pandas as pd

from src.config import PROCESSED_DIR, SEED, SYNTHETIC_DIR, set_seed
from src.data.clean import building_columns, clean_application, fit_income_cap
from src.data.load import client_ids, load_application, thin_file_mask
from src.data.split import assign_splits
from src.data.synthetic import generate_synthetic
from src.features.engineer import add_fairness_columns, engineer, feature_sets

FEATURES_PATH = PROCESSED_DIR / "features.parquet"
BUILD_INFO_PATH = PROCESSED_DIR / "build_info.json"
SYNTHETIC_PATH = SYNTHETIC_DIR / "synthetic_alt_data.parquet"


def build(save: bool = True, seed: int = SEED) -> pd.DataFrame:
    set_seed(seed)
    app = load_application("train")

    # Segments, used for evaluation only (never model inputs)
    app["THIN_FILE"] = thin_file_mask(app, client_ids("bureau")).astype("int8")
    prev_ids = client_ids("previous_application")
    app["NEVER_BORROWED"] = ((app["THIN_FILE"] == 1) & ~app["SK_ID_CURR"].isin(prev_ids)).astype("int8")

    # Split first, so anything learned from data (the income cap) uses the training rows only
    app["SPLIT"] = assign_splits(app, seed)
    income_cap = fit_income_cap(app[app["SPLIT"] == "train"])
    n_building = len(building_columns(app))

    df = add_fairness_columns(engineer(clean_application(app, income_cap)))
    syn = generate_synthetic(df, seed)
    df = df.merge(syn, on="SK_ID_CURR", how="left", validate="one_to_one")

    for col in df.columns:
        if df[col].dtype == object or isinstance(df[col].dtype, pd.StringDtype):
            df[col] = df[col].astype("category")

    if save:
        PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
        SYNTHETIC_DIR.mkdir(parents=True, exist_ok=True)
        df.to_parquet(FEATURES_PATH, index=False)
        syn.to_parquet(SYNTHETIC_PATH, index=False)
        info = {
            "seed": seed,
            "rows": len(df),
            "rows_by_split": df["SPLIT"].value_counts().to_dict(),
            "income_cap": income_cap,
            "building_columns_dropped": n_building,
            "feature_set_sizes": {k: len(v) for k, v in feature_sets(df).items()},
        }
        BUILD_INFO_PATH.write_text(json.dumps(info, indent=2))
    return df


def load_features() -> pd.DataFrame:
    """Load the saved feature table (run build() first)."""
    return pd.read_parquet(FEATURES_PATH)


if __name__ == "__main__":
    data = build()
    sizes = {k: len(v) for k, v in feature_sets(data).items()}
    print(f"Saved {len(data):,} rows to {FEATURES_PATH.name}. Feature sets: {sizes}")
