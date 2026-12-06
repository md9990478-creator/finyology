"""Gradient boosting libraries compared on equal terms: LightGBM, XGBoost, CatBoost.

Each library gets the same features, the same number of random-search trials over a comparable
search space, and early stopping on the validation split. Class imbalance (8% defaults) is left
unweighted so predicted probabilities stay close to real default rates; ranking metrics (AUC, KS)
do not need reweighting.

Laptop limits (7.7 GB RAM, about 1 GB of free disk), so state them with the results:
- CatBoost runs with max_ctr_complexity=1, which turns off its combinations of category columns. With
  the default setting it wrote about 1 GB of temporary files and almost filled the disk. This may put
  CatBoost at a disadvantage.
- Every library uses 6 threads to save memory, and learning rates below 0.05 are not searched.
"""

from __future__ import annotations

import time

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import ParameterSampler

LIBRARIES = ["lightgbm", "xgboost", "catboost"]
MAX_ROUNDS = 3000
EARLY_STOP = 100
THREADS = 6
LEARNING_RATES = [0.05, 0.1]
SUBSAMPLES = [0.7, 0.85, 1.0]
COL_SAMPLES = [0.5, 0.7, 0.9]

SEARCH_SPACE = {
    "lightgbm": {"num_leaves": [15, 31, 63, 127], "min_child_samples": [20, 50, 100, 200],
                 "learning_rate": LEARNING_RATES, "subsample": SUBSAMPLES,
                 "colsample_bytree": COL_SAMPLES, "reg_lambda": [0, 1, 5, 10]},
    "xgboost": {"max_depth": [3, 4, 5, 6, 8], "min_child_weight": [1, 5, 10, 20],
                "learning_rate": LEARNING_RATES, "subsample": SUBSAMPLES,
                "colsample_bytree": COL_SAMPLES, "reg_lambda": [0, 1, 5, 10]},
    "catboost": {"depth": [4, 5, 6, 7, 8], "l2_leaf_reg": [1, 3, 5, 10],
                 "learning_rate": LEARNING_RATES, "bagging_temperature": [0, 0.5, 1],
                 "rsm": COL_SAMPLES},
}


def categorical_columns(X: pd.DataFrame) -> list[str]:
    return [c for c in X.columns if isinstance(X[c].dtype, pd.CategoricalDtype)]


def prepare(X: pd.DataFrame, library: str) -> pd.DataFrame:
    """LightGBM and XGBoost read pandas categories directly; CatBoost needs strings without NaN."""
    if library != "catboost":
        return X
    X = X.copy()
    for c in categorical_columns(X):
        X[c] = X[c].astype(object).where(X[c].notna(), "missing").astype(str)
    return X


def make_model(library: str, params: dict, seed: int):
    # Each library is imported only when used, so the website loads just the one it needs.
    if library == "lightgbm":
        from lightgbm import LGBMClassifier
        return LGBMClassifier(n_estimators=MAX_ROUNDS, subsample_freq=1, random_state=seed,
                              n_jobs=THREADS, verbose=-1, **params)
    if library == "xgboost":
        from xgboost import XGBClassifier
        return XGBClassifier(n_estimators=MAX_ROUNDS, tree_method="hist", enable_categorical=True,
                             max_cat_to_onehot=1, eval_metric="auc", early_stopping_rounds=EARLY_STOP,
                             random_state=seed, n_jobs=THREADS, **params)
    if library == "catboost":
        from catboost import CatBoostClassifier
        return CatBoostClassifier(iterations=MAX_ROUNDS, eval_metric="AUC", od_type="Iter",
                                  od_wait=EARLY_STOP, random_seed=seed, verbose=False,
                                  thread_count=THREADS, allow_writing_files=False,
                                  max_ctr_complexity=1, **params)
    raise ValueError(f"unknown library: {library}")


def fit_model(library: str, params: dict, X_train, y_train, X_valid, y_valid, seed: int):
    model = make_model(library, params, seed)
    Xt, Xv = prepare(X_train, library), prepare(X_valid, library)
    if library == "lightgbm":
        from lightgbm import early_stopping
        model.fit(Xt, y_train, eval_X=Xv, eval_y=y_valid, eval_metric="auc",
                  callbacks=[early_stopping(EARLY_STOP, verbose=False)])
    elif library == "xgboost":
        model.fit(Xt, y_train, eval_set=[(Xv, y_valid)], verbose=False)
    else:
        model.fit(Xt, y_train, eval_set=(Xv, y_valid), cat_features=categorical_columns(X_train),
                  use_best_model=True)
    return model


def predict_pd(model, X: pd.DataFrame, library: str) -> np.ndarray:
    return model.predict_proba(prepare(X, library))[:, 1]


def best_iteration(model, library: str) -> int:
    if library == "lightgbm":
        return int(model.best_iteration_)
    if library == "xgboost":
        return int(model.best_iteration)
    return int(model.get_best_iteration())


def tune(library: str, X_train, y_train, X_valid, y_valid, n_trials: int, seed: int, log=print):
    """Random search. Returns (best params, trials table, best fitted model)."""
    sampler = ParameterSampler(SEARCH_SPACE[library], n_iter=n_trials, random_state=seed)
    rows, best = [], None
    for i, params in enumerate(sampler, start=1):
        start = time.perf_counter()
        model = fit_model(library, params, X_train, y_train, X_valid, y_valid, seed)
        auc = roc_auc_score(y_valid, predict_pd(model, X_valid, library))
        seconds = time.perf_counter() - start
        rows.append({"library": library, "trial": i, "valid_auc": auc, "best_iteration": best_iteration(model, library),
                     "seconds": round(seconds, 1), **{f"param_{k}": v for k, v in params.items()}})
        log(f"  {library} trial {i}/{n_trials}: valid AUC {auc:.4f} ({seconds:.0f}s)")
        if best is None or auc > best[1]:
            best = (params, auc, model)
    return best[0], pd.DataFrame(rows), best[2]
