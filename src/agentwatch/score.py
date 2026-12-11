"""Score every file: add up the points of its failed checks and links, and keep the reasons.

Usage: python -m src.agentwatch.score [--data data/synthetic] [--out data/processed]
Writes file_alerts.csv (one row per file and failed check), file_scores.csv (one row per file) and
link_groups.csv (files joined across families).
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from src.agentwatch.checks import CHECKS, file_checks
from src.agentwatch.data import load
from src.agentwatch.links import link_alerts, link_groups
from src.config import PROCESSED_DIR, SYNTHETIC_DIR


def alerts(tables: dict[str, pd.DataFrame], as_of: pd.Timestamp | None = None) -> pd.DataFrame:
    out = pd.concat([file_checks(tables, as_of), link_alerts(tables)], ignore_index=True)
    meta = pd.DataFrame([vars(c) for c in CHECKS.values()]).rename(columns={"code": "check"})
    return out.merge(meta[["check", "points", "clause", "title", "title_ar"]], on="check", how="left")


def strongest_first(found: pd.DataFrame) -> pd.DataFrame:
    """Each file's reasons by points; with the same points, a link to an account confirmed as fraud comes first."""
    order = found.assign(fraud=found["check"].eq("fraud_link_recent"))
    return order.sort_values(["file_id", "points", "fraud"], ascending=[True, False, False]).drop(columns="fraud")


def file_scores(tables: dict[str, pd.DataFrame], found: pd.DataFrame) -> pd.DataFrame:
    """Every file, with its score (0 if nothing was found) and its reasons, strongest first."""
    ranked = strongest_first(found)
    per_file = ranked.groupby("file_id").agg(score=("points", "sum"), checks=("check", ";".join), reasons=("title", " | ".join))
    scores = tables["files"][["file_id", "agent_id", "outlet_id", "submitted_at"]].join(per_file, on="file_id")
    scores = scores.fillna({"score": 0, "checks": "", "reasons": ""}).astype({"score": int})
    return scores.sort_values(["score", "submitted_at"], ascending=[False, True]).reset_index(drop=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data", type=Path, default=SYNTHETIC_DIR)
    parser.add_argument("--out", type=Path, default=PROCESSED_DIR)
    args = parser.parse_args()
    tables = load(args.data)
    found = alerts(tables)
    scores = file_scores(tables, found)
    groups = link_groups(tables)
    args.out.mkdir(parents=True, exist_ok=True)
    found.to_csv(args.out / "file_alerts.csv", index=False, lineterminator="\n")
    scores.to_csv(args.out / "file_scores.csv", index=False, lineterminator="\n")
    groups.to_csv(args.out / "link_groups.csv", index=False, lineterminator="\n")
    print(found["check"].value_counts().to_string())
    print(f"\nfiles with any alert: {(scores['score'] > 0).sum():,} of {len(scores):,}; "
          f"link groups: {groups['group'].nunique()} ({len(groups)} files)")


if __name__ == "__main__":
    main()
