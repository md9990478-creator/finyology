"""Load the website model, estimate one applicant's PD, and explain it.

The PD is learned from Home Credit applicants (not Egyptian) and calibrated for applicants with no
bureau record. It shows how the method works; it is not a credit assessment of an Egyptian customer.
"""

from __future__ import annotations

import functools

import joblib
import numpy as np
import pandas as pd

from src.config import MODELS_DIR
from src.features.website import CATEGORIES, from_application
from src.models.gbm import best_iteration, categorical_columns, predict_pd, prepare

WEBSITE_MODEL_PATH = MODELS_DIR / "website_model.joblib"

# Training applicants were 20 to 68 years old. Outside that range the model would be guessing.
MIN_AGE, MAX_AGE = 20, 68
NOT_EXPLAINED = {"CONTRACT"}  # the same for every website request, so it is not a reason


@functools.lru_cache(maxsize=1)
def _load(path: str, modified: int) -> dict:
    return joblib.load(path)  # our own file, created by src.models.train


def load_website_model() -> dict | None:
    """The saved model, or None if it has not been trained on this computer."""
    if not WEBSITE_MODEL_PATH.exists():
        return None
    return _load(str(WEBSITE_MODEL_PATH), WEBSITE_MODEL_PATH.stat().st_mtime_ns)


def calibrated_pd(p, bundle: dict) -> np.ndarray:
    """Adjust the model's PD for applicants with no bureau record. The ranking stays the same."""
    p = np.clip(np.asarray(p, dtype=float), 1e-6, 1 - 1e-6)
    intercept, slope = bundle["calibration"]
    return 1 / (1 + np.exp(-(intercept + slope * np.log(p / (1 - p)))))


def risk_level(pd_value: float, bundle: dict) -> str:
    """Level for one PD. "low" only means within the trial approval limit: that limit keeps the approved
    group's average default rate at the benchmark, so one person in it can have a higher PD."""
    if pd_value <= bundle["low_up_to"]:
        return "low"
    return "high" if pd_value >= bundle["high_from"] else "medium"


def contributions(model, library: str, X: pd.DataFrame) -> np.ndarray:
    """SHAP values in log-odds, one column per feature: positive raises the PD. Uses each library's own method."""
    if library == "lightgbm":
        values = model.predict(X, pred_contrib=True)
    elif library == "xgboost":
        import xgboost
        values = model.get_booster().predict(
            xgboost.DMatrix(X, enable_categorical=True), pred_contribs=True,
            iteration_range=(0, best_iteration(model, library) + 1))
    elif library == "catboost":
        from catboost import Pool
        values = model.get_feature_importance(
            Pool(prepare(X, library), cat_features=categorical_columns(X)), type="ShapValues")
    else:
        raise ValueError(f"unknown library: {library}")
    return np.asarray(values)[:, :-1]  # the last column is the model's average, not a feature


def out_of_scope(app: dict) -> str | None:
    """Why the model cannot score this applicant, or None if it can."""
    if app["job"] == "none":
        return "البيانات فيها عدد قليل جدًا من الناس اللي مش شغالين، فالموديل مش هيقدر يقدّر الخطر"
    if not MIN_AGE <= app["age"] <= MAX_AGE:
        return f"الموديل اتدرّب على ناس سنهم من {MIN_AGE} إلى {MAX_AGE} سنة بس"
    return None


def score_application(app: dict, bundle: dict) -> dict:
    """Calibrated PD, risk level, and each feature's effect, strongest first."""
    X = from_application(app)
    unknown = [column for column in CATEGORIES if column not in ("OCCUPATION", "SECTOR") and X[column].isna().any()]
    if unknown:
        raise ValueError(f"missing website answers: {unknown}")
    model, library = bundle["model"], bundle["library"]
    pd_value = float(calibrated_pd(predict_pd(model, X, library), bundle)[0])
    effects = contributions(model, library, X)[0] * bundle["calibration"][1]  # effects after calibration
    pairs = [(name, float(value)) for name, value in zip(X.columns, effects) if name not in NOT_EXPLAINED]
    return {
        "pd": pd_value,
        "level": risk_level(pd_value, bundle),
        "effects": sorted(pairs, key=lambda pair: -abs(pair[1])),
    }
