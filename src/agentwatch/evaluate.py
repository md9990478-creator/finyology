"""Phase 4: compare review methods with the same budget, check fairness, and estimate the business value.

Every result here is a result on planted scenarios in synthetic data. The truth table is read only in this
module and in the notebooks, never by the platform itself.

Methods, each with the same number of reviews a week:
- random review: files picked by chance from the week's files;
- rules only: the files with the most points from the file checks, without the links between files;
- rules + links: the same, with the links (shared phones, duplicate IDs, links to fraud accounts);
- the Agent Watch plan: ranked, coverage and random slots, with the agent score and learning (audit.py).
When a ranking has fewer candidates than slots, the rest of the slots are filled at random from the week's files,
so every method uses the whole budget.

Usage: python -m src.agentwatch.evaluate      writes the summary tables to reports/tables/
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score

from src.agentwatch import audit
from src.agentwatch.agents import agent_scores
from src.agentwatch.data import file_frame, load
from src.agentwatch.egypt import GOVERNORATES
from src.agentwatch.score import alerts
from src.config import REPORTS_DIR, SEED, SYNTHETIC_DIR

LINK_CHECKS = {"shared_phone", "shared_phone_agents", "duplicate_id", "fraud_link_recent", "fraud_link_old"}
METHODS = ["random review", "rules only", "rules + links", "Agent Watch plan"]
MINUTES_PER_REVIEW = 20  # assumption, to agree with the bank: one auditor reviewing one agent file
AGE_BANDS = [(18, 24), (25, 34), (35, 49), (50, 64), (65, 120)]


@dataclass
class Week:
    number: int
    end: pd.Timestamp
    this_week: np.ndarray  # files submitted this week
    recent: pd.DataFrame  # files of the last eight weeks with their points: rules only, and rules + links
    found: pd.DataFrame  # every alert known at the end of the week


def weeks(tables: dict[str, pd.DataFrame]) -> list[Week]:
    """What the bank knew at the end of each week: the slow part, computed once for every method."""
    first = pd.to_datetime(tables["files"]["submitted_at"]).min().normalize()
    last = pd.to_datetime(tables["files"]["submitted_at"]).max().normalize()
    out = []
    for i, end in enumerate(pd.date_range(first + pd.Timedelta(days=6), last, freq="7D"), 1):
        t = audit.until(tables, end)
        found = alerts(t, as_of=end)
        files = t["files"][["file_id", "submitted_at"]].assign(when=lambda d: pd.to_datetime(d["submitted_at"]))
        points = found.assign(rule=~found["check"].isin(LINK_CHECKS)).pivot_table(
            index="file_id", columns="rule", values="points", aggfunc="sum", fill_value=0)
        files["rules"] = files["file_id"].map(points.get(True, pd.Series(dtype=int))).fillna(0)
        files["links"] = files["file_id"].map(points.get(False, pd.Series(dtype=int))).fillna(0)
        files["rules + links"] = files["rules"] + files["links"]
        recent = files[files["when"] >= end - pd.Timedelta(weeks=audit.WINDOW_WEEKS)]
        this_week = files.loc[files["when"] >= end - pd.Timedelta(days=6), "file_id"].to_numpy()
        out.append(Week(i, end, this_week, recent, found))
    return out


def compare(tables: dict[str, pd.DataFrame], all_weeks: list[Week], slots: int = audit.SLOTS,
            seed: int = SEED) -> pd.DataFrame:
    """One row per review: which method chose which file in which week, and whether it holds a problem."""
    problem = tables["truth"].set_index("file_id")["is_problem"].eq("true")
    rows = []
    for method in METHODS[:3]:
        rng = np.random.default_rng(seed)
        reviewed: set[str] = set()
        for w in all_weeks:
            chosen: list[str] = []
            if method != "random review":
                col = "rules" if method == "rules only" else "rules + links"
                cand = w.recent[(w.recent[col] > 0) & ~w.recent["file_id"].isin(reviewed)]
                chosen = cand.sort_values([col, "when"], ascending=[False, True])["file_id"].head(slots).tolist()
            skip = reviewed | set(chosen)
            pool = np.array([f for f in w.this_week if f not in skip])
            extra = rng.choice(pool, size=min(slots - len(chosen), len(pool)), replace=False) if len(pool) else []
            picks = pd.DataFrame({"file_id": chosen + list(extra), "route": ["ranked"] * len(chosen) + ["random"] * len(extra)})
            rows.append(picks.assign(method=method, week=w.number))
            reviewed |= set(picks["file_id"])
    plan, _ = audit.simulate(tables, seed=seed, slots=slots)
    rows.append(plan[["file_id", "route", "week"]].assign(method="Agent Watch plan"))
    out = pd.concat(rows, ignore_index=True)
    out["is_problem"] = out["file_id"].map(problem).to_numpy()
    return out


def summary(reviews: pd.DataFrame, tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n_problems = int(tables["truth"]["is_problem"].eq("true").sum())
    s = reviews.groupby("method", sort=False).agg(reviews=("file_id", "size"), problems_found=("is_problem", "sum"))
    s["problems per review"] = s["problems_found"] / s["reviews"]
    s["share of all problem files found"] = s["problems_found"] / n_problems
    s["harmless files reviewed"] = s["reviews"] - s["problems_found"]
    return s.reindex(METHODS)


def outlet_coverage(reviews: pd.DataFrame, tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """How many outlets each method reviewed at least once, and by which week every outlet had been reviewed."""
    outlet = tables["files"].set_index("file_id")["outlet_id"]
    outlets = tables["files"]["outlet_id"].unique()
    rows = []
    for method, r in reviews.groupby("method", sort=False):
        first = r.assign(outlet=r["file_id"].map(outlet)).groupby("outlet")["week"].min().reindex(outlets)
        rows.append({"method": method, "outlets": len(outlets), "outlets reviewed": int(first.notna().sum()),
                     "never reviewed": int(first.isna().sum()),
                     "every outlet reviewed by week": int(first.max()) if first.notna().all() else None})
    return pd.DataFrame(rows).set_index("method").reindex(METHODS)


def by_scenario(reviews: pd.DataFrame, tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """For each planted problem: the share of its files that each method reviewed."""
    truth = tables["truth"]
    planted = truth[truth["kind"] == "planted_problem"]
    size = planted["scenario"].value_counts()
    hit = reviews.merge(planted[["file_id", "scenario"]], on="file_id").groupby(["scenario", "method"]).size()
    out = (hit.unstack(fill_value=0).reindex(index=size.index, columns=METHODS, fill_value=0).div(size, axis=0))
    out.insert(0, "files", size)
    return out


def with_groups(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Files with the groups used for fairness: area, governorate, age band and gender."""
    files = file_frame(tables)
    age = (files["when"] - pd.to_datetime(files["birth_date"])).dt.days // 365.25
    files["age band"] = pd.cut(age, [a - 0.5 for a, _ in AGE_BANDS] + [AGE_BANDS[-1][1] + 0.5],
                               labels=[f"{a}-{b}" if b < 120 else f"{a}+" for a, b in AGE_BANDS])
    files["governorate name"] = files["governorate"].map(lambda c: GOVERNORATES.get(c, ("other",))[0])
    files["gender"] = files["gender"].map({"M": "men", "F": "women"})
    return files


def naive_flags(tables: dict[str, pd.DataFrame]) -> pd.Series:
    """The careless versions of four checks (as in notebook 02): any file flagged by any of them."""
    files = file_frame(tables)
    hour = files["when"].dt.hour
    has_address = set(tables["documents"].query("doc_type == 'address_proof' and received_at != ''")["file_id"])
    fraud = tables["fraud_confirmed"]
    flag = (((hour < 8) | (hour >= 17))
            | (files["phone"].map(files["phone"].value_counts()) > 1)
            | ~files["file_id"].isin(has_address)
            | (files["phone"].isin(fraud["phone"]) & ~files["file_id"].isin(fraud["account_ref"])))
    return pd.Series(flag.to_numpy(), index=files["file_id"])


def false_flags(tables: dict[str, pd.DataFrame], found: pd.DataFrame, group: str) -> pd.DataFrame:
    """Harmless files flagged, per group: by the careful checks and by naive rules."""
    files = with_groups(tables)
    harmless = files["file_id"].map(tables["truth"].set_index("file_id")["is_problem"].ne("true"))
    files = files[harmless.to_numpy()]
    files["careful"] = files["file_id"].isin(found["file_id"])
    files["naive"] = files["file_id"].map(naive_flags(tables)).to_numpy()
    out = files.groupby(group, observed=True).agg(harmless_files=("file_id", "size"), careful_flags=("careful", "sum"),
                                                  naive_flags=("naive", "sum"))
    out["careful rate"] = out["careful_flags"] / out["harmless_files"]
    out["naive rate"] = out["naive_flags"] / out["harmless_files"]
    return out


def agents_by_area(tables: dict[str, pd.DataFrame], found: pd.DataFrame) -> pd.DataFrame:
    """Agents needing review, by area, when compared with similar agents or with all agents."""
    truth = tables["truth"]
    planted = set(truth.loc[truth["kind"] == "planted_problem", "agent_id"])
    rows = []
    for how in ("similar", "all"):
        a = agent_scores(tables, found, compare_with=how)
        a["has planted problem"] = a["agent_id"].isin(planted)
        for area, g in a.groupby("area"):
            need = g[g["needs_review"]]
            rows.append({"compared with": f"{how} agents", "area": area, "agents": len(g), "need review": len(need),
                         "of them without a planted problem": int((~need["has planted problem"]).sum())})
    return pd.DataFrame(rows).set_index(["compared with", "area"])


def learning_check(tables: dict[str, pd.DataFrame], all_weeks: list[Week], plan: pd.DataFrame) -> pd.DataFrame:
    """From week LEARN_FROM_WEEK: rank each week's recent files by points, and by a model trained on the
    simulated decisions of earlier weeks. PR-AUC (average precision) against the planted truth."""
    problem = tables["truth"].set_index("file_id")["is_problem"].eq("true")
    plan = plan.assign(found=plan["outcome"] != "no_problem")
    rows = []
    for prev, w in zip(all_weeks, all_weeks[1:]):
        if w.number < audit.LEARN_FROM_WEEK:
            continue
        past = plan[plan["week"] < w.number]
        t_prev = audit.until(tables, prev.end)
        x_past = audit.features(prev.found, past["file_id"], agent_scores(t_prev, prev.found), t_prev["files"])
        model = LogisticRegression(C=1.0, max_iter=1000, random_state=SEED).fit(x_past, past["found"])
        recent = w.recent[~w.recent["file_id"].isin(past["file_id"])]
        t = audit.until(tables, w.end)
        agents = agent_scores(t, w.found)
        x = audit.features(w.found, recent["file_id"], agents, t["files"])
        y = recent["file_id"].map(problem).to_numpy()
        points = recent["rules + links"].to_numpy() + x["agent_prob_worse"].to_numpy() / 10
        rows.append({"week": w.number, "files": len(recent), "problem files": int(y.sum()),
                     "PR-AUC points": average_precision_score(y, points),
                     "PR-AUC learning": average_precision_score(y, model.predict_proba(x)[:, 1])})
    return pd.DataFrame(rows).set_index("week")


def business_value(summ: pd.DataFrame, minutes: float = MINUTES_PER_REVIEW) -> pd.DataFrame:
    """Reviewer time per problem found, and the hours random review would need to find as many problems
    as the Agent Watch plan. An estimate: the minutes per review are an assumption."""
    out = summ[["reviews", "problems_found"]].copy()
    out["reviews per problem found"] = out["reviews"] / out["problems_found"]
    out["reviewer minutes per problem found"] = out["reviews per problem found"] * minutes
    target = out.loc["Agent Watch plan", "problems_found"]
    out["hours to find the plan's number of problems"] = target * out["reviews per problem found"] * minutes / 60
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data", type=Path, default=SYNTHETIC_DIR)
    parser.add_argument("--out", type=Path, default=REPORTS_DIR / "tables")
    args = parser.parse_args()
    tables = load(args.data)
    all_weeks = weeks(tables)
    reviews = compare(tables, all_weeks)
    summ = summary(reviews, tables)
    args.out.mkdir(parents=True, exist_ok=True)
    summ.to_csv(args.out / "04_methods.csv", lineterminator="\n")
    by_scenario(reviews, tables).to_csv(args.out / "04_by_scenario.csv", lineterminator="\n")
    business_value(summ).to_csv(args.out / "04_business_value.csv", lineterminator="\n")
    print(summ.round(3).to_string())


if __name__ == "__main__":
    main()
