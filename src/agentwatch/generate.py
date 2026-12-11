"""Generate the synthetic Agent Watch data.

Everything here is made up and labelled as synthetic. It simulates the first six months of a bank's agent
channel under the CBE circular of 3 November 2026 (January to June 2027). The tables follow
src/agentwatch/schema.py, so the same platform code can later run on a bank's own data.

Problems are planted on purpose, and so are harmless cases that look like problems. Both are recorded in
truth/files.csv, which a bank would never have: it is only used to test whether the platform finds the
problems without flagging the harmless cases.

Usage: python -m src.agentwatch.generate [--seed 42] [--out data/synthetic]
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from src.agentwatch import schema
from src.agentwatch.egypt import BORN_ABROAD, GOVERNORATES, OPENING_HOURS, WORKING_DAYS
from src.config import SEED, SYNTHETIC_DIR

START, END = date(2027, 1, 3), date(2027, 6, 30)
AS_OF = END
N_AGENTS = {"post_office": 30, "payment_outlet": 24, "mobile_shop": 18}
N_MOBILE_UNITS = 4  # post offices that also run a mobile unit
DAILY_FILES = {"post_office": 1.0, "payment_outlet": 1.3, "mobile_shop": 1.0, "mobile_unit": 0.8}
ALLOWED = {
    "post_office": schema.PRODUCTS,
    "payment_outlet": ("inclusion_account", "wallet", "card_delivery"),
    "mobile_shop": ("inclusion_account", "wallet"),
}
PRODUCT_WEIGHTS = {"inclusion_account": 35, "wallet": 25, "standard_account": 20, "card_delivery": 10, "loan_application": 10}
ROUTE_WEIGHTS = (0.6, 0.3, 0.1)  # agent_in_person, haweya_at_agent, referred_from_haweya
DOC_DEADLINE = 30  # working days (clause 10-11)

# Truth labels. Planted problems are real defects; look-alikes are harmless cases that a careless rule
# would flag. When a file has several labels, the first in this order wins.
PROBLEMS = ("after_hours_bulk", "shared_phone_ring", "cross_agent_spread", "fraud_linked", "id_mismatch",
            "service_not_allowed", "proxy_used", "missing_after_referral", "late_documents",
            "background_identity_failed", "background_missing_doc", "background_late_doc")
N_BACKGROUND = 3  # the last three: ordinary defects that happen at any agent
LOOK_ALIKES = ("later_mule_clean_onboarding", "recycled_number", "family_shared_phone", "evening_campaign",
               "market_day_peak", "inclusion_fewer_docs")
PRIORITY = {name: i for i, name in enumerate(PROBLEMS + LOOK_ALIKES + ("normal",))}


def minutes(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def add_working_days(day: date, n: int) -> date:
    while n > 0:
        day += timedelta(days=1)
        if day.weekday() in WORKING_DAYS:
            n -= 1
    return day


class World:
    def __init__(self, seed: int):
        self.rng = np.random.default_rng(seed)
        self.files: list[dict] = []
        self.fraud: list[dict] = []
        self.complaints: list[dict] = []
        self.counts = Counter()
        self.used: set[str] = set()
        self.codes = list(GOVERNORATES)
        self._make_agents()

    # ---------- small helpers ----------
    def token(self, prefix: str, width: int) -> str:
        self.counts[prefix] += 1
        return f"{prefix}-{self.counts[prefix]:0{width}d}"

    def pick(self, seq, k=None):
        idx = self.rng.choice(len(seq), size=k, replace=False) if k else self.rng.integers(len(seq))
        return [seq[i] for i in idx] if k else seq[idx]

    def random_day(self, outlet: dict, start: date = START, end: date = END) -> date:
        while True:
            day = start + timedelta(days=int(self.rng.integers(0, (end - start).days + 1)))
            if day.weekday() in outlet["_days"]:
                return day

    def time_in_hours(self, outlet: dict, day: date) -> datetime:
        start, end = outlet["_open"], outlet["_close"]
        return datetime.combine(day, datetime.min.time()) + timedelta(minutes=int(self.rng.integers(start, end)))

    # ---------- agents and outlets ----------
    def _make_agents(self) -> None:
        weights = np.array([GOVERNORATES[c][1] for c in self.codes], float)
        self.agents, self.outlets = [], []
        n = 0
        for kind, count in N_AGENTS.items():
            for _ in range(count):
                n += 1
                gov = self.codes[self.rng.choice(len(self.codes), p=weights / weights.sum())]
                approval = date(2026, 12, 1) + timedelta(days=int(self.rng.integers(0, 30)))
                agent = {"agent_id": f"AG-{n:03d}", "agent_name": f"DEMO {kind.replace('_', ' ').title()} {n:03d}",
                         "agent_type": kind, "approval_date": approval,
                         "contract_end": approval.replace(year=approval.year + 3) - timedelta(days=1),
                         "allowed_products": ";".join(ALLOWED[kind]), "_gov": gov}
                self.agents.append(agent)
                for j in range(int(self.rng.integers(1, 3)) if kind != "mobile_shop" else 1):
                    rural = self.rng.random() < GOVERNORATES[gov][2]
                    self.outlets.append(self._outlet(agent, j + 1, kind, "rural" if rural else "urban"))
        post = [a for a in self.agents if a["agent_type"] == "post_office"]
        for agent in self.pick(post, N_MOBILE_UNITS):
            self.outlets.append(self._outlet(agent, 9, "mobile_unit", "rural"))
        rural_post = [o for o in self.outlets if o["_kind"] == "post_office" and o["area_type"] == "rural"]
        for outlet in self.pick(rural_post, 3):  # weekly market day: three times the usual visitors
            outlet["_market_day"] = int(self.pick(sorted(outlet["_days"])))
        self.agent_by_id = {a["agent_id"]: a for a in self.agents}
        self.outlets_of = {a["agent_id"]: [o for o in self.outlets if o["agent_id"] == a["agent_id"]] for a in self.agents}

    def _outlet(self, agent: dict, j: int, kind: str, area: str) -> dict:
        days, open_time, close_time = OPENING_HOURS[kind]
        return {"outlet_id": f"OUT-{agent['agent_id'][3:]}-{j}", "agent_id": agent["agent_id"], "governorate": agent["_gov"],
                "area_type": area, "is_mobile_unit": kind == "mobile_unit",
                "open_days": ";".join(schema.DAY_NAMES[d] for d in sorted(days, key=lambda d: (d + 1) % 7)),
                "open_time": open_time, "close_time": close_time,
                "_kind": kind, "_days": days, "_open": minutes(open_time), "_close": minutes(close_time), "_market_day": None,
                "_households": []}

    # ---------- people and files ----------
    def person(self, gov: str) -> dict:
        age = int(min(80, 18 + self.rng.gamma(2.2, 9.0)))
        birth = START - timedelta(days=age * 365 + int(self.rng.integers(0, 365)))
        gender = "F" if self.rng.random() < 0.5 else "M"
        r = self.rng.random()
        birth_gov = gov if r < 0.85 else (BORN_ABROAD if r > 0.98 else self.pick(self.codes))
        return {"customer_name": None, "family_name": self.token("FAM", 5), "national_id": self.national_id(birth, birth_gov, gender),
                "birth_date": birth, "gender": gender, "phone": self.token("PH", 7), "address_id": self.token("ADDR", 6)}

    def national_id(self, birth: date, gov: str, gender: str) -> str:
        """14 digits: century, YYMMDD, birth governorate, three-digit sequence, gender digit (odd = male), check digit.
        The real check-digit formula is not published, so the last digit is random."""
        century = "2" if birth.year < 2000 else "3"
        sex_digit = int(self.rng.choice([1, 3, 5, 7, 9] if gender == "M" else [0, 2, 4, 6, 8]))
        return f"{century}{birth:%y%m%d}{gov}{int(self.rng.integers(0, 1000)):03d}{sex_digit}{int(self.rng.integers(0, 10))}"

    def new_file(self, outlet: dict, when: datetime, scenario: str = "normal", product: str | None = None,
                 person: dict | None = None) -> dict:
        agent = self.agent_by_id[outlet["agent_id"]]
        if product is None:
            allowed = ALLOWED[agent["agent_type"]]
            p = np.array([PRODUCT_WEIGHTS[x] for x in allowed], float)
            product = allowed[self.rng.choice(len(allowed), p=p / p.sum())]
        person = person or self.person(outlet["governorate"])
        route = schema.ROUTES[self.rng.choice(3, p=ROUTE_WEIGHTS)]
        f = {"agent_id": agent["agent_id"], "outlet_id": outlet["outlet_id"], "submitted_at": when, "product": product,
             **person, "presented_by": "account_holder", "_route": route, "_doc_mode": "normal", "_labels": {scenario}}
        if product in ("inclusion_account", "wallet"):
            f["_labels"].add("inclusion_fewer_docs")
        self.files.append(f)
        return f

    def normal_traffic(self) -> None:
        day = START
        while day <= END:
            for outlet in self.outlets:
                if day.weekday() not in outlet["_days"]:
                    continue
                market = outlet["_market_day"] == day.weekday()
                for _ in range(self.rng.poisson(DAILY_FILES[outlet["_kind"]] * (3 if market else 1))):
                    f = self.new_file(outlet, self.time_in_hours(outlet, day), "market_day_peak" if market else "normal",
                                      person=self.maybe_household(outlet))
                    if outlet["_kind"] == "mobile_unit" and f["submitted_at"].hour >= 17:
                        f["_labels"].add("evening_campaign")
            day += timedelta(days=1)

    def maybe_household(self, outlet: dict) -> dict | None:
        """15% of customers join a household already seen at the outlet: same family name and address.
        Six in ten of them share the household's phone, which is harmless."""
        homes = outlet["_households"]
        if homes and self.rng.random() < 0.15:
            home = self.pick(homes)
            p = self.person(outlet["governorate"])
            p.update(family_name=home["family_name"], address_id=home["address_id"])
            if self.rng.random() < 0.6:
                p["phone"] = home["phone"]
                p["_shared_phone"] = True
            return p
        p = self.person(outlet["governorate"])
        if self.rng.random() < 0.25:
            homes.append({k: p[k] for k in ("family_name", "address_id", "phone")})
            del homes[:-50]
        return p

    # ---------- planted problems ----------
    def take_agents(self, k: int, types=schema.AGENT_TYPES, gov: str | None = None) -> list[dict]:
        pool = [a for a in self.agents if a["agent_type"] in types and a["agent_id"] not in self.used
                and (gov is None or a["_gov"] == gov)]
        chosen = self.pick(pool, k)
        self.used.update(a["agent_id"] for a in chosen)
        return chosen

    def files_of(self, agent: dict) -> list[dict]:
        return [f for f in self.files if f["agent_id"] == agent["agent_id"] and f["_labels"] <= {"normal", "inclusion_fewer_docs"}]

    def plant_problems(self) -> None:
        rng = self.rng
        # 1. Bulk openings late at night, outside the contract's hours (clause 10-16).
        for agent in self.take_agents(2, ("payment_outlet", "mobile_shop")):
            outlet = self.outlets_of[agent["agent_id"]][0]
            for _ in range(6):
                night = datetime.combine(self.random_day(outlet, end=END - timedelta(days=1)), datetime.min.time())
                for _ in range(int(rng.integers(4, 9))):
                    when = night + timedelta(minutes=outlet["_close"] + 15 + int(rng.integers(0, 150)))
                    self.new_file(outlet, when, "after_hours_bulk")
            self.add_complaints(outlet, 3, "account_not_requested")
        # 2. Rings: one phone shared by unrelated customers at one agent; some accounts later confirmed as fraud.
        ring_files = []
        for agent in self.take_agents(2):
            outlet = self.outlets_of[agent["agent_id"]][0]
            for _ in range(3):
                phone, start = self.token("PH", 7), self.random_day(outlet, end=END - timedelta(days=60))
                for _ in range(int(rng.integers(4, 7))):
                    day = self.random_day(outlet, start, start + timedelta(days=21))
                    p = self.person(outlet["governorate"]) | {"phone": phone}
                    ring_files.append(self.new_file(outlet, self.time_in_hours(outlet, day), "shared_phone_ring", person=p))
            self.add_complaints(outlet, 2, "data_misuse")
        # 3. The same idea spread thinly across four agents in one governorate.
        govs = Counter(a["_gov"] for a in self.agents if a["agent_id"] not in self.used)
        gov = self.pick(sorted(g for g, n in govs.items() if n >= 4))
        spread = self.take_agents(4, gov=gov)
        phones, day = [self.token("PH", 7), self.token("PH", 7)], START + timedelta(days=int(rng.integers(10, 40)))
        for i in range(12):
            outlet = self.outlets_of[spread[i % 4]["agent_id"]][0]
            day = self.random_day(outlet, day + timedelta(days=4), day + timedelta(days=10))
            p = self.person(gov) | {"phone": phones[i % 2]}
            ring_files.append(self.new_file(outlet, self.time_in_hours(outlet, day), "cross_agent_spread", person=p))
        # Some ring accounts are confirmed as fraud 20-60 days after opening.
        for f in ring_files:
            confirmed = f["submitted_at"].date() + timedelta(days=int(rng.integers(20, 61)))
            if rng.random() < 0.5 and confirmed <= AS_OF:
                self.add_fraud(f, confirmed, self.pick(("police_request", "customer_report")))
        # 4. New files whose phone belongs to an account already confirmed as fraud.
        recent = [x for x in self.fraud if x["_file"] is not None and x["confirmed_at"] <= AS_OF - timedelta(days=20)]
        for x in self.pick(recent, min(4, len(recent))):
            others = [a for a in self.agents if a["agent_id"] != x["_file"]["agent_id"]]
            for agent in self.pick(others, 2):
                outlet = self.outlets_of[agent["agent_id"]][0]
                day = self.random_day(outlet, x["confirmed_at"] + timedelta(days=5), min(AS_OF, x["confirmed_at"] + timedelta(days=40)))
                self.new_file(outlet, self.time_in_hours(outlet, day), "fraud_linked",
                              person=self.person(outlet["governorate"]) | {"phone": x["phone"]})
        # 5. Files whose national ID does not match the birth date or gender written in them.
        for agent in self.take_agents(1):
            for f in self.pick(self.files_of(agent), 25):
                if rng.random() < 0.6:
                    years = int(rng.choice([-1, 1]) * rng.integers(1, 16))
                    f["birth_date"] = f["birth_date"].replace(year=f["birth_date"].year + years, day=min(f["birth_date"].day, 28))
                else:
                    f["gender"] = "M" if f["gender"] == "F" else "F"
                f["_labels"].add("id_mismatch")
        # 6. A product the agent is not allowed to handle (clause 7-4).
        for agent in self.take_agents(1, ("payment_outlet",)):
            outlet = self.outlets_of[agent["agent_id"]][0]
            for _ in range(15):
                day = self.random_day(outlet)
                self.new_file(outlet, self.time_in_hours(outlet, day), "service_not_allowed", product="loan_application")
        # 7. Files presented by a proxy instead of the account holder (clauses 6-2-4, 10-20).
        for agent in self.take_agents(1):
            chosen = self.pick(self.files_of(agent), 10)
            for f in chosen:
                f["presented_by"] = "proxy"
                f["_labels"].add("proxy_used")
            self.add_complaints(self.outlets_of[agent["agent_id"]][0], 4, "account_not_requested", chosen)
        # 8. After a referral from the electronic identity system, required documents stay missing.
        for agent in self.take_agents(1):
            for f in self.files_of(agent):
                if rng.random() < 0.4:
                    f["_route"] = "referred_from_haweya"
                    if rng.random() < 0.6:
                        f["_doc_mode"] = "missing_required"
                        f["_labels"].add("missing_after_referral")
        # 9. Documents reach the bank late: over 30 working days (clause 10-11).
        for agent in self.take_agents(2):
            for f in self.files_of(agent):
                if rng.random() < 0.4:
                    f["_doc_mode"] = "late"
                    f["_labels"].add("late_documents")

    # ---------- harmless look-alikes that need their own step ----------
    def plant_look_alikes(self) -> None:
        rng = self.rng
        # Phones of fraud accounts confirmed long before the agent channel, now reused by new, unrelated owners.
        for _ in range(6):
            confirmed = date(2026, 2, 1) + timedelta(days=int(rng.integers(0, 150)))
            phone = self.token("PH", 7)
            self.fraud.append({"account_ref": self.token("BR-2026", 4), "confirmed_at": confirmed, "source": "internal_investigation",
                               "phone": phone, "national_id": self.national_id(date(1990, 1, 1), "01", "M"),
                               "address_id": self.token("ADDR", 6), "_file": None})
            outlet = self.pick(self.outlets)
            day = self.random_day(outlet)
            self.new_file(outlet, self.time_in_hours(outlet, day), "recycled_number",
                          person=self.person(outlet["governorate"]) | {"phone": phone})
        # Customers onboarded correctly who later became mules: later harm does not prove bad onboarding.
        clean = [f for f in self.files if f["_labels"] <= {"normal", "inclusion_fewer_docs"}
                 and f["submitted_at"].date() <= AS_OF - timedelta(days=90)]
        for f in self.pick(clean, 10):
            f["_labels"].add("later_mule_clean_onboarding")
            self.add_fraud(f, f["submitted_at"].date() + timedelta(days=int(rng.integers(30, 90))), "internal_investigation")

    def add_fraud(self, f: dict, confirmed: date, source: str) -> None:
        self.fraud.append({"account_ref": None, "confirmed_at": confirmed, "source": source, "phone": f["phone"],
                           "national_id": f["national_id"], "address_id": f["address_id"], "_file": f})

    def add_complaints(self, outlet: dict, n: int, category: str, files: list[dict] | None = None) -> None:
        for i in range(n):
            self.complaints.append({"outlet_id": outlet["outlet_id"], "_file": files[i] if files and i < len(files) else None,
                                    "received_at": self.random_day({"_days": set(range(7))}), "category": category})

    # ---------- labels, documents, verifications ----------
    def finish(self) -> None:
        for f in self.files:  # background noise: a few ordinary defects anywhere
            if f.get("_shared_phone"):
                f["_labels"].add("family_shared_phone")
            if f["_doc_mode"] == "normal":
                r = self.rng.random()
                if r < 0.01:
                    f["_doc_mode"] = "missing_required"
                    f["_labels"].add("background_missing_doc")
                elif r < 0.022:
                    f["_doc_mode"] = "late"
                    f["_labels"].add("background_late_doc")
        self.files.sort(key=lambda f: f["submitted_at"])
        for i, f in enumerate(self.files, 1):
            f["file_id"], f["customer_id"], f["customer_name"] = f"F-{i:06d}", f"C-{i:06d}", f"DEMO-PERSON-{i:05d}"
        for f in self.files:  # background complaints about ordinary service
            if self.rng.random() < 0.004:
                outlet = next(o for o in self.outlets if o["outlet_id"] == f["outlet_id"])
                when = min(AS_OF, f["submitted_at"].date() + timedelta(days=int(self.rng.integers(1, 21))))
                self.complaints.append({"outlet_id": outlet["outlet_id"], "_file": f, "received_at": when,
                                        "category": self.pick(("wrong_fees", "poor_service"))})

    def documents(self) -> list[dict]:
        rows = []
        for f in self.files:
            needed = schema.REQUIRED_DOCS[f["product"]]
            drop = needed[-1] if f["_doc_mode"] == "missing_required" else None
            day = f["submitted_at"].date()
            for doc in needed:
                if doc == drop:
                    received = None
                elif f["_doc_mode"] == "late":
                    received = add_working_days(day, int(self.rng.integers(DOC_DEADLINE + 1, DOC_DEADLINE + 31)))
                else:
                    received = add_working_days(day, 1 + min(19, int(self.rng.poisson(4))))
                if received is not None and received > AS_OF:
                    received = None  # not received yet on the data date
                rows.append({"file_id": f["file_id"], "doc_type": doc, "received_at": received})
        return rows

    def verifications(self) -> list[dict]:
        rows = []
        for f in self.files:
            failed = self.rng.random() < 0.01
            if failed:  # the application was sent in although the customer's identity was not verified
                f["_labels"].add("background_identity_failed")
            rows.append({"file_id": f["file_id"], "route": f["_route"], "result": "failed" if failed else "verified",
                         "verified_at": f["submitted_at"] + timedelta(minutes=int(self.rng.integers(2, 15)))})
        return rows

    def truth(self) -> list[dict]:
        """One label per file (the most important), plus all its labels. "inclusion_fewer_docs" is a property of
        the product, not a scenario, so it only appears in all_labels."""
        rows = []
        for f in self.files:
            label = min((f["_labels"] - {"inclusion_fewer_docs"}) or {"normal"}, key=PRIORITY.__getitem__)
            kind = "planted_problem" if label in PROBLEMS[:-N_BACKGROUND] else "background_defect" if label in PROBLEMS else \
                "look_alike" if label in LOOK_ALIKES else "normal"
            rows.append({"file_id": f["file_id"], "agent_id": f["agent_id"], "scenario": label, "is_problem": label in PROBLEMS,
                         "kind": kind, "all_labels": ";".join(sorted(f["_labels"] - {"normal"}))})
        return rows


def build(seed: int = SEED) -> dict[str, pd.DataFrame]:
    w = World(seed)
    w.normal_traffic()
    w.plant_problems()
    w.plant_look_alikes()
    w.finish()
    fraud = [x | {"account_ref": x["_file"]["file_id"] if x["_file"] else x["account_ref"]} for x in w.fraud]
    for i, c in enumerate(sorted(w.complaints, key=lambda c: (c["received_at"], c["outlet_id"])), 1):
        c["complaint_id"] = f"CMP-{i:04d}"
        c["file_id"] = c["_file"]["file_id"] if c["_file"] else None
    tables = {
        "agents": pd.DataFrame(w.agents),
        "outlets": pd.DataFrame(w.outlets),
        "files": pd.DataFrame(w.files),
        "verifications": pd.DataFrame(w.verifications()),
        "documents": pd.DataFrame(w.documents()),
        "complaints": pd.DataFrame(sorted(w.complaints, key=lambda c: c["complaint_id"])),
        "fraud_confirmed": pd.DataFrame(sorted(fraud, key=lambda x: x["confirmed_at"])),
        "audit_decisions": pd.DataFrame(columns=schema.TABLE["audit_decisions"].names),
    }
    tables = {name: df.reindex(columns=schema.TABLE[name].names) for name, df in tables.items()}
    tables["truth"] = pd.DataFrame(w.truth())
    return tables


def to_text(df: pd.DataFrame) -> pd.DataFrame:
    """Write dates, times and true/false the way the data dictionary says."""
    out = df.copy()
    for col in out.columns:
        values = out[col]
        if values.map(lambda v: isinstance(v, datetime)).any():
            out[col] = values.map(lambda v: v.strftime("%Y-%m-%d %H:%M") if isinstance(v, datetime) else v)
        elif values.map(lambda v: isinstance(v, date)).any():
            out[col] = values.map(lambda v: v.isoformat() if isinstance(v, date) else v)
        elif values.map(lambda v: isinstance(v, (bool, np.bool_))).all() and len(values):
            out[col] = values.map(lambda v: "true" if v else "false")
    return out


def write(tables: dict[str, pd.DataFrame], out_dir: Path) -> None:
    (out_dir / "truth").mkdir(parents=True, exist_ok=True)
    for name, df in tables.items():
        path = out_dir / "truth" / "files.csv" if name == "truth" else out_dir / f"{name}.csv"
        to_text(df).to_csv(path, index=False, lineterminator="\n")
    (out_dir / "README.txt").write_text(
        "SYNTHETIC DEMONSTRATION DATA for Agent Watch (FinYology, problem statement 7).\n"
        "Made by src/agentwatch/generate.py. No real person, agent or bank is in it.\n"
        "truth/files.csv records the planted problems and harmless look-alikes; a bank would never have it.\n",
        encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--out", type=Path, default=SYNTHETIC_DIR)
    args = parser.parse_args()
    tables = build(args.seed)
    write(tables, args.out)
    for name, df in tables.items():
        print(f"{name:16s} {len(df):7,d} rows")
    print(tables["truth"]["scenario"].value_counts().to_string())


if __name__ == "__main__":
    main()
