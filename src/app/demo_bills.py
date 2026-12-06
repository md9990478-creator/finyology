"""Utility-bill history for the web prototype, read from made-up Excel sheets. ALL DATA IS SYNTHETIC.

There is one Excel file per made-up company in data/demo/bills (git-ignored, created by
make_bill_sheets.py). The files stand in for a company's reply, so you can edit them, save, and try
again without restarting the server. No company is contacted and we have no agreement with any company.

A real version would need an agreement and a secure connection with each company, the customer's
explicit consent, and a reliable identity check by the company. This demo only compares names, which
is not enough in real life because many people share a name.

The summary (bills on time, averages) is plain arithmetic, not a model: the model would use these
numbers as inputs. Every service has one bill a month here, to keep it simple.
"""

from __future__ import annotations

import io
import os
import re
from datetime import date, datetime
from pathlib import Path
from zipfile import BadZipFile

from openpyxl import load_workbook

from src.config import DATA_DIR

BILLS_DIR = Path(os.environ.get("FINYOLOGY_BILLS_DIR", DATA_DIR / "demo" / "bills"))
SERVICES = {"electricity": "الكهرباء", "water": "المياه", "gas": "الغاز"}
FILES = {service: f"{service}_company.xlsx" for service in SERVICES}

# Names shared by the file generator and the reader.
INFO_SHEET, CUSTOMERS_SHEET, BILLS_SHEET = "اقرأني", "العملاء", "الفواتير"
AS_OF_LABEL = "تاريخ استخراج البيانات"
ACCOUNT, OWNER, METER = "رقم الحساب", "اسم صاحب الحساب", "نوع العداد"
MONTH, AMOUNT, DUE, PAID = "الشهر", "قيمة الفاتورة (جنيه)", "آخر ميعاد للدفع", "تاريخ الدفع"
NORMAL_METER, PREPAID_METER = "عادي", "كارت"
HISTORY_MONTHS = 12

ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def same_name(first: str, second: str) -> bool:
    """Compare names, ignoring spaces, diacritics and common spelling differences (أ/ا, ة/ه, ى/ي)."""
    def simple(name: str) -> str:
        name = re.sub("[ـً-ْ]", "", name).translate(str.maketrans("أإآةى", "ااا" + "هي"))
        return " ".join(name.translate(ARABIC_DIGITS).casefold().split())
    return simple(first) == simple(second)


# ---------------------------------------------------------------- reading one company's file

def _rows(book, sheet_name: str, columns: list[str], where: str) -> list[tuple[int, dict]]:
    """Rows under the header row as (Excel row number, values by column). Rows with no account are skipped."""
    if sheet_name not in book.sheetnames:
        raise ValueError(f"{where}: مفيش شيت اسمه «{sheet_name}»")
    positions, found = None, []
    for number, values in enumerate(book[sheet_name].iter_rows(values_only=True), start=1):
        if positions is None:
            if ACCOUNT in values:
                missing = [column for column in columns if column not in values]
                if missing:
                    raise ValueError(f"{where}، شيت {sheet_name}: ناقص عمود «{missing[0]}»")
                positions = {column: values.index(column) for column in columns}
            continue
        row = {column: values[index] if index < len(values) else None for column, index in positions.items()}
        if row[ACCOUNT] not in (None, ""):
            found.append((number, row))
    if positions is None:
        raise ValueError(f"{where}، شيت {sheet_name}: مفيش عمود «{ACCOUNT}»")
    return found


def _account(value) -> str:
    """Excel may store an account number as a number or as text."""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return "".join(str(value).split()).translate(ARABIC_DIGITS)


def _date(value, place: str, required: bool = True) -> date | None:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if value in (None, "") and not required:
        return None
    raise ValueError(f"{place}: لازم تاريخ صحيح")


def read_company(service: str) -> dict:
    """Read one company's file: {"as_of": date, "customers": {account: ...}, "bills": {account: [...]}}."""
    where = f"ملف {FILES[service]}"
    try:
        content = (BILLS_DIR / FILES[service]).read_bytes()  # the file is not kept open, so Excel can save it
        book = load_workbook(io.BytesIO(content), read_only=True, data_only=True)
    except FileNotFoundError as exc:
        raise ValueError(f"{where} مش موجود. شغّل السيرفر من جديد عشان يتعمل.") from exc
    except OSError as exc:
        raise ValueError(f"مش عارفين نفتح {where}. احفظه واقفله في Excel وجرّب تاني.") from exc
    except (BadZipFile, KeyError, ValueError) as exc:
        raise ValueError(f"{where} مش ملف Excel سليم.") from exc

    if INFO_SHEET not in book.sheetnames:
        raise ValueError(f"{where}: مفيش شيت اسمه «{INFO_SHEET}»")
    as_of = next((row[1] for row in book[INFO_SHEET].iter_rows(max_col=2, values_only=True)
                  if len(row) > 1 and row[0] == AS_OF_LABEL), None)
    as_of = _date(as_of, f"{where}، {AS_OF_LABEL}")

    customers: dict[str, dict] = {}
    for number, row in _rows(book, CUSTOMERS_SHEET, [ACCOUNT, OWNER, METER], where):
        place, account = f"{where}، شيت {CUSTOMERS_SHEET}، صف {number}", _account(row[ACCOUNT])
        if account in customers:
            raise ValueError(f"{place}: رقم الحساب {account} متكرر")
        if not isinstance(row[OWNER], str) or not row[OWNER].strip():
            raise ValueError(f"{place}: اكتب اسم صاحب الحساب")
        if row[METER] not in (NORMAL_METER, PREPAID_METER):
            raise ValueError(f"{place}: نوع العداد لازم يكون «{NORMAL_METER}» أو «{PREPAID_METER}»")
        customers[account] = {"owner": row[OWNER], "prepaid": row[METER] == PREPAID_METER}

    bills: dict[str, list[dict]] = {}
    for number, row in _rows(book, BILLS_SHEET, [ACCOUNT, MONTH, AMOUNT, DUE, PAID], where):
        place, account = f"{where}، شيت {BILLS_SHEET}، صف {number}", _account(row[ACCOUNT])
        if account not in customers:
            raise ValueError(f"{place}: رقم الحساب {account} مش موجود في شيت {CUSTOMERS_SHEET}")
        amount = row[AMOUNT]
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or amount < 0:
            raise ValueError(f"{place}، {AMOUNT}: لازم رقم")
        prepaid = customers[account]["prepaid"]
        bills.setdefault(account, []).append({
            "month": _date(row[MONTH], f"{place}، {MONTH}"),
            "amount": amount,
            "due": None if prepaid else _date(row[DUE], f"{place}، {DUE}"),
            "paid": _date(row[PAID], f"{place}، {PAID}", required=False),
        })
    return {"as_of": as_of, "customers": customers, "bills": bills}


# ---------------------------------------------------------------- history and summary

def _month(bill: dict, as_of: date) -> dict:
    """One month for the bank page. `days_late` is 0 when paid by the due date."""
    month = {"month": f"{bill['month']:%Y-%m}", "amount": round(bill["amount"], 2)}
    if bill["due"] is None:  # a prepaid top-up has no due date, so it cannot be on time or late
        return month
    if bill["paid"] is None and as_of <= bill["due"]:
        return {**month, "not_due": True}
    month["days_late"] = max(0, ((bill["paid"] or as_of) - bill["due"]).days)
    if bill["paid"] is None:
        month["unpaid"] = True
    return month


def account_history(service: str, account: str, customer_name: str) -> dict:
    """The last 12 bills for one account. Nothing is shared unless the account owner's name matches."""
    history = {"name": SERVICES[service], "account_end": account[-3:], "status": "billed", "months": [],
               "average": None}
    company = read_company(service)
    customer = company["customers"].get(account)
    if customer is None or not same_name(customer["owner"], customer_name):
        # Same answer for both cases, so it never reveals that someone else owns the account.
        return {**history, "status": "not_matched"}
    if customer["prepaid"]:
        history["status"] = "prepaid"

    bills = sorted(company["bills"].get(account, []), key=lambda bill: bill["month"])[-HISTORY_MONTHS:]
    months = history["months"] = [_month(bill, company["as_of"]) for bill in bills]
    if months:
        history["average"] = round(sum(month["amount"] for month in months) / len(months))
    if not customer["prepaid"]:
        due = [month for month in months if "days_late" in month]
        history["due"] = len(due)
        history["on_time"] = sum(month["days_late"] == 0 for month in due)
        history["unpaid"] = sum("unpaid" in month for month in due)
        history["longest_delay"] = max((month["days_late"] for month in due), default=0)
    return history


def lookup(accounts: dict | None, customer_name: str) -> dict | None:
    """Bill summary for the accounts the customer agreed to share, or None if there are none.

    Raises ValueError with an Arabic message if a company's file is missing or has a mistake.
    """
    if not accounts:
        return None
    services = [account_history(service, account, customer_name) for service, account in accounts.items()]
    billed = [service for service in services if service["status"] == "billed"]
    averages = [service["average"] for service in services if service["average"] is not None]
    return {
        "services": services,
        "on_time": sum(service["on_time"] for service in billed),
        "total": sum(service["due"] for service in billed),
        "unpaid": sum(service["unpaid"] for service in billed),
        # Different months with a bill that was due: two services in one month still count once.
        "months": len({m["month"] for service in billed for m in service["months"] if "days_late" in m}),
        "average": sum(averages) if averages else None,
    }
