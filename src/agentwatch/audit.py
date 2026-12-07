"""The weekly audit plan, and a simulation of six months of reviews that the platform learns from.

Each week the auditors have a fixed number of review slots:
- ranked slots go to the files with the most evidence, from the last eight weeks, not yet reviewed;
- coverage slots go to outlets nobody has reviewed for four weeks;
- random slots go to files picked by chance from the week's files, before anything else is chosen. They show
  what the ranking misses, and they give a fair estimate of how many files have a problem overall.

Every plan uses only what the bank knew at the end of that week. The simulation stands in for real auditors
(their decisions come from the synthetic truth, with some mistakes) and is labelled as simulated everywhere.

Usage:
  python -m src.agentwatch.audit plan --week 2027-03-06      one week's plan
  python -m src.agentwatch.audit simulate                   26 weeks; writes data/processed/
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from src.agentwatch.agents import agent_scores
from src.agentwatch.checks import CHECKS
from src.agentwatch.data import load
from src.agentwatch.score import alerts, file_scores
from src.config import PROCESSED_DIR, SEED, SYNTHETIC_DIR

SLOTS = 25
SHARES = {"ranked": 0.6, "coverage": 0.2, "random": 0.2}
WINDOW_WEEKS = 8
COVERAGE_WEEKS = 4
LEARN_FROM_WEEK = 6  # weeks of reviews before the model starts ranking
AUDITOR_CATCHES = 0.95  # simulated auditors find 95% of real problems...
AUDITOR_FALSE = 0.02  # ...and wrongly call 2% of sound files defective
FRAUD_SCENARIOS = {"shared_phone_ring", "cross_agent_spread", "fraud_linked"}


def until(tables: dict[str, pd.DataFrame], end: pd.Timestamp) -> dict[str, pd.DataFrame]:
    """The data as the bank had it at the end of `end`'s day."""
    stop = end + pd.Timedelta(days=1)
    t = dict(tables)
    files = tables["files"][pd.to_datetime(tables["files"]["submitted_at"]) < stop]
    t["files"] = files
    keep = tables["files"]["file_id"].isin(files["file_id"])
    for name in ("verifications", "documents"):
        t[name] = tables[name][tables[name]["file_id"].isin(files["file_id"])].copy()
    docs = t["documents"]
    docs.loc[(docs["received_at"] != "") & (pd.to_datetime(docs["received_at"].replace("", None)) >= stop), "received_at"] = ""
    t["fraud_confirmed"] = tables["fraud_confirmed"][pd.to_datetime(tables["fraud_confirmed"]["confirmed_at"]) < stop]
    t["complaints"] = tables["complaints"][pd.to_datetime(tables["complaints"]["received_at"]) < stop]
    assert keep.sum() == len(files)
    return t


def features(found: pd.DataFrame, file_ids: pd.Series, agents: pd.DataFrame, files: pd.DataFrame) -> pd.DataFrame:
    """What the model may use: which checks a file failed, and how its agent compares with its peers."""
    x = pd.crosstab(found["file_id"], found["check"]).reindex(index=file_ids, columns=list(CHECKS), fill_value=0).clip(upper=1)
    agent = files.set_index("file_id").loc[file_ids, "agent_id"]
    x["agent_prob_worse"] = agent.map(agents.set_index("agent_id")["prob_worse"]).fillna(0).to_numpy()
    return x


def week_plan(tables: dict[str, pd.DataFrame], week_end: pd.Timestamp, reviewed: set[str], last_review: dict[str, pd.Timestamp],
              rng: np.random.Generator, slots: int = SLOTS, model: LogisticRegression | None = None) -> pd.DataFrame:
    t = until(tables, week_end)
    found = alerts(t, as_of=week_end)
    scores = file_scores(t, found)
    agents = agent_scores(t, found)
    files = t["files"].assign(when=lambda d: pd.to_datetime(d["submitted_at"]))
    week_start = week_end - pd.Timedelta(days=6)
    this_week = files[files["when"] >= week_start]
    recent = scores[pd.to_datetime(scores["submitted_at"]) >= week_end - pd.Timedelta(weeks=WINDOW_WEEKS)]

    # Random slots come first, from all of this week's files, so they give a fair estimate of the share with
    # a problem. Drawn after the ranking, they would miss exactly the files the ranking took.
    n_rand = min(round(slots * SHARES["random"]), len(this_week))
    picks = rng.choice(this_week["file_id"].to_numpy(), size=n_rand, replace=False) if n_rand > 0 else []
    taken = set(picks) | reviewed
    candidates = recent[(recent["score"] > 0) & ~recent["file_id"].isin(taken)].copy()

    # Ranked slots: by points (ties: the agent's standing), or by the model once it has learned from reviews
    candidates["agent_prob_worse"] = candidates["agent_id"].map(agents.set_index("agent_id")["prob_worse"]).fillna(0)
    if model is not None and len(candidates):
        candidates["priority"] = model.predict_proba(features(found, candidates["file_id"], agents, files))[:, 1]
    else:
        candidates["priority"] = candidates["score"] + candidates["agent_prob_worse"] / 10
    n_ranked = round(slots * SHARES["ranked"])
    ranked = candidates.sort_values("priority", ascending=False).head(n_ranked)
    plan = [pd.DataFrame({"file_id": ranked["file_id"], "route": "ranked", "why": ranked["reasons"]})]
    taken |= set(ranked["file_id"])

    # Coverage slots: one file this week from each outlet nobody has reviewed for four weeks, oldest first
    n_cov = round(slots * SHARES["coverage"])
    stale = [o for o in this_week["outlet_id"].unique()
             if last_review.get(o, pd.Timestamp.min) < week_end - pd.Timedelta(weeks=COVERAGE_WEEKS)]
    stale.sort(key=lambda o: (last_review.get(o, pd.Timestamp.min), o))
    cov = []
    for outlet in stale[:n_cov]:
        pool = this_week[(this_week["outlet_id"] == outlet) & ~this_week["file_id"].isin(taken)]
        if len(pool):
            cov.append(pool["file_id"].iloc[rng.integers(len(pool))])
            taken.add(cov[-1])
    plan.append(pd.DataFrame({"file_id": cov, "route": "coverage", "why": "outlet not reviewed for four weeks"}))
    plan.append(pd.DataFrame({"file_id": picks, "route": "random", "why": "chosen at random"}))
    out = pd.concat(plan, ignore_index=True)
    out["week_end"] = week_end.date()
    out["n_week_files"] = len(this_week)
    return out.merge(files[["file_id", "outlet_id", "agent_id"]], on="file_id")


def simulate(tables: dict[str, pd.DataFrame], seed: int = SEED, slots: int = SLOTS, learn: bool = True) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Run the weekly plan for every week, with simulated auditors; from LEARN_FROM_WEEK the model ranks."""
    rng = np.random.default_rng(seed)
    truth = tables["truth"].set_index("file_id")
    first = pd.to_datetime(tables["files"]["submitted_at"]).min().normalize()
    last = pd.to_datetime(tables["files"]["submitted_at"]).max().normalize()
    weeks = pd.date_range(first + pd.Timedelta(days=6), last, freq="7D")
    reviewed, last_review, reviews, model = set(), {}, [], None
    for i, week_end in enumerate(weeks, 1):
        plan = week_plan(tables, week_end, reviewed, last_review, rng, slots, model if learn else None)
        problem = truth.loc[plan["file_id"], "is_problem"].eq("true").to_numpy()
        found = np.where(problem, rng.random(len(plan)) < AUDITOR_CATCHES, rng.random(len(plan)) < AUDITOR_FALSE)
        scen = truth.loc[plan["file_id"], "scenario"].to_numpy()
        plan["outcome"] = np.where(found, np.where(np.isin(scen, list(FRAUD_SCENARIOS)), "fraud_suspected", "defect_escalated"),
                                   "no_problem")
        plan["is_problem"] = problem
        plan["week"] = i
        plan["model_ranked"] = model is not None and learn
        reviews.append(plan)
        reviewed |= set(plan["file_id"])
        for o in plan["outlet_id"]:
            last_review[o] = week_end
        if learn and i >= LEARN_FROM_WEEK - 1:
            model = train(tables, pd.concat(reviews, ignore_index=True), week_end)
    reviews = pd.concat(reviews, ignore_index=True)
    reviews["reviewer"] = "simulated-auditor"
    return reviews, weekly_results(reviews)


def train(tables: dict[str, pd.DataFrame], reviews: pd.DataFrame, week_end: pd.Timestamp) -> LogisticRegression | None:
    """Learn from the decisions so far which files are worth checking. Features are recomputed as of today."""
    labels = reviews["outcome"] != "no_problem"
    if labels.nunique() < 2:
        return None
    t = until(tables, week_end)
    found = alerts(t, as_of=week_end)
    x = features(found, reviews["file_id"], agent_scores(t, found), t["files"])
    return LogisticRegression(C=1.0, max_iter=1000, random_state=SEED).fit(x, labels)


def weekly_results(reviews: pd.DataFrame) -> pd.DataFrame:
    found = reviews["outcome"] != "no_problem"
    per = reviews.assign(found=found).groupby(["week", "route"]).agg(slots=("file_id", "size"), found=("found", "sum"),
                                                                       problems=("is_problem", "sum"))
    return per.reset_index()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("plan", help="print one week's plan")
    p.add_argument("--week", required=True, help="last day of the week, YYYY-MM-DD")
    p.add_argument("--slots", type=int, default=SLOTS)
    s = sub.add_parser("simulate", help="simulate every week and write the results")
    s.add_argument("--slots", type=int, default=SLOTS)
    for x in (p, s):
        x.add_argument("--data", type=Path, default=SYNTHETIC_DIR)
    s.add_argument("--out", type=Path, default=PROCESSED_DIR)
    args = parser.parse_args()
    tables = load(args.data)
    if args.command == "plan":
        plan = week_plan(tables, pd.Timestamp(args.week), set(), {}, np.random.default_rng(SEED), args.slots)
        print(plan[["route", "file_id", "agent_id", "outlet_id", "why"]].to_string(index=False))
        return
    reviews, weekly = simulate(tables, slots=args.slots)
    args.out.mkdir(parents=True, exist_ok=True)
    reviews.to_csv(args.out / "simulated_reviews.csv", index=False, lineterminator="\n")
    weekly.to_csv(args.out / "weekly_results.csv", index=False, lineterminator="\n")
    totals = weekly.groupby("route")[["slots", "found"]].sum()
    totals["found per slot"] = (totals["found"] / totals["slots"]).round(3)
    print(totals.to_string())


if __name__ == "__main__":
    main()
