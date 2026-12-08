"""Make four sample batches for the website's upload screen. Synthetic data only.

  01_clean.csv       every file sound: no violation, no fraud
  02_mixed.csv       mostly sound, with some violations and fraud
  03_combined.csv    sound files, harmless look-alikes, violations and fraud together
  04_fraud_only.csv  every file has a problem

Each is also written as Excel (.xlsx). answer_key.csv says what was planted in every file; the platform never
reads it. Uses the bank's real (synthetic) agents, outlets and confirmed-fraud list, so the checks fire for the
right reasons. Usage: python -m src.app.samples   (writes data/samples/ and src/app/web/data/samples/)
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src.agentwatch.data import load
from src.agentwatch.egypt import GOVERNORATES
from src.agentwatch.schema import REQUIRED_DOCS
from src.app.analyze import BATCH_COLUMNS
from src.config import DATA_DIR, SEED, SYNTHETIC_DIR

OUT = DATA_DIR / "samples"
WEB = Path(__file__).resolve().parent / "web" / "data" / "samples"
TEMPLATE = Path(__file__).resolve().parents[2] / "docs" / "data-template" / "upload_batch.csv"
WEEK = pd.to_datetime(["2027-06-20", "2027-06-21", "2027-06-22", "2027-06-23", "2027-06-24", "2027-06-27", "2027-06-28", "2027-06-29"])
NAMES = {"B1": "01_clean", "B2": "02_mixed", "B3": "03_combined", "B4": "04_fraud_only"}


class Maker:
    def __init__(self, seed: int = SEED):
        self.rng = np.random.default_rng(seed)
        self.t = load(SYNTHETIC_DIR)
        o = self.t["outlets"].merge(self.t["agents"][["agent_id", "allowed_products"]], on="agent_id")
        self.outlets = o[(o["open_days"].str.startswith("Sun;Mon;Tue;Wed;Thu"))].reset_index(drop=True)
        self.used_ids = set(self.t["files"]["national_id"])
        self.n = 0
        self.key: list[dict] = []
        fraud = self.t["fraud_confirmed"].merge(self.t["files"][["file_id", "birth_date", "gender"]], left_on="account_ref",
                                                right_on="file_id")
        self.fraud = fraud.sort_values("confirmed_at")

    def national_id(self, birth: str, gender: str, gov: str) -> str:
        while True:
            y, m, d = birth.split("-")
            serial = int(self.rng.integers(100, 999))
            digit = int(self.rng.choice([1, 3, 5, 7, 9] if gender == "M" else [2, 4, 6, 8]))
            nid = ("2" if y < "2000" else "3") + y[2:] + m + d + gov + f"{serial:03d}" + str(digit) + str(int(self.rng.integers(1, 9)))
            if nid not in self.used_ids:
                self.used_ids.add(nid)
                return nid

    def clean(self, batch: str, outlet: pd.Series | None = None, product: str | None = None, day=None, time: str | None = None) -> dict:
        self.n += 1
        o = outlet if outlet is not None else self.outlets.iloc[int(self.rng.integers(len(self.outlets)))]
        allowed = o["allowed_products"].split(";")
        product = product or str(self.rng.choice([p for p in ("inclusion_account", "wallet", "standard_account", "card_delivery") if p in allowed]))
        day = day if day is not None else WEEK[int(self.rng.integers(len(WEEK)))]
        if time is None:
            lo, hi = int(o["open_time"][:2]) + 1, int(o["close_time"][:2]) - 1
            time = f"{int(self.rng.integers(lo, hi)):02d}:{int(self.rng.integers(0, 60)):02d}"
        gender = str(self.rng.choice(["M", "F"]))
        birth = f"{int(self.rng.integers(1960, 2005))}-{int(self.rng.integers(1, 13)):02d}-{int(self.rng.integers(1, 29)):02d}"
        gov = o["governorate"] if o["governorate"] in GOVERNORATES else "01"
        when = pd.Timestamp(f"{day.date()} {time}")
        row = {"file_id": f"{batch}-{self.n:04d}", "agent_id": o["agent_id"], "outlet_id": o["outlet_id"],
               "submitted_at": when.strftime("%Y-%m-%d %H:%M"), "product": product, "customer_id": f"BC-{self.n:05d}",
               "customer_name": f"DEMO-BATCH-{self.n:05d}", "family_name": f"BF-{self.n:05d}",
               "national_id": self.national_id(birth, gender, gov), "birth_date": birth, "gender": gender,
               "phone": f"PH-8{self.n:06d}", "address_id": f"ADDR-B{self.n:05d}", "presented_by": "account_holder",
               "verification_route": str(self.rng.choice(["haweya_at_agent", "agent_in_person"])), "verification_result": "verified",
               "national_id_copy_received": "", "address_proof_received": "", "income_proof_received": ""}
        for i, doc in enumerate(REQUIRED_DOCS[product]):
            row[f"{doc}_received"] = (when + pd.Timedelta(days=i * 2)).strftime("%Y-%m-%d")
        return row

    def note(self, row: dict, kind: str, scenario: str) -> dict:
        self.key.append({"file_id": row["file_id"], "kind": kind, "scenario": scenario})
        return row

    # Problems ---------------------------------------------------------------------------------------------------
    def proxy(self, b):
        r = self.clean(b); r["presented_by"] = "proxy"
        return self.note(r, "problem", "proxy")

    def outside_hours(self, b):
        o = self.outlets[self.outlets["close_time"] <= "22:00"].iloc[int(self.rng.integers(10))]
        r = self.clean(b, outlet=o, time="23:40")
        return self.note(r, "problem", "outside_hours")

    def product_not_allowed(self, b):
        o = self.outlets[~self.outlets["allowed_products"].str.contains("loan_application")].iloc[int(self.rng.integers(4))]
        r = self.clean(b, outlet=o)
        r["product"] = "loan_application"; r["income_proof_received"] = r["national_id_copy_received"]
        return self.note(r, "problem", "product_not_allowed")

    def id_mismatch(self, b):
        r = self.clean(b); r["gender"] = "F" if r["gender"] == "M" else "M"
        return self.note(r, "problem", "id_mismatch")

    def ring(self, b, size: int, agents: int):
        phone = f"PH-7{self.n:06d}"
        pool = self.outlets.sample(agents, random_state=int(self.rng.integers(1_000_000)))
        rows = []
        for i in range(size):
            r = self.clean(b, outlet=pool.iloc[i % agents]); r["phone"] = phone
            rows.append(self.note(r, "problem", "shared_phone_ring" if agents == 1 else "cross_agent_ring"))
        return rows

    def fraud_phone(self, b):
        f = self.fraud[self.fraud["confirmed_at"] >= "2027-06-01"].iloc[-1]
        r = self.clean(b, day=WEEK[-1]); r["phone"] = f["phone"]
        return self.note(r, "problem", "fraud_linked_phone")

    def fraud_id(self, b):
        f = self.fraud[self.fraud["confirmed_at"] >= "2027-05-01"].iloc[int(self.rng.integers(3))]
        r = self.clean(b, day=WEEK[-1])
        r.update(national_id=f["national_id"], birth_date=f["birth_date"], gender=f["gender"])
        return self.note(r, "problem", "fraud_linked_id")

    def duplicate_id(self, b):
        other = self.t["files"].iloc[int(self.rng.integers(len(self.t["files"])))]
        r = self.clean(b)
        r.update(national_id=other["national_id"], birth_date=other["birth_date"], gender=other["gender"])
        return self.note(r, "problem", "duplicate_id")

    def document_late(self, b):
        r = self.clean(b, product="inclusion_account", day=pd.Timestamp("2027-05-04"))
        r["national_id_copy_received"] = "2027-06-20"
        return self.note(r, "problem", "document_late")

    def document_overdue(self, b):
        r = self.clean(b, product="inclusion_account", day=pd.Timestamp("2027-05-05"))
        r["national_id_copy_received"] = ""
        return self.note(r, "problem", "document_overdue")

    # Harmless look-alikes ---------------------------------------------------------------------------------------
    def family_phone(self, b):
        a = self.clean(b); c = self.clean(b, outlet=self.outlets[self.outlets["outlet_id"] == a["outlet_id"]].iloc[0])
        c.update(phone=a["phone"], family_name=a["family_name"], address_id=a["address_id"])
        return [self.note(a, "look_alike", "family_shared_phone"), self.note(c, "look_alike", "family_shared_phone")]

    def evening_ok(self, b):
        o = self.outlets[self.outlets["close_time"] == "22:00"].iloc[int(self.rng.integers(10))]
        return self.note(self.clean(b, outlet=o, time="21:15"), "look_alike", "evening_within_contract")

    def batch(self, b: str) -> pd.DataFrame:
        sound = lambda k: [self.note(self.clean(b), "clean", "normal") for _ in range(k)]
        if b == "B1":
            rows = sound(40)
        elif b == "B2":
            rows = (sound(30) + [self.proxy(b), self.proxy(b), self.outside_hours(b), self.outside_hours(b), self.product_not_allowed(b),
                                 self.id_mismatch(b), self.fraud_phone(b)] + self.ring(b, 3, 1))
        elif b == "B3":
            rows = (sound(32) + self.family_phone(b) + self.family_phone(b) + [self.evening_ok(b), self.evening_ok(b)]
                    + self.ring(b, 4, 2) + [self.proxy(b), self.proxy(b), self.outside_hours(b), self.outside_hours(b), self.outside_hours(b),
                                            self.product_not_allowed(b), self.product_not_allowed(b), self.id_mismatch(b), self.id_mismatch(b),
                                            self.fraud_phone(b), self.fraud_phone(b), self.fraud_id(b), self.duplicate_id(b), self.duplicate_id(b),
                                            self.document_late(b), self.document_late(b), self.document_overdue(b), self.document_overdue(b)])
        else:
            rows = (self.ring(b, 5, 2) + [self.fraud_phone(b), self.fraud_phone(b), self.fraud_phone(b), self.fraud_id(b), self.fraud_id(b),
                                          self.duplicate_id(b), self.duplicate_id(b), self.duplicate_id(b), self.proxy(b), self.proxy(b),
                                          self.proxy(b), self.outside_hours(b), self.outside_hours(b), self.product_not_allowed(b),
                                          self.product_not_allowed(b)])
        df = pd.DataFrame(rows)[BATCH_COLUMNS]
        order = self.rng.permutation(len(df))  # shuffle, so problems are not grouped together
        return df.iloc[order].reset_index(drop=True)


def main() -> None:
    m = Maker()
    OUT.mkdir(parents=True, exist_ok=True)
    WEB.mkdir(parents=True, exist_ok=True)
    for b, name in NAMES.items():
        df = m.batch(b)
        for folder in (OUT, WEB):
            df.to_csv(folder / f"{name}.csv", index=False, encoding="utf-8-sig", lineterminator="\n")
        df.to_excel(OUT / f"{name}.xlsx", index=False)
        print(f"{name}: {len(df)} files")
    pd.DataFrame(m.key).to_csv(OUT / "answer_key.csv", index=False, lineterminator="\n")
    template = pd.DataFrame(columns=BATCH_COLUMNS)  # the empty batch template a bank fills
    template.to_csv(WEB / "upload_template.csv", index=False, encoding="utf-8-sig", lineterminator="\n")
    template.to_csv(TEMPLATE, index=False, encoding="utf-8-sig", lineterminator="\n")
    print(f"wrote {OUT} (and the CSV files to {WEB}); answer_key.csv lists what was planted")


if __name__ == "__main__":
    main()
