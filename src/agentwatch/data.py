"""Shared helpers: load the tables, count working days, and mask national IDs for display."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src.agentwatch import schema
from src.agentwatch.clean import clean

# Sunday to Thursday, as in src/agentwatch/egypt.py (numpy writes the week from Monday).
WEEKMASK = "Mon Tue Wed Thu Sun"
DOC_DEADLINE = 30  # working days (clause 10-11)


def load(data_dir: Path) -> dict[str, pd.DataFrame]:
    """Read every template table as text, with its values cleaned (clean.py); add truth/files.csv when it exists (synthetic data only)."""
    tables = {t.name: clean(pd.read_csv(data_dir / f"{t.name}.csv", dtype=str, keep_default_na=False)) for t in schema.TABLES}
    truth = data_dir / "truth" / "files.csv"
    if truth.exists():
        tables["truth"] = pd.read_csv(truth, dtype=str, keep_default_na=False)
    return tables


def working_days(start, end) -> np.ndarray:
    """Working days after `start`, up to and including `end` (both dates or date-times)."""
    s = pd.to_datetime(pd.Series(start)).dt.normalize().to_numpy("datetime64[D]") + 1
    e = pd.to_datetime(pd.Series(end)).dt.normalize().to_numpy("datetime64[D]") + 1
    return np.busday_count(s, e, weekmask=WEEKMASK)


def as_of_date(tables: dict[str, pd.DataFrame]) -> pd.Timestamp:
    """The data date: the last day anything happened in the data."""
    return pd.to_datetime(tables["files"]["submitted_at"]).max().normalize()


def file_frame(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Files with their outlet, agent and identity-check details, and `when` as a date-time."""
    files = tables["files"].merge(tables["outlets"], on=["outlet_id", "agent_id"], how="left")
    files = files.merge(tables["agents"][["agent_id", "agent_type", "allowed_products"]], on="agent_id", how="left")
    files = files.merge(tables["verifications"][["file_id", "route", "result"]], on="file_id", how="left")
    files["when"] = pd.to_datetime(files["submitted_at"])
    return files


def mask_id(national_id: str) -> str:
    """Show only the last four digits of a national ID."""
    return "*" * 10 + national_id[-4:] if len(national_id) == 14 else "*" * len(national_id)
