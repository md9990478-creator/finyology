"""Uploads and tables written in messy but harmless ways must give the same flags as clean ones.

Needs the synthetic data and sample batches. Usage: python -m unittest discover tests
"""

import io
import unittest

import pandas as pd

from src.agentwatch import clean
from src.app.analyze import analyse
from src.config import DATA_DIR

ARABIC = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
DATE_COLUMNS = ["birth_date", "national_id_copy_received", "address_proof_received", "income_proof_received"]


def sample(name: str = "03_combined") -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "samples" / f"{name}.csv", dtype=str, keep_default_na=False, encoding="utf-8-sig")


def csv(df: pd.DataFrame, encoding: str = "utf-8-sig", sep: str = ",") -> bytes:
    return df.to_csv(index=False, sep=sep).encode(encoding)


def excel(df: pd.DataFrame) -> bytes:
    out = io.BytesIO()
    df.to_excel(out, index=False)
    return out.getvalue()


def flags(res: dict) -> dict:
    assert res["ok"], res.get("errors")
    return {r["id"]: sorted(a["check"] for a in r["alerts"]) for r in res["rows"]}


def day_first(iso: str) -> str:
    return "/".join(reversed(iso.split("-"))) if iso else ""


class Values(unittest.TestCase):
    def check(self, cleaner, cases):
        for raw, want in cases.items():
            with self.subTest(raw=raw):
                self.assertEqual(cleaner(raw), want)

    def test_dates(self):
        self.check(clean.date, {"1995-04-05": "1995-04-05", "05/04/1995": "1995-04-05", "5-4-1995": "1995-04-05", "1995/4/5": "1995-04-05",
                                "٠٥/٠٤/١٩٩٥": "1995-04-05", "1995-04-05 00:00:00": "1995-04-05", "34794": "1995-04-05",
                                "31/02/1995": "", "04/25/1995": "", "05/04/95": "", "-": "", "abc": "", "": ""})
        self.assertEqual(clean.date("21/6/2027 9:05", with_time=True), "2027-06-21 09:05")

    def test_phones(self):
        self.check(clean.phone, {"01012345678": "01012345678", "+20 101 234 5678": "01012345678", "0020-1012345678": "01012345678",
                                 "1012345678": "01012345678", "1012345678.0": "01012345678", "٠١٠١٢٣٤٥٦٧٨": "01012345678",
                                 "ph 12345": "PH-0012345", "0000000000": "", "01000000000": "", "N/A": "", "لا يوجد": ""})

    def test_national_ids(self):
        self.check(clean.national_id, {"2950415 2401234": "29504152401234", "29504152401234.0": "29504152401234",
                                       "٢٩٥٠٤١٥٢٤٠١٢٣٤": "29504152401234", "2.95E+13": "", "-": ""})

    def test_families(self):
        count = lambda *people: clean.count_families(*map(pd.Series, zip(*people)))
        self.assertEqual(count(("HASSAN", "A1"), ("HASAN", "A1")), 1)  # one slip, same address
        self.assertEqual(count(("HASSAN", "A1"), ("HASAN", "A2")), 2)  # similar names, different homes
        self.assertEqual(count(("HASSAN", "A1"), ("", "A9")), 1)  # an empty name proves nothing


class Uploads(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.want = flags(analyse(csv(sample()), "clean.csv"))

    def same(self, raw: bytes, name: str):
        self.assertEqual(flags(analyse(raw, name)), self.want)

    def test_other_ways_of_writing(self):
        df = sample()
        for c in DATE_COLUMNS:
            df[c] = df[c].map(day_first)
        df["submitted_at"] = df["submitted_at"].map(lambda s: day_first(s[:10]) + " " + s[11:])
        df["national_id"] = df["national_id"].map(lambda s: s.translate(ARABIC))
        df["phone"] = df["phone"].str.lower().str.replace("-", " ")
        df["gender"] = df["gender"].map({"M": "ذكر", "F": "أنثى"})
        df["agent_id"] = " " + df["agent_id"].str.lower()
        df["income_proof_received"] = df["income_proof_received"].replace("", "-")
        df.columns = [c.replace("_", " ").title() for c in df.columns]
        self.same(csv(df), "messy.csv")
        self.same(csv(df, sep=";"), "semicolon.csv")

    def test_arabic_windows_csv(self):
        df = sample()
        df["gender"] = df["gender"].map({"M": "ذكر", "F": "أنثى"})
        self.same(csv(df, "cp1256", ";"), "windows.csv")

    def test_excel_date_and_number_cells(self):
        df = sample()
        for c in [*DATE_COLUMNS, "submitted_at"]:
            df[c] = pd.to_datetime(df[c])
        df["national_id"] = df["national_id"].astype("int64")
        self.same(excel(df), "cells.xlsx")

    def test_empty_rows_at_the_end(self):
        df = sample()
        self.same(csv(pd.concat([df, pd.DataFrame("", index=range(5), columns=df.columns)])), "rows.csv")

    def test_empty_phones_are_missing_not_shared(self):
        df = sample("01_clean")
        df.loc[:9, "phone"] = ["", "-", "N/A", "0000000000", "", "", "لا يوجد", "", "none", "."]
        res = analyse(csv(df), "phones.csv")
        self.assertEqual({f for f, c in flags(res).items() if c}, set(df.loc[:9, "file_id"]))
        self.assertTrue(all(c in ([], ["details_missing"]) for c in flags(res).values()))
        self.assertEqual(res["groups"], [])

    def test_real_phone_numbers_link_in_any_form(self):
        df = sample("01_clean")
        df.loc[:2, "phone"] = ["01012345678", "+20 101 234 5678", "1012345678"]
        res = analyse(csv(df), "ring.csv")
        self.assertEqual({f for f, c in flags(res).items() if "shared_phone" in c}, set(df.loc[:2, "file_id"]))
        details = [a["detail"] for r in res["rows"] for a in r["alerts"]]
        self.assertFalse(any("01012345678" in d for d in details))  # never the full number on screen

    def test_identity_result(self):
        df = sample("01_clean")
        df.loc[0, "verification_result"] = ""
        self.assertEqual({f for f, c in flags(analyse(csv(df), "blank.csv")).items() if c}, {df.loc[0, "file_id"]})
        res = analyse(csv(df.drop(columns="verification_result")), "no_column.csv")
        self.assertEqual(res["flagged"], 0)
        self.assertTrue(any("verification_result" in n for n in res["notes"]))

    def test_refused_with_a_reason(self):
        for col, value in {"submitted_at": "soon", "file_id": "", "national_id_copy_received": "last week"}.items():
            df = sample("01_clean")
            df.loc[0, col] = value
            with self.subTest(col=col):
                self.assertFalse(analyse(csv(df), "bad.csv")["ok"])
        df["submitted_at"] = "2027-06-21"
        self.assertFalse(analyse(csv(df), "no_time.csv")["ok"])


if __name__ == "__main__":
    unittest.main()
