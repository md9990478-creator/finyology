"""Read values written in different ways as the same value, before any check runs.

Agents and banks write the same fact differently: 04/05/1995 or 1995-05-04, Arabic digits, +20 before a mobile
number, "-" for an empty cell. Without this step the checks would flag the writing, not the customer. Nothing is
guessed: a value that cannot be read with certainty becomes empty, and the missing_details check reports it.
Dates with slashes are read day first, as they are written in Egypt.
"""

from __future__ import annotations

import re

import pandas as pd

ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
INVISIBLE = re.compile("[\u200b-\u200f\u202a-\u202e\u2066-\u2069\ufeff\u0640\u064b-\u0652]")  # direction marks, tatweel, vowels
EMPTY = {"", "-", "--", "---", ".", "?", "n/a", "na", "nan", "nat", "none", "null", "#n/a", "unknown", "لا يوجد", "غير معروف", "غير متوفر", "بدون"}
LETTERS = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه"})
EXCEL_DAY_ZERO = pd.Timestamp("1899-12-30")
GENDERS = {"m": "M", "male": "M", "ذكر": "M", "f": "F", "female": "F", "انثي": "F"}


def text(value: object) -> str:
    """Trimmed text with Western digits; placeholders such as "-" or "N/A" become empty."""
    s = INVISIBLE.sub("", str(value)).translate(ARABIC_DIGITS)
    s = " ".join(s.split())
    return "" if s.lower() in EMPTY else s


def date(value: object, with_time: bool = False) -> str:
    """A date as YYYY-MM-DD (with HH:MM if asked), or empty when it cannot be read with certainty."""
    s = text(value)
    if re.fullmatch(r"\d{5}(\.\d+)?", s):  # Excel stores a date as a number of days
        when = EXCEL_DAY_ZERO + pd.Timedelta(minutes=round(float(s) * 1440))
    else:
        m = re.fullmatch(r"(\d{1,4})\s*[-/.]\s*(\d{1,2})\s*[-/.]\s*(\d{1,4})(?:[ T]+(\d{1,2}):(\d{2})(?::\d{2}(?:\.\d+)?)?)?", s)
        if not m:
            return ""
        a, month, c = m[1], m[2], m[3]
        if len(a) == 4 and len(c) <= 2:
            year, day = a, c
        elif len(c) == 4 and len(a) <= 2:
            year, day = c, a
        else:
            return ""  # a two-digit year does not say which century
        try:
            when = pd.Timestamp(int(year), int(month), int(day), int(m[4] or 0), int(m[5] or 0))
        except ValueError:
            return ""
    return when.strftime("%Y-%m-%d %H:%M" if with_time else "%Y-%m-%d")


def national_id(value: object) -> str:
    """Digits only. Excel's 2.99E+13 has lost digits, so it counts as empty."""
    s = re.sub(r"\.0+$", "", text(value))
    return "" if re.search(r"\d[eE]\+?\d", s) else re.sub(r"[\s-]", "", s)


def phone(value: object) -> str:
    """One form for each number: 01012345678, however it was typed. The synthetic tokens keep the form PH-0012345.
    Filler such as 0000000000 becomes empty, or every customer without a phone would look like one fraud ring."""
    s = text(value).upper()
    if m := re.fullmatch(r"PH[\s-]*(\d+)", s):
        return f"PH-{m[1].zfill(7)}"
    digits = re.sub(r"[\s().+-]", "", re.sub(r"\.0+$", "", s))
    if not digits.isdigit():
        return digits
    if m := re.fullmatch(r"(?:00)?20(1\d{9})|0?(1\d{9})", digits):
        digits = "0" + (m[1] or m[2])
    return "" if len(set(digits[-8:])) == 1 else digits


def code(value: object) -> str:
    """IDs such as AG-001: capital letters, no spaces."""
    return text(value).upper().replace(" ", "")


def gender(value: object) -> str:
    return GENDERS.get(text(value).lower().translate(LETTERS), "")


def name(value: object) -> str:
    """For comparing names: capital letters, and one form for Arabic letters that are often swapped (أ/ا, ة/ه, ى/ي)."""
    return text(value).upper().translate(LETTERS)


CLEANERS = {"national_id": national_id, "phone": phone, "address_id": code, "gender": gender, "birth_date": date,
            "customer_name": name, "family_name": name, "received_at": date, "confirmed_at": date, "result": lambda v: text(v).lower()}


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Clean every column that has a cleaner. Each distinct value is cleaned once."""
    out = df.copy()
    for col in out.columns.intersection(list(CLEANERS)):
        out[col] = out[col].map({v: CLEANERS[col](v) for v in out[col].unique()}).astype(object)
    return out


def nearly_same(a: str, b: str) -> bool:
    """One slip of the keyboard apart: a letter changed, added, missing, or two letters swapped."""
    if a == b:
        return True
    if abs(len(a) - len(b)) > 1:
        return False
    i = next((k for k, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    return (a[i + 1:] == b[i + 1:] or a[i + 1:] == b[i:] or a[i:] == b[i + 1:]
            or (a[i:i + 2] == b[i:i + 2][::-1] and a[i + 2:] == b[i + 2:]))


def count_families(names: pd.Series, addresses: pd.Series) -> int:
    """How many different families these files belong to. People at one address whose family names differ by one
    slip are one family. A file without a family name proves nothing, so it is not counted."""
    families: list[set[tuple[str, str]]] = []
    for person in sorted({(n, a) for n, a in zip(names, addresses) if n}):
        same = [f for f in families if any(n == person[0] or (a and a == person[1] and nearly_same(n, person[0])) for n, a in f)]
        families = [f for f in families if f not in same] + [set().union({person}, *same)]
    return len(families)
