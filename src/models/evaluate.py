"""Model evaluation in bank terms: ranking (AUC, Gini, KS), calibration, and approval trade-offs."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import brier_score_loss, roc_auc_score, roc_curve

from src.config import SEED

# Evaluation segments: column that marks the segment (None = everyone).
SEGMENTS = {"all": None, "thin_file": "THIN_FILE", "never_borrowed": "NEVER_BORROWED"}
APPROVAL_RATES = (0.5, 0.7, 0.9)


def ks_statistic(y, p) -> float:
    """Kolmogorov-Smirnov: the largest gap between the score distributions of good and bad payers."""
    fpr, tpr, _ = roc_curve(y, p)
    return float(np.max(tpr - fpr))


def bad_rate_at_approval(y, p, approval_rate: float) -> float:
    """Default rate among approved applicants if the bank approves the lowest-PD share."""
    y = np.asarray(y)
    n_approved = int(round(len(y) * approval_rate))
    order = np.argsort(np.asarray(p), kind="mergesort")
    return float(y[order[:n_approved]].mean())


def metrics(y, p) -> dict:
    y = np.asarray(y)
    p = np.asarray(p)
    auc = roc_auc_score(y, p)
    out = {
        "n": len(y),
        "default_rate": float(y.mean()),
        "mean_pd": float(p.mean()),
        "auc": float(auc),
        "gini": float(2 * auc - 1),
        "ks": ks_statistic(y, p),
        "brier": float(brier_score_loss(y, p)),
    }
    for a in APPROVAL_RATES:
        out[f"bad_rate_at_{int(a * 100)}pct_approval"] = bad_rate_at_approval(y, p, a)
    return out


def bootstrap_auc_ci(y, p, n_boot: int = 200, seed: int = SEED, alpha: float = 0.05) -> tuple[float, float]:
    """Percentile bootstrap confidence interval for AUC."""
    rng = np.random.default_rng(seed)
    y = np.asarray(y)
    p = np.asarray(p)
    aucs = []
    for _ in range(n_boot):
        idx = rng.integers(0, len(y), len(y))
        if y[idx].min() != y[idx].max():
            aucs.append(roc_auc_score(y[idx], p[idx]))
    lo, hi = np.quantile(aucs, [alpha / 2, 1 - alpha / 2])
    return float(lo), float(hi)


def segment_metrics(df: pd.DataFrame, p_col: str, with_ci: bool = False) -> pd.DataFrame:
    """Metrics for one prediction column, for every evaluation segment."""
    rows = []
    for name, col in SEGMENTS.items():
        d = df if col is None else df[df[col] == 1]
        row = {"segment": name, **metrics(d["TARGET"], d[p_col])}
        if with_ci:
            row["auc_ci_low"], row["auc_ci_high"] = bootstrap_auc_ci(d["TARGET"], d[p_col])
        rows.append(row)
    return pd.DataFrame(rows)


def cutoff_for_default_rate(y, p, target: float) -> float | None:
    """Highest PD cut-off whose approved group (PD <= cut-off) defaults at `target` or less.

    Choose it on validation and measure it on test. None means no group is safe enough.
    """
    order = np.argsort(np.asarray(p), kind="mergesort")
    p_sorted, y_sorted = np.asarray(p)[order], np.asarray(y)[order]
    default_rate = np.cumsum(y_sorted) / np.arange(1, len(y_sorted) + 1)
    # Applicants with the same PD are approved or declined together.
    last_of_tie = np.append(p_sorted[1:] != p_sorted[:-1], True)
    allowed = np.flatnonzero((default_rate <= target) & last_of_tie)
    return float(p_sorted[allowed[-1]]) if len(allowed) else None


def wilson_interval(events: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% confidence interval for a rate such as the default rate."""
    if n == 0:
        return float("nan"), float("nan")
    rate = events / n
    centre = (rate + z**2 / (2 * n)) / (1 + z**2 / n)
    half = z * np.sqrt(rate * (1 - rate) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    return float(centre - half), float(centre + half)


def approval_at_cutoff(y, p, cutoff: float | None) -> dict:
    """How many applicants a PD cut-off approves, and how many of those default.

    Precision and recall treat "above the cut-off" as the warning: precision is the share of those
    applicants who defaulted, and recall is the share of all defaults that were above the cut-off.
    """
    y = np.asarray(y)
    approved = np.zeros(len(y), dtype=bool) if cutoff is None else np.asarray(p) <= cutoff
    n, defaults = int(approved.sum()), int(y[approved].sum())
    low, high = wilson_interval(defaults, n)
    above, caught = len(y) - n, int(y.sum()) - defaults
    return {"n": len(y), "approved": n, "approval_rate": n / len(y), "defaults": defaults,
            "default_rate": defaults / n if n else float("nan"), "ci_low": low, "ci_high": high,
            "precision": caught / above if above else float("nan"),
            "recall": caught / int(y.sum()) if y.any() else float("nan")}


def calibration_table(y, p, bins: int = 10) -> pd.DataFrame:
    """Mean predicted PD vs. observed default rate, by PD decile."""
    d = pd.DataFrame({"y": np.asarray(y), "p": np.asarray(p)})
    d["bin"] = pd.qcut(d["p"], bins, labels=False, duplicates="drop") + 1
    return d.groupby("bin").agg(n=("y", "size"), mean_pd=("p", "mean"), observed=("y", "mean")).reset_index()
