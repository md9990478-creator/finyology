"""Weight of Evidence (WoE) binning and Information Value (IV) for the scorecard baseline.

For each bin:  WoE = ln(share of non-defaulters in the bin / share of defaulters in the bin).
A positive WoE means safer than average. IV = sum over bins of (good share - bad share) x WoE.

Rules of thumb for IV: < 0.02 not useful, 0.02-0.1 weak, 0.1-0.3 medium, 0.3-0.5 strong,
> 0.5 suspiciously strong (check for leakage).

Fit on the training split only. Missing values get their own bin, and rare categories (< 1%) are
merged into "Other". Bins are not forced to be monotonic here; Phase 3 can merge bins for the final
scorecard.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

MISSING = "Missing"
OTHER = "Other"


@dataclass
class Binning:
    feature: str
    kind: str  # "numeric" or "categorical"
    edges: list[float] | None
    categories: list[str] | None
    table: pd.DataFrame  # one row per bin: n, bad, good, default_rate, woe, iv_part
    iv: float

    def woe_map(self) -> dict[str, float]:
        return dict(zip(self.table["bin"], self.table["woe"]))


def iv_strength(iv: float) -> str:
    if iv < 0.02:
        return "not useful"
    if iv < 0.1:
        return "weak"
    if iv < 0.3:
        return "medium"
    if iv < 0.5:
        return "strong"
    return "very strong (check leakage)"


def _is_categorical(x: pd.Series, max_unique: int = 12) -> bool:
    return not pd.api.types.is_numeric_dtype(x) or x.nunique(dropna=True) <= max_unique


def _as_text(x: pd.Series) -> pd.Series:
    return x.astype(object).where(x.notna(), MISSING).astype(str)


def _labels_categorical(x: pd.Series, categories: list[str]) -> pd.Series:
    s = _as_text(x)
    return s.where(s.isin(categories + [MISSING]), OTHER)


def _labels_numeric(x: pd.Series, edges: list[float]) -> pd.Series:
    labels = pd.cut(x.astype(float), edges, right=False).astype(str)
    labels[x.isna().to_numpy()] = MISSING
    return labels


def fit_binning(x: pd.Series, y: pd.Series, max_bins: int = 10, rare_share: float = 0.01) -> Binning:
    """Bin one feature and compute WoE per bin and the feature's IV."""
    if _is_categorical(x):
        shares = _as_text(x).value_counts(normalize=True)
        categories = [c for c in shares.index if c != MISSING and shares[c] >= rare_share]
        labels, edges, kind = _labels_categorical(x, categories), None, "categorical"
        order = categories + [OTHER, MISSING]
    else:
        values = x.to_numpy(dtype=float)
        quantiles = np.unique(np.nanquantile(values, np.linspace(0, 1, max_bins + 1)))
        edges = [-np.inf] + list(quantiles[1:-1]) + [np.inf]
        labels, categories, kind = _labels_numeric(x, edges), None, "numeric"
        empty = pd.cut(pd.Series([], dtype=float), edges, right=False)
        order = [str(c) for c in empty.cat.categories] + [MISSING]

    t = (pd.DataFrame({"bin": labels.to_numpy(), "y": np.asarray(y)})
           .groupby("bin")["y"].agg(n="size", bad="sum"))
    t = t.reindex([o for o in order if o in t.index])
    t["good"] = t["n"] - t["bad"]

    k = len(t)
    good_share = (t["good"] + 0.5) / (t["good"].sum() + 0.5 * k)  # +0.5 avoids log(0)
    bad_share = (t["bad"] + 0.5) / (t["bad"].sum() + 0.5 * k)
    t["default_rate"] = t["bad"] / t["n"]
    t["woe"] = np.log(good_share / bad_share)
    t["iv_part"] = (good_share - bad_share) * t["woe"]
    t = t.reset_index()
    return Binning(str(x.name), kind, edges, categories, t, float(t["iv_part"].sum()))


def transform_woe(x: pd.Series, binning: Binning) -> pd.Series:
    """Replace values by their bin's WoE. Bins unseen in training get 0 (neutral)."""
    if binning.kind == "categorical":
        labels = _labels_categorical(x, binning.categories)
    else:
        labels = _labels_numeric(x, binning.edges)
    return labels.map(binning.woe_map()).fillna(0.0).astype(float)


def fit_all(df: pd.DataFrame, features: list[str], target: str = "TARGET") -> dict[str, Binning]:
    return {f: fit_binning(df[f], df[target]) for f in features}


def iv_table(binnings: dict[str, Binning]) -> pd.DataFrame:
    rows = [{"feature": f, "iv": b.iv, "strength": iv_strength(b.iv), "bins": len(b.table)}
            for f, b in binnings.items()]
    return pd.DataFrame(rows).sort_values("iv", ascending=False).reset_index(drop=True)
