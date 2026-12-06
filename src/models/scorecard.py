"""Bank-style baseline: logistic regression on WoE-binned features, turned into a points scorecard.

Score scaling: 600 points at good:bad odds of 50:1, and every 20 points double the odds (PDO = 20).
A higher score means a safer applicant.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

from src.features.woe import Binning, fit_all, transform_woe

PDO = 20
BASE_SCORE = 600
BASE_ODDS = 50
MIN_IV = 0.02
FACTOR = PDO / np.log(2)
OFFSET = BASE_SCORE - FACTOR * np.log(BASE_ODDS)


def pd_to_score(pd_values) -> np.ndarray:
    p = np.clip(np.asarray(pd_values, dtype=float), 1e-6, 1 - 1e-6)
    return OFFSET + FACTOR * np.log((1 - p) / p)


@dataclass
class Scorecard:
    binnings: dict[str, Binning]
    features: list[str]
    model: LogisticRegression
    C: float

    def woe_frame(self, df: pd.DataFrame) -> pd.DataFrame:
        return pd.DataFrame({f: transform_woe(df[f], self.binnings[f]) for f in self.features}, index=df.index)

    def predict_pd(self, df: pd.DataFrame) -> np.ndarray:
        return self.model.predict_proba(self.woe_frame(df))[:, 1]

    def score(self, df: pd.DataFrame) -> np.ndarray:
        return pd_to_score(self.predict_pd(df))

    def points_table(self) -> pd.DataFrame:
        """Points per bin. Total score = base points + the points of the applicant's bin in every feature."""
        rows = [{"feature": "(base points)", "bin": "", "woe": np.nan,
                 "points": OFFSET - FACTOR * float(self.model.intercept_[0])}]
        for f, coef in zip(self.features, self.model.coef_[0]):
            for _, r in self.binnings[f].table.iterrows():
                rows.append({"feature": f, "bin": r["bin"], "woe": r["woe"], "points": -FACTOR * coef * r["woe"]})
        out = pd.DataFrame(rows)
        out["points"] = out["points"].round(1)
        return out


def _fit_lr(X_train, y_train, X_valid, y_valid, c_grid):
    best = None
    for c in c_grid:
        lr = LogisticRegression(C=c, max_iter=2000)
        lr.fit(X_train, y_train)
        auc = roc_auc_score(y_valid, lr.predict_proba(X_valid)[:, 1])
        if best is None or auc > best[2]:
            best = (lr, c, auc)
    return best[0], best[1]


def fit_scorecard(train: pd.DataFrame, valid: pd.DataFrame, features: list[str],
                  c_grid=(0.01, 0.1, 1.0)) -> Scorecard:
    """Keep features with IV >= MIN_IV, fit the regression, and drop features whose coefficient
    has the wrong sign (a higher WoE must mean a lower PD) until every sign is right."""
    binnings = fit_all(train, features)
    selected = sorted([f for f in features if binnings[f].iv >= MIN_IV], key=lambda f: -binnings[f].iv)

    while True:
        sc = Scorecard(binnings, selected, LogisticRegression(), 0.0)
        X_train, X_valid = sc.woe_frame(train), sc.woe_frame(valid)
        model, c = _fit_lr(X_train, train["TARGET"], X_valid, valid["TARGET"], c_grid)
        coefs = pd.Series(model.coef_[0], index=selected)
        wrong = coefs[coefs > 0]
        if wrong.empty:
            return Scorecard(binnings, selected, model, c)
        selected.remove(wrong.idxmax())
