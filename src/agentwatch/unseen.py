"""Problems the checks were not designed for: what does Agent Watch miss?

Reads the messy data (mess.py) and plants six problems that no check looks for, each at two agents that had no
planted problem and were not marked for review. They were chosen before any result was seen, and no check was changed to find them. Then it
measures how many of their files are flagged, how many the weekly plan reviews and through which slots, and how
many random review would have seen.

- same_address: unrelated customers registered at one address, each with a phone of their own
- rushed: files sent one to three minutes apart, too fast for a real identity check
- invented_ids: made-up national IDs with serial numbers in a row; the birth date and gender digits are right
- impossible_governorate: a national ID whose birth-governorate code does not exist
- verified_later: the identity check was recorded days after the file was sent
- no_consent: real people's details used without their knowledge; the file itself looks perfect, and a few
  customers complain later

Simulated auditors find 95% of the problems they review. For no_consent that is generous: it needs a call to the
customer. Everything here is synthetic. Usage: python -m src.agentwatch.unseen [--seed 42] [--repeat 10]
--repeat also plants them again with seeds 1 to N and writes the average, because one run rests on few files.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from src.agentwatch import audit, clean
from src.agentwatch.agents import agent_scores
from src.agentwatch.data import load
from src.agentwatch.egypt import BORN_ABROAD, GOVERNORATES
from src.agentwatch.mess import MESSY_DIR, read_raw
from src.agentwatch.score import alerts
from src.config import DATA_DIR, REPORTS_DIR, SEED

UNSEEN_DIR = DATA_DIR / "synthetic_unseen"
AGENTS_EACH = 2
FILES_EACH = 15  # files per agent
COMPLAINTS_EACH = 3  # no_consent: complaints per agent
SCENARIOS = ("same_address", "rushed", "invented_ids", "impossible_governorate", "verified_later", "no_consent")
NO_SUCH_GOVERNORATE = [f"{n:02d}" for n in range(1, 100) if f"{n:02d}" not in GOVERNORATES and f"{n:02d}" != BORN_ABROAD]


def stamp(when: pd.Timestamp) -> str:
    return f"{when:%Y-%m-%d %H:%M}"


def plant(tables: dict[str, pd.DataFrame], seed: int = SEED) -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(seed)
    t = {name: df.copy() for name, df in tables.items()}
    files, ver = t["files"].set_index("file_id", drop=False), t["verifications"].set_index("file_id", drop=False)
    truth = t["truth"].set_index("file_id", drop=False)
    has_problem = set(truth.loc[truth["kind"] == "planted_problem", "agent_id"])
    cleaned = {name: clean.clean(df) for name, df in tables.items()}
    scores = agent_scores(cleaned, alerts(cleaned))
    has_problem |= set(scores.loc[scores["needs_review"], "agent_id"])
    sound = files[files.index.isin(truth.index[(truth["kind"] == "normal") & (truth["mess"] == "")])]
    sound = sound[~sound.index.isin(t["fraud_confirmed"]["account_ref"])]
    size = sound[~sound["agent_id"].isin(has_problem)].groupby("agent_id").size()
    agents = rng.choice(size.index[size >= 4 * FILES_EACH].to_numpy(), size=AGENTS_EACH * len(SCENARIOS), replace=False)
    complaints = []

    for k, agent in enumerate(agents):
        scenario = SCENARIOS[k % len(SCENARIOS)]
        mine = sound[sound["agent_id"] == agent]
        mine = mine[mine["outlet_id"] == mine["outlet_id"].mode().iloc[0]].sort_values("submitted_at")
        ids = mine.index[np.sort(rng.choice(len(mine), size=FILES_EACH, replace=False))]
        if scenario == "same_address":
            files.loc[ids, "address_id"] = files.loc[ids[0], "address_id"]
        elif scenario == "rushed":  # five files in a row on three days; each batch starts at its first file's time
            for batch in np.array_split(ids.to_numpy(), FILES_EACH // 5):
                close = t["outlets"].set_index("outlet_id").loc[files.loc[batch[0], "outlet_id"], "close_time"]
                when = pd.Timestamp(files.loc[batch[0], "submitted_at"])
                when = min(when, pd.Timestamp(f"{when:%Y-%m-%d} {close}") - pd.Timedelta(minutes=20))
                shift = when.normalize() - pd.to_datetime(files.loc[batch, "submitted_at"]).dt.normalize()
                docs = t["documents"]
                for fid in batch:
                    files.loc[fid, "submitted_at"], ver.loc[fid, "verified_at"] = stamp(when), stamp(when + pd.Timedelta(minutes=1))
                    when += pd.Timedelta(minutes=int(rng.integers(1, 4)))
                    rows = docs["file_id"].eq(fid) & docs["received_at"].map(clean.date).ne("")
                    docs.loc[rows, "received_at"] = [f"{pd.Timestamp(clean.date(d)) + shift[fid]:%Y-%m-%d}" for d in docs.loc[rows, "received_at"]]
        elif scenario == "invented_ids":
            gov, serial = str(rng.choice(list(GOVERNORATES))), int(rng.integers(100, 900))
            for i, fid in enumerate(ids):
                birth = pd.Timestamp("1965-01-01") + pd.Timedelta(days=int(rng.integers(0, 14_000)))
                sex = int(rng.integers(0, 10))
                century = "2" if birth.year < 2000 else "3"
                files.loc[fid, ["national_id", "birth_date", "gender"]] = [
                    f"{century}{birth:%y%m%d}{gov}{serial + i:03d}{sex}{rng.integers(0, 10)}", f"{birth:%Y-%m-%d}", "M" if sex % 2 else "F"]
        elif scenario == "impossible_governorate":
            for fid in ids:
                nid = files.loc[fid, "national_id"]
                files.loc[fid, "national_id"] = nid[:7] + str(rng.choice(NO_SUCH_GOVERNORATE)) + nid[9:]
        elif scenario == "verified_later":
            for fid in ids:
                ver.loc[fid, "verified_at"] = stamp(pd.Timestamp(files.loc[fid, "submitted_at"]) + pd.Timedelta(hours=int(rng.integers(30, 200))))
        else:
            for fid in ids[:COMPLAINTS_EACH]:
                got = min(pd.Timestamp(files.loc[fid, "submitted_at"]) + pd.Timedelta(days=int(rng.integers(10, 60))), pd.Timestamp("2027-06-30"))
                complaints.append({"outlet_id": files.loc[fid, "outlet_id"], "file_id": fid, "received_at": f"{got:%Y-%m-%d}",
                                   "category": "account_not_requested"})
        truth.loc[ids, ["scenario", "is_problem", "kind", "all_labels"]] = [scenario, "true", "planted_problem", scenario]

    n = len(t["complaints"])
    extra = pd.DataFrame(complaints)
    extra.insert(0, "complaint_id", [f"CMP-{n + i:04d}" for i in range(1, len(extra) + 1)])
    t["complaints"] = pd.concat([t["complaints"], extra], ignore_index=True)
    t["files"], t["verifications"], t["truth"] = (df.reset_index(drop=True) for df in (files, ver, truth))
    return t


def measure(tables: dict[str, pd.DataFrame], seed: int = SEED) -> tuple[pd.DataFrame, pd.DataFrame]:
    """For each unseen problem: files flagged, files reviewed by the plan and through which slots, the number random
    review of the same size finds on average, and the agents marked for review. Then the plan's reviews."""
    truth = tables["truth"]
    unseen = truth[truth["scenario"].isin(SCENARIOS)]
    found = alerts(tables)
    plan, _ = audit.simulate(tables, seed=seed)
    agents = agent_scores(tables, found).set_index("agent_id")
    share = len(plan) / len(truth)
    rows = []
    for name in SCENARIOS:
        ids = unseen.loc[unseen["scenario"] == name, "file_id"]
        seen = plan[plan["file_id"].isin(ids)]["route"].value_counts()
        mine = agents.loc[unseen.loc[unseen["scenario"] == name, "agent_id"].unique()]
        rows.append({"problem": name, "files": len(ids), "flagged": int(ids.isin(found["file_id"]).sum()),
                     "plan reviewed": int(seen.sum()), "ranked": int(seen.get("ranked", 0)), "coverage": int(seen.get("coverage", 0)),
                     "random": int(seen.get("random", 0) + seen.get("spare", 0)), "random review, expected": round(len(ids) * share, 1),
                     "agents": len(mine), "agents marked": int(mine["needs_review"].sum())})
    return pd.DataFrame(rows).set_index("problem"), plan


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--data", type=Path, default=MESSY_DIR)
    parser.add_argument("--out", type=Path, default=UNSEEN_DIR)
    parser.add_argument("--report", type=Path, default=REPORTS_DIR / "tables" / "unseen")
    parser.add_argument("--repeat", type=int, default=0)
    args = parser.parse_args()
    if args.out.resolve() == args.data.resolve():
        parser.error("--out must not be the folder the data is read from")
    messy = read_raw(args.data)
    raw = plant(messy, args.seed)
    (args.out / "truth").mkdir(parents=True, exist_ok=True)
    for name, df in raw.items():
        path = args.out / "truth" / "files.csv" if name == "truth" else args.out / f"{name}.csv"
        df.to_csv(path, index=False, encoding="utf-8", lineterminator="\n")
    (args.out / "README.txt").write_text("SYNTHETIC DEMONSTRATION DATA for Agent Watch, with everyday mess and with problems no check was "
                                         "designed for (src/agentwatch/unseen.py).\nNo real person, agent or bank is in it.\n", encoding="utf-8")
    table, plan = measure(load(args.out), args.seed)
    args.report.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.report / "05_unseen.csv", lineterminator="\n")
    print(table.to_string())
    print(f"\nall problems the plan found: {int(plan['is_problem'].sum())} of {int((raw['truth']['is_problem'] == 'true').sum())}")
    if args.repeat:
        runs = [measure({name: clean.clean(df) for name, df in plant(messy, s).items()}, s)[0] for s in range(1, args.repeat + 1)]
        average = (sum(runs) / len(runs)).round(2)
        average.to_csv(args.report / "05_unseen_average.csv", lineterminator="\n")
        print(f"\naverage of seeds 1 to {args.repeat}:\n{average.to_string()}")


if __name__ == "__main__":
    main()
