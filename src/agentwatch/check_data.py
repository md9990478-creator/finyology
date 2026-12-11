"""Check a dataset against the data template, and the synthetic data against its planted scenarios.

The template checks work on any dataset, including a bank's own. The scenario checks need truth/files.csv,
which only the synthetic data has. Data with added mess (mess.py) has gaps on purpose: they are noted, not
failed, and its scenarios are not checked again.

Usage: python -m src.agentwatch.check_data [--data data/synthetic]
"""

from __future__ import annotations

import argparse
import sys
from datetime import timedelta
from pathlib import Path

import pandas as pd

from src.agentwatch import schema
from src.agentwatch.checks import DETAILS
from src.agentwatch.data import load
from src.agentwatch.egypt import WORKING_DAYS
from src.config import SYNTHETIC_DIR


class Checks:
    def __init__(self):
        self.failed = 0

    def __call__(self, name: str, passed: bool, detail: object = "") -> None:
        self.failed += not passed
        print(("ok   " if passed else "FAIL ") + name + ("" if passed else f"  -> {detail}"))


def working_days_between(start: pd.Timestamp, end: pd.Timestamp) -> int:
    n, day = 0, start.normalize()
    while day < end.normalize():
        day += timedelta(days=1)
        n += day.weekday() in WORKING_DAYS
    return n


def check_template(t: dict[str, pd.DataFrame], check: Checks, gaps_expected: bool = False) -> None:
    may_be_empty = {("files", c) for c in DETAILS} | {("verifications", "result")} if gaps_expected else set()
    for table in schema.TABLES:
        df = t[table.name]
        check(f"{table.name}: columns match the template", list(df.columns) == table.names, list(df.columns))
        for col in table.columns:
            values = df[col.name]
            if (table.name, col.name) in may_be_empty:
                print(f"note {table.name}.{col.name}: {(values == '').sum()} empty values")
            elif not col.optional:
                check(f"{table.name}.{col.name}: no empty values", (values != "").all() or df.empty, int((values == "").sum()))
            if col.allowed and col.name not in ("allowed_products", "open_days"):
                bad = sorted(set(values[values != ""]) - set(col.allowed))
                check(f"{table.name}.{col.name}: allowed values only", not bad, bad[:5])
    files, outlets, agents = t["files"], t["outlets"], t["agents"]
    check("file IDs are unique", files["file_id"].is_unique)
    check("every file's outlet exists", files["outlet_id"].isin(outlets["outlet_id"]).all())
    check("every outlet's agent exists", outlets["agent_id"].isin(agents["agent_id"]).all())
    ids = files["national_id"][files["national_id"] != ""] if gaps_expected else files["national_id"]
    check("national IDs have 14 digits", ids.str.fullmatch(r"\d{14}").all())
    for name in ("verifications", "documents"):
        check(f"every {name} row points to a file", t[name]["file_id"].isin(files["file_id"]).all())


def check_scenarios(t: dict[str, pd.DataFrame], check: Checks) -> None:
    files = t["files"].merge(t["truth"][["file_id", "scenario", "is_problem", "all_labels"]], on="file_id")
    files = files.merge(t["outlets"], on=["outlet_id", "agent_id"]).merge(t["agents"][["agent_id", "allowed_products"]], on="agent_id")
    files["when"] = pd.to_datetime(files["submitted_at"])
    labels = files["all_labels"].str.split(";")
    has = lambda name: labels.map(lambda ls: name in ls)

    # ID digits against the birth date and gender written in the file
    nid = files["national_id"]
    century = nid.str[0].map({"2": "19", "3": "20"})
    id_birth = century + nid.str[1:3] + "-" + nid.str[3:5] + "-" + nid.str[5:7]
    id_gender = nid.str[12].astype(int).mod(2).map({1: "M", 0: "F"})
    matches = (id_birth == files["birth_date"]) & (id_gender == files["gender"])
    check("ID digits match the file, except planted mismatches", (matches != has("id_mismatch")).all(),
          int((matches == has("id_mismatch")).sum()))

    # contract hours (clause 10-16)
    minute = files["when"].dt.hour * 60 + files["when"].dt.minute
    open_m = files["open_time"].map(lambda s: int(s[:2]) * 60 + int(s[3:]))
    close_m = files["close_time"].map(lambda s: int(s[:2]) * 60 + int(s[3:]))
    day_ok = [schema.DAY_NAMES[d] in days.split(";") for d, days in zip(files["when"].dt.day_of_week, files["open_days"])]
    inside = (minute >= open_m) & (minute < close_m) & pd.Series(day_ok, index=files.index)
    check("only planted after-hours files fall outside contract hours", (~inside == has("after_hours_bulk")).all(),
          int((~inside != has("after_hours_bulk")).sum()))
    evening = files[has("evening_campaign")]
    check("evening campaign files are inside a mobile unit's hours", (evening["is_mobile_unit"] == "true").all()
          and inside[evening.index].all() and len(evening) > 0)

    # products the agent may handle (clause 7-4) and proxies (6-2-4, 10-20)
    allowed = [p in a.split(";") for p, a in zip(files["product"], files["allowed_products"])]
    check("only planted files use a product the agent may not handle",
          (~pd.Series(allowed, index=files.index) == has("service_not_allowed")).all())
    check("only planted files were presented by a proxy", ((files["presented_by"] == "proxy") == has("proxy_used")).all())

    result = files["file_id"].map(t["verifications"].set_index("file_id")["result"])
    check("failed identity checks are labelled as problems", ((result == "failed") == has("background_identity_failed")).all())

    # shared phones: rings join unrelated people; households share only within a family and address
    by_phone = files.groupby("phone").agg(families=("family_name", "nunique"), addresses=("address_id", "nunique"))
    ring = files[has("shared_phone_ring")]["phone"].unique()
    check("each ring phone joins at least four unrelated customers", (by_phone.loc[ring, "families"] >= 4).all())
    family = files[has("family_shared_phone")]["phone"].unique()
    check("family phones stay within one family and address", ((by_phone.loc[family, "families"] == 1)
                                                               & (by_phone.loc[family, "addresses"] == 1)).all())
    spread = files[has("cross_agent_spread")]
    check("the spread ring covers four agents in one governorate", spread["agent_id"].nunique() == 4 and spread["governorate"].nunique() == 1)

    # documents (clause 10-11) and referrals
    docs = t["documents"].merge(files[["file_id", "when", "product", "all_labels"]], on="file_id")
    as_of = files["when"].max().normalize()
    missing = docs.groupby("file_id")["received_at"].apply(lambda s: (s == "").any())
    days_late = docs.apply(lambda r: working_days_between(r["when"], pd.Timestamp(r["received_at"]) if r["received_at"] else as_of), axis=1)
    late = (days_late > 30).groupby(docs["file_id"]).any()
    needed = files.set_index("file_id")["product"].map(lambda p: len(schema.REQUIRED_DOCS[p]))
    check("every file has a row for each required document", (docs.groupby("file_id").size().reindex(needed.index) == needed).all())
    referral = files.set_index("file_id")
    planted_missing = referral.index[has("missing_after_referral").values]
    check("missing-after-referral files were referred and lack a document",
          (t["verifications"].set_index("file_id").loc[planted_missing, "route"] == "referred_from_haweya").all()
          and missing.reindex(planted_missing).all())
    planted_late = referral.index[has("late_documents").values]
    check("late-document files are over 30 working days late", (late.reindex(planted_late) | missing.reindex(planted_late)).all())

    # the confirmed-fraud list
    fraud = t["fraud_confirmed"].assign(confirmed=lambda d: pd.to_datetime(d["confirmed_at"]))
    linked = files[has("fraud_linked")]
    first_conf = fraud.groupby("phone")["confirmed"].min()
    check("fraud-linked files reuse a phone confirmed as fraud before them",
          (linked["phone"].map(first_conf) < linked["when"]).all() and len(linked) > 0)
    recycled = files[has("recycled_number")]
    check("recycled numbers were confirmed as fraud at least six months earlier",
          ((recycled["when"] - recycled["phone"].map(first_conf)).dt.days >= 180).all() and len(recycled) > 0)
    later = files[has("later_mule_clean_onboarding")]
    check("later mules are on the fraud list, after their file was opened",
          later["file_id"].isin(fraud["account_ref"]).all() and len(later) > 0)
    check("is_problem is set only for problems", (files["is_problem"] == "true").equals(
          files["scenario"].isin(["after_hours_bulk", "shared_phone_ring", "cross_agent_spread", "fraud_linked", "id_mismatch",
                                  "service_not_allowed", "proxy_used", "missing_after_referral", "late_documents",
                                  "background_identity_failed", "background_missing_doc", "background_late_doc"])))
    check("all files fall in the simulated period", files["when"].min() >= pd.Timestamp("2027-01-03")
          and files["when"].max() < pd.Timestamp("2027-07-01"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data", type=Path, default=SYNTHETIC_DIR)
    args = parser.parse_args()
    tables, check = load(args.data), Checks()
    messy = "truth" in tables and "mess" in tables["truth"]
    check_template(tables, check, gaps_expected=messy)
    if "truth" in tables and not messy:
        check_scenarios(tables, check)
    print("ALL CHECKS PASSED" if not check.failed else f"{check.failed} CHECK(S) FAILED")
    sys.exit(1 if check.failed else 0)


if __name__ == "__main__":
    main()
