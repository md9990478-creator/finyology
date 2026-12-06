"""Create the made-up Excel files for the bill demo: one per company. ALL DATA IS SYNTHETIC.

    python -m src.app.make_bill_sheets

The server also runs this when it starts. Existing files are never changed, so your edits are safe.
To get a fresh copy of a file, delete it and run this again. The names, numbers, amounts and dates are
made up from a fixed seed, so everyone on the team gets the same files.

Each test customer shows one case. The last two digits of an account number are the customer's number:
10010003 (electricity), 20010003 (water) and 30010003 (gas) all belong to customer 3.
"""

from __future__ import annotations

import random
from datetime import date, timedelta

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

from src.app import demo_bills as bills
from src.config import SEED

AS_OF = date(2026, 11, 29)  # when the companies "sent" the data; fixed so the files never change
FIRST_MONTH = date(2025, 11, 1)
FIRST_ACCOUNT = {"electricity": 10010000, "water": 20010000, "gas": 30010000}
TYPICAL_BILL = {"electricity": 450, "water": 120, "gas": 110}  # made-up EGP per month
SPARE_CUSTOMERS = 5  # empty rows, with formulas ready, for the team's own test customers

# Number, name, case shown in the file, and how the customer pays. "other" covers every service not named.
CUSTOMERS = [
    (1, "حسن التجريبي", "بيدفع كل الفواتير في ميعادها", {"other": "good"}),
    (2, "سارة التجريبي", "اتأخرت شهر واحد في كل خدمة", {"other": "one_late"}),
    (3, "محمود التجريبي", "بيتأخر في أغلب الفواتير", {"other": "late"}),
    (4, "هدى التجريبي", "بتتأخر في فواتير المياه بس", {"water": "late", "other": "good"}),
    (5, "كريم التجريبي", "عداد الكهرباء كارت", {"electricity": "prepaid", "other": "good"}),
    (6, "منى التجريبي", "حساب الكهرباء باسم والدتها", {"electricity": "other_owner", "other": "good"}),
    (7, "ياسر التجريبي", "كان بيتأخر، وبقى بيدفع في ميعاده آخر 8 شهور", {"other": "improving"}),
    (8, "نورا التجريبي", "آخر فاتورتين في كل خدمة لسه ماتدفعوش", {"other": "unpaid"}),
    (9, "عمر التجريبي", "حسابات جديدة، عندها 4 فواتير بس", {"other": "new"}),
    (10, "دينا التجريبي", "معندهاش غاز طبيعي", {"gas": None, "other": "good"}),
]
OTHER_OWNER = "سعاد التجريبي"  # customer 6's mother

TITLE = Font(name="Arial", size=14, bold=True)
TEXT = Font(name="Arial", size=11)
BOLD = Font(name="Arial", size=11, bold=True)
INPUT = Font(name="Arial", size=11, color="0000FF")  # blue = you can edit it
WARNING = Font(name="Arial", size=11, bold=True, color="9C2A00")
HEADER = Font(name="Arial", size=11, bold=True, color="FFFFFF")
HEADER_FILL = PatternFill("solid", fgColor="1F66BD")
EDIT_FILL = PatternFill("solid", fgColor="FFFF00")
LINE = Border(*[Side(style="thin", color="DDDCD5")] * 4)
DATE_FORMAT, MONTH_FORMAT, MONEY_FORMAT = "dd/mm/yyyy", "mm/yyyy", "#,##0"
HEADER_ROW = 3
RTL = 2  # reading order, so lines that start with a number still read from the right


def month_start(index: int) -> date:
    months = FIRST_MONTH.year * 12 + FIRST_MONTH.month - 1 + index
    return date(months // 12, months % 12 + 1, 1)


def make_bills(service: str, number: int, case: str) -> list[tuple]:
    """Twelve (month, amount, due date, payment date) rows for one account, or fewer for a new one."""
    rng = random.Random(f"{SEED}:{service}:{number}")
    late = {
        "late": rng.sample(range(12), 8),
        "one_late": [rng.randrange(12)],
        "improving": range(4),
    }.get(case, [])
    typical = TYPICAL_BILL[service] * rng.uniform(0.7, 1.4)
    rows = []
    for index in range(8 if case == "new" else 0, 12):
        month = month_start(index)
        amount = round(typical * rng.uniform(0.8, 1.25))
        if case == "prepaid":
            rows.append((month, amount, None, month + timedelta(days=rng.randint(0, 27))))
            continue
        due = month_start(index + 1).replace(day=20)
        if case == "unpaid" and index >= 10:
            paid = None
        elif index in late:
            paid = due + timedelta(days=rng.randint(3, min(40, (AS_OF - due).days)))  # never after AS_OF
        else:
            paid = due - timedelta(days=rng.randint(0, 12))
        rows.append((month, amount, due, paid))
    return rows


# ---------------------------------------------------------------- writing the workbook

def _prepare(sheet, title: str, widths: list[int]) -> None:
    sheet.sheet_view.rightToLeft = True
    sheet.sheet_view.showGridLines = False
    for index, width in enumerate(widths, start=1):
        sheet.column_dimensions[get_column_letter(index)].width = width
    sheet["A1"], sheet["A1"].font = title, TITLE


def _table(sheet, headers: list[str], last_row: int) -> None:
    sheet["A2"] = "بيانات وهمية للتجربة فقط. الخط الأزرق تقدر تعدّله، والأسود معادلات متعدّلهاش."
    sheet["A2"].font = WARNING
    for column, text in enumerate(headers, start=1):
        cell = sheet.cell(HEADER_ROW, column, text)
        cell.font, cell.fill, cell.border = HEADER, HEADER_FILL, LINE
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    sheet.row_dimensions[HEADER_ROW].height = 34
    sheet.freeze_panes = sheet.cell(HEADER_ROW + 1, 1)
    sheet.auto_filter.ref = f"A{HEADER_ROW}:{get_column_letter(len(headers))}{last_row}"


def _write_row(sheet, row: int, inputs: list, formulas: list[str], formats: list[str]) -> None:
    for column, value in enumerate(inputs + formulas, start=1):
        cell = sheet.cell(row, column, value)
        cell.font = INPUT if column <= len(inputs) else TEXT
        cell.number_format, cell.border = formats[column - 1], LINE
        cell.alignment = Alignment(horizontal="right", readingOrder=RTL)


def build_workbook(service: str) -> Workbook:
    name = bills.SERVICES[service]
    customers, all_bills = [], []
    for number, customer, case_text, cases in CUSTOMERS:
        case = cases.get(service, cases["other"])
        if case is None:
            continue
        account = FIRST_ACCOUNT[service] + number
        owner = OTHER_OWNER if case == "other_owner" else customer
        meter = bills.PREPAID_METER if case == "prepaid" else bills.NORMAL_METER
        if case == "other_owner":
            case_text = f"ده حساب {customer}، بس باسم والدتها"
        customers.append([account, owner, meter, case_text])
        all_bills += [[account, *bill] for bill in make_bills(service, number, case)]

    first = HEADER_ROW + 1
    last_customer = HEADER_ROW + len(customers) + SPARE_CUSTOMERS
    last_bill = HEADER_ROW + len(all_bills) + SPARE_CUSTOMERS * 12

    book = Workbook()
    info = book.active
    info.title = bills.INFO_SHEET
    _prepare(info, f"شركة {name} (شركة وهمية)", [30, 16, 90])
    info["A2"] = "كل البيانات هنا وهمية ومعمولة بالكود. مفيش شركة حقيقية بعتتها، ومفيش اتفاق مع أي شركة."
    info["A2"].font = WARNING
    info["A4"], info["A4"].font = bills.AS_OF_LABEL, BOLD
    info["B4"], info["B4"].font, info["B4"].fill = AS_OF, INPUT, EDIT_FILL
    info["B4"].number_format, info["B4"].alignment = DATE_FORMAT, Alignment(horizontal="right")
    notes = [
        ("التاريخ ده بيعمل إيه؟", "أي فاتورة ميعادها عدى قبل التاريخ ده وماتدفعتش بتتحسب متأخرة."),
        ("إزاي تجرب؟", f"1. اختار عميل من شيت «{bills.CUSTOMERS_SHEET}»."),
        (None, "2. في الموقع، اكتب اسمه زي ما هو في الخطوة 1، ورقم الحساب في الخطوة 5 بعد ما توافق على سجل الفواتير."),
        (None, "3. في صفحة الموظف، افتح الطلب واختار «لا يوجد سجل» في استعلام I-Score."),
        ("حساب باسم حد تاني", f"في شركة الكهرباء، حساب منى باسم «{OTHER_OWNER}». "
                              "اكتب اسم منى ورقم 10010006، والموقع هيقولك إن الرقم مش مطابق."),
        ("إزاي تعدّل؟", "عدّل الخلايا اللي خطها أزرق بس، واحفظ الملف. مش محتاج تشغّل السيرفر من جديد."),
        (None, "الموقع بيقرا الفواتير وقت اختيار «لا يوجد سجل». التعديل بيأثر على الطلبات الجديدة، مش اللي اتقيّمت."),
        ("إزاي تضيف عميل؟", f"اكتب بياناته في أول صف فاضي في شيت «{bills.CUSTOMERS_SHEET}» (الرقم من 6 إلى 14 رقم)، "
                            f"وبعدها ضيف فواتيره في شيت «{bills.BILLS_SHEET}»."),
        ("لو فاتورة ماتدفعتش", f"سيب «{bills.PAID}» فاضي."),
        ("لو العداد كارت", f"اختار «{bills.PREPAID_METER}»، واكتب كل شحنة في صف، وسيب «{bills.DUE}» فاضي."),
        ("الموقع بيحسب إيه؟", f"آخر {bills.HISTORY_MONTHS} فاتورة لكل حساب، من غير الفواتير اللي لسه ميعادها ماجاش في حساب الالتزام."),
        ("فروض البيانات", f"فاتورة واحدة كل شهر، وآخر ميعاد يوم 20 في الشهر اللي بعده. متوسط الفاتورة "
                          f"{TYPICAL_BILL[service]} جنيه تقريبًا، وده رقم إحنا افترضناه ومالوش مصدر."),
        ("عايز النسخة الأصلية؟", "امسح الملف وشغّل السيرفر من جديد، وهيتعمل تاني."),
    ]
    for row, (label, text) in enumerate(notes, start=6):
        info.cell(row, 1, label).font = BOLD
        info.merge_cells(start_row=row, end_row=row, start_column=2, end_column=3)
        info.cell(row, 2, text).font = TEXT
        info.cell(row, 2).alignment = Alignment(
            horizontal="right", vertical="top", wrap_text=True, readingOrder=RTL)
        info.cell(row, 1).alignment = Alignment(vertical="top")

    # Customers: the last three columns are formulas over the bills sheet.
    sheet = book.create_sheet(bills.CUSTOMERS_SHEET)
    _prepare(sheet, f"عملاء شركة {name} (وهمية)", [16, 22, 14, 44, 18, 20, 18])
    _table(sheet, [bills.ACCOUNT, bills.OWNER, bills.METER, "الحالة اللي بنجربها", "فواتير ميعادها جه",
                   "اتدفعت في ميعادها", "متوسط الفاتورة (جنيه)"], last_customer)
    accounts = f"'{bills.BILLS_SHEET}'!$A${first}:$A${last_bill}"
    amounts = f"'{bills.BILLS_SHEET}'!$C${first}:$C${last_bill}"
    results = f"'{bills.BILLS_SHEET}'!$G${first}:$G${last_bill}"
    for row in range(first, last_customer + 1):
        index = row - first
        inputs = customers[index] if index < len(customers) else [None] * 4
        due = "+".join(f'COUNTIFS({accounts},A{row},{results},"{text}")' for text in ("في ميعاده", "متأخر", "ماتدفعتش"))
        _write_row(sheet, row, inputs, [
            f'=IF(A{row}="","",{due})',
            f'=IF(A{row}="","",COUNTIFS({accounts},A{row},{results},"في ميعاده"))',
            f'=IF(A{row}="","",IFERROR(AVERAGEIFS({amounts},{accounts},A{row}),""))',
        ], ["0", "General", "General", "General", "0", "0", MONEY_FORMAT])
    meter_list = DataValidation(type="list", formula1=f'"{bills.NORMAL_METER},{bills.PREPAID_METER}"', allow_blank=True)
    sheet.add_data_validation(meter_list)
    meter_list.add(f"C{first}:C{last_customer}")

    # Bills: days late and the result are formulas, using the data date on the first sheet.
    sheet = book.create_sheet(bills.BILLS_SHEET)
    _prepare(sheet, f"فواتير شركة {name} (وهمية)", [16, 12, 20, 18, 16, 14, 20])
    _table(sheet, [bills.ACCOUNT, bills.MONTH, bills.AMOUNT, bills.DUE, bills.PAID, "أيام التأخير", "النتيجة"],
           last_bill)
    as_of = f"'{bills.INFO_SHEET}'!$B$4"
    for row in range(first, last_bill + 1):
        index = row - first
        inputs = all_bills[index] if index < len(all_bills) else [None] * 5
        _write_row(sheet, row, inputs, [
            f'=IF(OR(A{row}="",D{row}=""),"",MAX(0,IF(E{row}="",{as_of},E{row})-D{row}))',
            f'=IF(A{row}="","",IF(D{row}="","شحن كارت",IF(E{row}="",'
            f'IF({as_of}>D{row},"ماتدفعتش","لسه ميعادها ماجاش"),IF(F{row}>0,"متأخر","في ميعاده"))))',
        ], ["0", MONTH_FORMAT, MONEY_FORMAT, DATE_FORMAT, DATE_FORMAT, "0", "General"])
    result_cells = f"G{first}:G{last_bill}"
    for text, color in (("في ميعاده", "0A6B0A"), ("متأخر", "B02A2A"), ("ماتدفعتش", "B02A2A")):
        sheet.conditional_formatting.add(
            result_cells, CellIsRule(operator="equal", formula=[f'"{text}"'], font=Font(color=color, bold=True)))

    for sheet in book:
        sheet.page_setup.orientation, sheet.page_setup.fitToHeight = "landscape", 0
        sheet.sheet_properties.pageSetUpPr.fitToPage = True
    return book


def create_missing() -> list[str]:
    """Create the company files that do not exist yet, and return their names."""
    bills.BILLS_DIR.mkdir(parents=True, exist_ok=True)
    created = []
    for service, file_name in bills.FILES.items():
        path = bills.BILLS_DIR / file_name
        if not path.exists():
            build_workbook(service).save(path)
            created.append(file_name)
    return created


if __name__ == "__main__":
    new_files = create_missing()
    for file_name in bills.FILES.values():
        print(f"{'created' if file_name in new_files else 'kept   '}  {bills.BILLS_DIR / file_name}")
