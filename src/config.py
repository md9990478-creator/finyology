"""Project-wide paths and settings. Import from here instead of hard-coding paths."""

from __future__ import annotations

import random
from pathlib import Path

import numpy as np

SEED = 42

ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
HOME_CREDIT_DIR = RAW_DIR / "home-credit"
SYNTHETIC_DIR = DATA_DIR / "synthetic"
PROCESSED_DIR = DATA_DIR / "processed"

MODELS_DIR = ROOT / "models"
REPORTS_DIR = ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"


def set_seed(seed: int = SEED) -> None:
    """Seed Python's and NumPy's global RNGs. Pass `random_state=SEED` to models too."""
    random.seed(seed)
    np.random.seed(seed)
