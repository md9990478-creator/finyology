"""Add everyday mess to the synthetic data: the slips and gaps any bank's real files have.

Reads data/synthetic and writes data/synthetic_messy, so clean and messy results can be compared side by side.
The planted problems stay where they are. Every rate below is our assumption, not a published figure.

What counts as a problem in truth/files.csv:
- an empty customer detail or identity result, or a slip in the national ID, birth date or gender, is an ordinary
  defect (the file must be corrected), even when no check can see it;
- a slip in a phone, address or family name, a file sent twice, a returning customer with a new phone, and a
  document that arrived but was not logged are harmless. They are not counted as problems.
The column `mess` lists what was done to each file.

Usage: python -m src.agentwatch.mess [--seed 42] [--data data/synthetic] [--out data/synthetic_messy]
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

from src.agentwatch import schema
from src.config import DATA_DIR, SEED, SYNTHETIC_DIR

MESSY_DIR = DATA_DIR / "synthetic_messy"
# Share of files (assumptions)
EMPTY = {"phone": 0.004, "address_id": 0.003, "family_name": 0.002, "birth_date": 0.001, "gender": 0.001, "national_id": 0.001}
NO_RESULT = 0.002  # no identity result reached the bank
IDENTITY_SLIP = {"national_id": 0.004, "birth_date": 0.003, "gender": 0.001}
CONTACT_SLIP = {"phone": 0.005, "address_id": 0.003, "family_name": 0.003}
SENT_TWICE = 0.006
RETURNING = 0.006  # comes back later for another product, with a new phone number
NOT_LOGGED = 0.005  # share of documents that arrived but were not logged
# Share of outlets with a habit (assumptions)
HABITS = {"day_first_dates": 0.25, "arabic_digits": 0.10, "untidy_phones": 0.20, "arabic_gender": 0.15}

ARABIC = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
AS_OF = pd.Timestamp("2027-06-30")


class Mess:
    def __init__(self, tables: dict[str, pd.DataFrame], seed: int):
        self.rng = np.random.default_rng(seed)
        self.t = {name: df.copy() for name, df in tables.items()}
        self.tags: dict[str, list[str]] = defaultdict(list)

    def some(self, pool: pd.Index, share: float) -> np.ndarray:
        """A random share of all files, drawn from the pool."""
        n = min(len(pool), round(share * self.n_files))
        return self.rng.choice(pool.to_numpy(), size=n, replace=False)

    def digit(self, not_this: str = "") -> str:
        return str(self.rng.choice([d for d in "123456789" if d != not_this]))

    # ---------- harmless extra files ----------
    def extra_files(self) -> None:
        files = self.t["files"].merge(self.t["outlets"][["outlet_id", "close_time"]], on="outlet_id")
        files = files.merge(self.t["agents"][["agent_id", "allowed_products"]], on="agent_id").set_index("file_id", drop=False)
        sound = set(self.t["truth"].loc[self.t["truth"]["kind"] == "normal", "file_id"]) - set(self.t["fraud_confirmed"]["account_ref"])
        pool = files.index[files.index.isin(sound)]
        docs = self.t["documents"].groupby("file_id")
        ver = self.t["verifications"].set_index("file_id", drop=False)
        new_files, new_docs, new_ver, new_truth = [], [], [], []

        def add(old: pd.Series, when: pd.Timestamp, tag: str, **changes) -> str:
            fid = f"F-{self.n_files + len(new_files) + 1:06d}"
            new_files.append(old[schema.TABLE["files"].names].to_dict() | {"file_id": fid, "submitted_at": f"{when:%Y-%m-%d %H:%M}"} | changes)
            new_ver.append(ver.loc[old["file_id"]].to_dict() | {"file_id": fid, "verified_at": f"{when + pd.Timedelta(minutes=5):%Y-%m-%d %H:%M}"})
            new_truth.append({"file_id": fid, "agent_id": old["agent_id"], "scenario": tag, "is_problem": "false", "kind": "look_alike", "all_labels": tag})
            self.tags[fid].append(tag)
            return fid

        for old_id in self.some(pool, SENT_TWICE):  # the connection dropped, so the agent pressed send again
            old = files.loc[old_id]
            when = pd.Timestamp(old["submitted_at"]) + pd.Timedelta(minutes=int(self.rng.integers(2, 40)))
            if f"{when:%H:%M}" >= old["close_time"]:
                continue
            fid = add(old, when, "sent_twice")
            new_docs.append(docs.get_group(old_id).assign(file_id=fid))
        for old_id in self.some(pool, RETURNING):
            old = files.loc[old_id]
            when = pd.Timestamp(old["submitted_at"]) + pd.Timedelta(weeks=int(self.rng.integers(3, 15)))
            others = [p for p in old["allowed_products"].split(";") if p != old["product"]]
            if when > AS_OF or not others:
                continue
            product = str(self.rng.choice(others))
            fid = add(old, when, "returning_new_phone", product=product, phone=f"PH-5{len(new_files):06d}")
            for doc in schema.REQUIRED_DOCS[product]:
                got = when.normalize() + pd.Timedelta(days=int(self.rng.integers(2, 12)))
                new_docs.append(pd.DataFrame([{"file_id": fid, "doc_type": doc, "received_at": f"{got:%Y-%m-%d}" if got <= AS_OF else ""}]))
        for name, rows in (("files", pd.DataFrame(new_files)), ("verifications", pd.DataFrame(new_ver)),
                           ("documents", pd.concat(new_docs)), ("truth", pd.DataFrame(new_truth))):
            self.t[name] = pd.concat([self.t[name], rows], ignore_index=True)

    # ---------- gaps and slips ----------
    def slip(self, col: str, value: str) -> str:
        """One typing mistake. The synthetic phone, address and family tokens are numbered 1, 2, 3..., so one changed
        digit at the end would always hit another customer. Real numbers are far apart, so the slip goes in the
        leading zeros, where it hits nobody."""
        if col == "gender":
            return "M" if value == "F" else "F"
        if col == "national_id":
            i = int(self.rng.integers(1, 14))
            return value[:i] + self.digit(value[i]) + value[i + 1:]
        if col == "birth_date":
            y, m, d = value.split("-")
            if int(d) <= 12 and d != m and self.rng.random() < 0.4:
                return f"{y}-{d}-{m}"  # day and month swapped
            if self.rng.random() < 0.5:
                return f"{y}-{m}-{int(d) % 28 + 1:02d}"
            return f"{int(y) + int(self.rng.choice([-10, -1, 1]))}-{m}-{min(int(d), 28):02d}"
        head, number = value.split("-", 1)
        return f"{head}-{self.digit()}{number[1:]}" if number[0] == "0" else f"{head}-{number}{self.digit()}"

    def gaps_and_slips(self) -> None:
        files = self.t["files"].set_index("file_id", drop=False)
        ver = self.t["verifications"].set_index("file_id", drop=False)
        planted = set(self.t["truth"].loc[self.t["truth"]["scenario"] == "id_mismatch", "file_id"])
        free = files.index[~files.index.isin(planted)]
        for shares, tag in ((EMPTY, "empty"), (IDENTITY_SLIP, "identity_slip"), (CONTACT_SLIP, "contact_slip")):
            for col, share in shares.items():
                chosen = self.some(free, share)
                free = free[~free.isin(chosen)]  # one mistake per file, so each can be followed
                for fid in chosen:
                    files.loc[fid, col] = "" if tag == "empty" else self.slip(col, files.loc[fid, col])
                    self.tags[fid].append(f"{tag}:{col}")
        chosen = self.some(free, NO_RESULT)
        ver.loc[chosen, "result"] = ""
        for fid in chosen:
            self.tags[fid].append("empty:identity_result")
        docs = self.t["documents"]
        arrived = docs.index[docs["received_at"] != ""]
        lost = self.rng.choice(arrived.to_numpy(), size=round(NOT_LOGGED * len(arrived)), replace=False)
        docs.loc[lost, "received_at"] = ""
        for fid in docs.loc[lost, "file_id"].unique():
            self.tags[fid].append("arrival_not_logged")
        self.t["files"], self.t["verifications"] = files.reset_index(drop=True), ver.reset_index(drop=True)

    # ---------- the same facts, written differently ----------
    def habits(self) -> None:
        files, docs = self.t["files"], self.t["documents"]
        outlets = self.t["outlets"]["outlet_id"].to_numpy()
        has = {h: files["outlet_id"].isin(self.rng.choice(outlets, size=round(share * len(outlets)), replace=False))
               for h, share in HABITS.items()}
        day_first = lambda s: s.map(lambda v: "/".join(reversed(v.split("-"))) if v else "-")
        rows = has["day_first_dates"]
        files.loc[rows, "birth_date"] = day_first(files.loc[rows, "birth_date"])
        doc_rows = docs["file_id"].isin(files.loc[rows, "file_id"])
        docs.loc[doc_rows, "received_at"] = day_first(docs.loc[doc_rows, "received_at"])
        rows = has["arabic_digits"]
        for col in ("national_id", "birth_date"):
            files.loc[rows, col] = files.loc[rows, col].map(lambda v: v.translate(ARABIC))
        rows = has["untidy_phones"]
        files.loc[rows, "phone"] = files.loc[rows, "phone"].map(lambda v: v.replace("PH-", "ph ") + " " if v else "0000000000")
        rows = has["arabic_gender"]
        files.loc[rows, "gender"] = files.loc[rows, "gender"].map({"M": "ذكر", "F": "أنثى", "": "-"})

    def label(self) -> None:
        truth = self.t["truth"]
        truth["mess"] = truth["file_id"].map(lambda f: ";".join(self.tags.get(f, [])))
        sound = truth["is_problem"] != "true"
        for tag, scenario in (("empty:", "background_empty_detail"), ("identity_slip:", "background_typing_slip")):
            rows = sound & truth["mess"].str.contains(tag)
            truth.loc[rows, ["scenario", "is_problem", "kind"]] = [scenario, "true", "background_defect"]
        rows = (truth["is_problem"] != "true") & truth["mess"].str.contains("not_logged") & (truth["kind"] == "normal")
        truth.loc[rows, ["scenario", "kind"]] = ["arrival_not_logged", "look_alike"]

    def run(self) -> dict[str, pd.DataFrame]:
        self.n_files = len(self.t["files"])
        self.extra_files()
        self.gaps_and_slips()
        self.habits()
        self.label()
        return self.t


def read_raw(folder: Path) -> dict[str, pd.DataFrame]:
    names = {t.name: folder / f"{t.name}.csv" for t in schema.TABLES} | {"truth": folder / "truth" / "files.csv"}
    return {name: pd.read_csv(path, dtype=str, keep_default_na=False) for name, path in names.items()}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--data", type=Path, default=SYNTHETIC_DIR)
    parser.add_argument("--out", type=Path, default=MESSY_DIR)
    args = parser.parse_args()
    if args.out.resolve() == args.data.resolve():
        parser.error("--out must not be the clean data's folder")
    tables = Mess(read_raw(args.data), args.seed).run()
    (args.out / "truth").mkdir(parents=True, exist_ok=True)
    for name, df in tables.items():
        path = args.out / "truth" / "files.csv" if name == "truth" else args.out / f"{name}.csv"
        df.to_csv(path, index=False, encoding="utf-8", lineterminator="\n")
    (args.out / "README.txt").write_text(
        "SYNTHETIC DEMONSTRATION DATA for Agent Watch, with everyday mess added by src/agentwatch/mess.py.\n"
        "No real person, agent or bank is in it. The rates of mess are assumptions.\n", encoding="utf-8")
    mess = tables["truth"]["mess"]
    print(f"{len(tables['files']):,} files, {(mess != '').sum():,} of them with a gap, a slip or an extra copy")
    print(mess[mess != ""].str.split(";").explode().value_counts().to_string())


if __name__ == "__main__":
    main()
