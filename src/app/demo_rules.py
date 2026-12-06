"""Application form, bank rules and recommendation for the website.

The assessment keeps three things separate on purpose:
- model risk: a PD learned from real Home Credit data (src/app/risk.py), not from made-up points;
- bank rules: instalment cap, monthly budget, age and income proof. The limits are demo settings;
- insights: facts for the officer to check or weigh, such as bills, gam'eyas and guarantees. They
  never change the model result or the recommendation, because we have no real data linking them to
  repayment.

Apart from the simulated bill history (demo_bills.py), everything in an application is the
customer's own statement. The bank must verify it.
"""

from __future__ import annotations

import math
import re

from src.app.demo_bills import SERVICES

# Demo policy settings. The real values come from the bank.
ANNUAL_RATE = 0.25  # illustrative reducing-balance rate
INSTALMENT_CAP = 0.50  # all monthly instalments / monthly income (CBE figure still to be verified)
MIN_LEFT_SHARE = 0.10  # income that must be left after all costs and the new instalment; not a bank rule
MAX_AGE_AT_END = 60  # placeholder, not a bank rule
MIN_LOAN, MAX_LOAN = 5_000, 500_000
AMOUNT_STEP = 1_000
TERMS = [6, 12, 18, 24, 36, 48]
# Bills are information for the officer only. These limits decide which list they appear in.
GOOD_BILLS_FROM, BAD_BILLS_BELOW = 11 / 12, 8 / 12  # share of bills paid on time
MIN_BILL_MONTHS = 6  # a shorter bill history is too short to say whether the customer pays on time

JOBS = {
    "government": "موظف حكومة",
    "private": "موظف قطاع خاص",
    "freelance": "عمل حر",
    "business": "صاحب محل أو نشاط",
    "retired": "على المعاش",
    "none": "مش شغال حاليًا",
}
JOBS_WITHOUT_TENURE = ["retired", "none"]
JOBS_WITH_CONTRACT = ["government", "private"]
# The keys of EDUCATION, FAMILY_STATUS, HOUSING, OCCUPATIONS and SECTORS match src/features/website.py.
EDUCATION = {"basic": "إعدادية أو أقل", "secondary": "ثانوي أو دبلوم أو معهد",
             "incomplete": "جامعة ولسه ماخلصتش", "university": "جامعة أو أعلى"}
FAMILY_STATUS = {"married": "متجوز", "single": "أعزب", "separated": "منفصل أو مطلق", "widowed": "أرمل"}
OTHER = "حاجة تانية"
OCCUPATIONS = {
    "manager": "مدير", "office": "موظف مكتب أو محاسب أو سكرتارية", "tech": "متخصص تقني أو IT",
    "health": "مجال الصحة", "sales": "مبيعات أو تسويق عقاري", "driver": "سواق", "labourer": "عامل",
    "low_skill": "عامل من غير حرفة", "service": "طبخ أو تنضيف أو خدمة", "security": "أمن وحراسة",
}
SECTORS = {
    "government": "جهة حكومية", "education": "تعليم", "health": "صحة",
    "uniformed": "جيش أو شرطة أو طوارئ", "finance": "بنوك وتأمين", "trade": "تجارة ومحلات",
    "industry": "مصانع", "construction": "مقاولات وبناء", "transport": "نقل ومواصلات",
    "security": "شركة أمن", "hospitality": "فنادق ومطاعم", "agriculture": "زراعة", "other": "مجال تاني",
}
YES_NO = {"yes": "أيوه", "no": "لأ"}
HOUSING = {"owned": "ملك", "rented": "إيجار", "family": "مع الأهل"}
ADDRESS_TIME = {"under_1y": "أقل من سنة", "1_to_5y": "من سنة لأقل من 5 سنين", "over_5y": "5 سنين أو أكتر"}
# Only to show requests sent before the form asked for the number of years.
PHONE_TIME = {"under_6m": "أقل من 6 شهور", "6m_to_5y": "من 6 شهور لأقل من 5 سنين", "over_5y": "5 سنين أو أكتر"}
CONTRACTS = {"permanent": "دائم", "temporary": "مؤقت", "none": "من غير عقد"}
EMPLOYER_SIZES = {"small": "أقل من 10 موظفين", "medium": "من 10 إلى 99 موظف", "large": "100 موظف أو أكتر"}
INCOME_CHANNELS = {"bank": "تحويل على حساب بنكي", "wallet": "محفظة موبايل", "cash": "كاش", "mixed": "أكتر من طريقة"}
SAVINGS = {"none": "مفيش مدخرات", "under_1m": "أقل من شهر", "1_to_3m": "من شهر لـ 3 شهور", "over_3m": "أكتر من 3 شهور"}
GAMEYA_TURNS = {"early": "في الأول", "middle": "في النص", "late": "في الآخر"}
GUARANTEES = {"income_transfer": "تحويل الدخل على البنك", "guarantor": "ضامن", "cash_collateral": "وديعة أو شهادة كضمان"}
PURPOSES = {
    "home": "تجديد أو تجهيز شقة",
    "marriage": "جواز",
    "education": "تعليم",
    "medical": "علاج",
    "goods": "شراء أجهزة",
    "other": "حاجة تانية",
}
GOVERNORATES = [
    "القاهرة", "الجيزة", "الإسكندرية", "القليوبية", "الشرقية", "الدقهلية", "البحيرة", "الغربية",
    "المنوفية", "كفر الشيخ", "دمياط", "بورسعيد", "الإسماعيلية", "السويس", "الفيوم", "بني سويف",
    "المنيا", "أسيوط", "سوهاج", "قنا", "الأقصر", "أسوان", "البحر الأحمر", "الوادي الجديد",
    "مطروح", "شمال سيناء", "جنوب سيناء",
]

PROOFS = {
    "salary_slip": "مفردات مرتب",
    "insurance": "برنت تأمينات",
    "pension": "إثبات معاش",
    "bank_statement": "كشف حساب بنكي",
    "contracts": "عقود أو فواتير شغل",
    "commercial_register": "سجل تجاري",
    "tax_card": "بطاقة ضريبية",
}
PROOFS_OF_ACTIVITY_ONLY = {"commercial_register", "tax_card"}  # they show a business exists, not its income
OLD_PROOF = "unspecified"  # requests sent before the form asked which document; never offered in the form
PROOF_TEXTS = {**PROOFS, OLD_PROOF: "إثبات دخل"}
JOB_PROOFS = {
    "government": ["salary_slip", "insurance", "bank_statement"],
    "private": ["salary_slip", "insurance", "bank_statement"],
    "freelance": ["contracts", "bank_statement", "tax_card"],
    "business": ["commercial_register", "tax_card", "contracts", "bank_statement"],
    "retired": ["pension", "bank_statement"],
    "none": ["bank_statement"],
}


def form_options() -> dict:
    """Everything the customer form needs, so the choices live in one place."""
    return {
        # One entry per drop-down list, named after its form field.
        "choices": {
            "education": EDUCATION,
            "housing": HOUSING,
            "address_time": ADDRESS_TIME,
            "family_status": FAMILY_STATUS,
            "same_home_city": YES_NO,
            "governorate": {name: name for name in GOVERNORATES},
            "job": JOBS,
            "occupation": {**OCCUPATIONS, "other": OTHER},
            "sector": SECTORS,
            "same_work_city": YES_NO,
            "contract": CONTRACTS,
            "employer_size": EMPLOYER_SIZES,
            "income_channel": INCOME_CHANNELS,
            "savings": SAVINGS,
            "gameya_turn": GAMEYA_TURNS,
            "purpose": PURPOSES,
        },
        "proofs": PROOFS,
        "job_proofs": JOB_PROOFS,
        "guarantees": GUARANTEES,
        "jobs_without_tenure": JOBS_WITHOUT_TENURE,
        "jobs_with_contract": JOBS_WITH_CONTRACT,
        "terms": TERMS,
        "min_loan": MIN_LOAN,
        "max_loan": MAX_LOAN,
        "annual_rate": ANNUAL_RATE,
    }


def money(value: float) -> str:
    return f"{value:,.0f} جنيه"


# ---------------------------------------------------------------- validation

def _number(raw: dict, key: str, label: str, low: float, high: float, whole: bool = False) -> float:
    value = raw.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"اكتب رقم صحيح في خانة: {label}")
    if whole and value != int(value):
        raise ValueError(f"لازم رقم من غير كسور في خانة: {label}")
    if not low <= value <= high:
        raise ValueError(f"{label}: لازم يكون بين {low:,} و {high:,}")
    return int(value) if whole else float(value)


def _choice(raw: dict, key: str, label: str, allowed) -> str:
    value = raw.get(key)
    if not isinstance(value, str) or value not in allowed:
        raise ValueError(f"اختار قيمة في خانة: {label}")
    return value


def _choices(raw: dict, key: str, label: str, allowed) -> list[str]:
    """Any number of the allowed values, including none."""
    values = raw.get(key)
    if not isinstance(values, list) or any(not isinstance(v, str) or v not in allowed for v in values):
        raise ValueError(f"فيه اختيار مش متاح في خانة: {label}")
    return [option for option in allowed if option in values]


def _bill_accounts(raw: dict) -> dict[str, str]:
    """At least one made-up account number. Arabic digits and spaces are accepted."""
    accounts = {}
    for service, name in SERVICES.items():
        value = raw.get(f"account_{service}") or ""
        if not isinstance(value, str):
            raise ValueError(f"رقم حساب {name} مش صالح")
        value = "".join(value.split()).translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
        if value and not re.fullmatch(r"[0-9]{6,14}", value):
            raise ValueError(f"رقم حساب {name}: لازم من 6 إلى 14 رقم")
        if value:
            accounts[service] = value
    if not accounts:
        raise ValueError("اكتب رقم حساب واحد على الأقل (كهرباء أو مياه أو غاز)، أو شيل الموافقة على سجل الفواتير")
    return accounts


def validate_loan(amount, months) -> tuple[int, int]:
    raw = {"amount": amount, "months": months}
    amount = _number(raw, "amount", "مبلغ القرض", MIN_LOAN, MAX_LOAN, whole=True)
    months = _number(raw, "months", "مدة القرض", min(TERMS), max(TERMS), whole=True)
    if months not in TERMS:
        raise ValueError("اختار مدة من المدد المتاحة")
    return amount, months


def validate_application(raw: dict) -> dict:
    """Return a clean application with known fields only, or raise ValueError with an Arabic message.

    Fields that do not apply (such as rent for an owned home) are ignored, whatever the browser sends.
    """
    name = raw.get("name")
    if not isinstance(name, str) or not 2 <= len(name.strip()) <= 60:
        raise ValueError("اكتب اسم تجريبي من 2 إلى 60 حرف")
    if raw.get("consent_iscore") is not True:
        raise ValueError("لازم توافق على الاستعلام وتقييم الطلب عشان تكمّل")

    # 1. About the customer
    app = {
        "name": name.strip(),
        "age": _number(raw, "age", "السن", 18, 80, whole=True),
        "education": _choice(raw, "education", "التعليم", EDUCATION),
        "family_status": _choice(raw, "family_status", "الحالة الاجتماعية", FAMILY_STATUS),
        "dependents": _number(raw, "dependents", "عدد اللي بتصرف عليهم", 0, 20, whole=True),
        "housing": _choice(raw, "housing", "السكن", HOUSING),
        "rent": 0.0,
        "address_time": _choice(raw, "address_time", "مدة السكن", ADDRESS_TIME),
        "live_city_differs": _choice(raw, "same_home_city", "مدينة العنوان الدائم", YES_NO) == "no",
        "phone_years": _number(raw, "phone_years", "سنين استخدام رقم الموبايل", 0, 60),
        "governorate": _choice(raw, "governorate", "المحافظة", GOVERNORATES),
    }
    if app["phone_years"] > app["age"]:
        raise ValueError("سنين استخدام رقم الموبايل ماينفعش تكون أكتر من السن")
    if app["housing"] == "rented":
        app["rent"] = _number(raw, "rent", "الإيجار في الشهر", 1, 1_000_000)

    # 2. Work and income
    job = app["job"] = _choice(raw, "job", "نوع الشغل", JOBS)
    app["years_employed"] = 0.0
    if job not in JOBS_WITHOUT_TENURE:
        app["years_employed"] = _number(raw, "years_employed", "مدة الشغل بالسنين", 0, 60)
        if app["years_employed"] > app["age"] - 15:
            raise ValueError("مدة الشغل مش منطقية بالنسبة للسن")
    app["occupation"] = app["sector"] = app["work_city_differs"] = None
    if job not in JOBS_WITHOUT_TENURE:
        occupation = _choice(raw, "occupation", "المهنة", [*OCCUPATIONS, "other"])
        app["occupation"] = None if occupation == "other" else occupation
        app["work_city_differs"] = _choice(raw, "same_work_city", "مدينة الشغل", YES_NO) == "no"
    if job in JOBS_WITH_CONTRACT:
        app["sector"] = _choice(raw, "sector", "مجال الشغل", SECTORS)
    app["contract"] = _choice(raw, "contract", "عقد الشغل", CONTRACTS) if job in JOBS_WITH_CONTRACT else None
    app["employer_size"] = (
        _choice(raw, "employer_size", "حجم الشركة", EMPLOYER_SIZES) if job == "private" else None)
    app["income"] = _number(raw, "income", "الدخل الشهري", 1_000, 1_000_000)
    app["income_channel"] = _choice(raw, "income_channel", "طريقة استلام الدخل", INCOME_CHANNELS)
    app["extra_income"] = _number(raw, "extra_income", "الدخل الإضافي", 0, 1_000_000)
    app["proofs"] = _choices(raw, "proofs", "المستندات", JOB_PROOFS[job])

    # 3. Costs, commitments and payment history outside banks
    app["living_costs"] = _number(raw, "living_costs", "مصاريف المعيشة", 0, 1_000_000)
    app["existing_instalments"] = _number(raw, "existing_instalments", "الأقساط الحالية", 0, 1_000_000)
    app["gameya_now"] = _number(raw, "gameya_now", "الجمعيات الحالية", 0, 1_000_000)
    app["savings"] = _choice(raw, "savings", "المدخرات", SAVINGS)
    app["gameya_done"] = raw.get("gameya_done") is True
    if app["gameya_done"]:
        app["gameya_monthly"] = _number(raw, "gameya_monthly", "قسط الجمعية", 1, 1_000_000)
        app["gameya_turn"] = _choice(raw, "gameya_turn", "ميعاد قبض الجمعية", GAMEYA_TURNS)
        app["gameya_proof"] = raw.get("gameya_proof") is True
    app["shop_done"] = raw.get("shop_done") is True
    if app["shop_done"]:
        app["shop_monthly"] = _number(raw, "shop_monthly", "قسط المحل", 1, 1_000_000)
        app["shop_proof"] = raw.get("shop_proof") is True

    # 4. The loan
    app["amount"], app["months"] = validate_loan(raw.get("amount"), raw.get("months"))
    app["purpose"] = _choice(raw, "purpose", "الغرض من القرض", PURPOSES)
    details = raw.get("purpose_details", "")
    if not isinstance(details, str) or len(details) > 200:
        raise ValueError("تفاصيل الغرض: لازم تكون 200 حرف أو أقل")
    app["purpose_details"] = details.strip()
    app["has_account"] = raw.get("has_account") is True
    app["guarantees"] = _choices(raw, "guarantees", "الضمانات", GUARANTEES)

    # 5. Alternative data is kept only with consent, and each source has its own consent.
    app["consent_bills"] = raw.get("consent_bills") is True
    if app["consent_bills"]:
        app["bill_accounts"] = _bill_accounts(raw)
    app["consent_wallet"] = raw.get("consent_wallet") is True
    if app["consent_wallet"]:
        app["wallet_months"] = _number(raw, "wallet_months", "مدة استخدام المحفظة", 0, 240, whole=True)
    return app


# ---------------------------------------------------------------- older requests

def is_old_format(app: dict) -> bool:
    """True for requests sent before the form asked the model's questions."""
    return app.get("family_status") is None


def with_defaults(app: dict) -> dict:
    """Fill fields that a request does not have. None means unknown, never zero or "no"."""
    missing = dict.fromkeys([
        "education", "dependents", "rent", "address_time", "phone_time", "contract", "employer_size",
        "income_channel", "extra_income", "living_costs", "gameya_now", "savings", "gameya_done",
        "shop_done", "purpose_details", "has_account", "guarantees", "consent_bills", "family_status",
        "live_city_differs", "phone_years", "occupation", "sector", "work_city_differs"])
    return {
        **missing,
        "proofs": [OLD_PROOF] if app.get("has_income_proof") else [],
        "consent_wallet": app.get("consent_alt", False),
        **app,
    }


# ---------------------------------------------------------------- bank rules

def _annuity_factor(months: int) -> float:
    rate = ANNUAL_RATE / 12
    return (1 - (1 + rate) ** -months) / rate


def monthly_instalment(amount: float, months: int) -> float:
    return amount / _annuity_factor(months)


def monthly_costs(app: dict) -> dict[str, float] | None:
    """Monthly costs before the new loan, or None if the request never asked about them."""
    if app["living_costs"] is None:
        return None
    return {
        "الإيجار": app["rent"],
        "مصاريف المعيشة": app["living_costs"],
        "الأقساط الحالية": app["existing_instalments"],
        "الجمعيات الحالية": app["gameya_now"],
    }


def loan_terms(app: dict, amount: int, months: int) -> dict:
    """Instalment, cap and monthly budget for one amount and term.

    Gam'eya payments count in the budget but not in the cap, which covers credit instalments.
    `remaining` and `fits_budget` are None when the customer's costs are unknown.
    """
    instalment = monthly_instalment(amount, months)
    ratio = (instalment + app["existing_instalments"]) / app["income"]
    costs = monthly_costs(app)
    remaining = None if costs is None else app["income"] - sum(costs.values()) - instalment
    return {
        "amount": amount,
        "months": months,
        "instalment": round(instalment, 2),
        "total": round(instalment * months, 2),
        "ratio": round(ratio, 4),
        "affordable": ratio <= INSTALMENT_CAP,
        "remaining": None if remaining is None else round(remaining, 2),
        "fits_budget": None if remaining is None else remaining >= MIN_LEFT_SHARE * app["income"],
    }


def _fits(terms: dict) -> bool:
    """Within the cap, and not known to break the monthly budget."""
    return terms["affordable"] and terms["fits_budget"] is not False


def _age_ok(app: dict, months: int) -> bool:
    return app["age"] + months / 12 <= MAX_AGE_AT_END


def alternative_offers(app: dict) -> list[dict]:
    """Up to two loans that fit: the same amount for longer, or a smaller amount for the same term."""
    offers = []
    for months in TERMS:
        if months > app["months"] and _age_ok(app, months):
            terms = loan_terms(app, app["amount"], months)
            if _fits(terms):
                offers.append({"label": "نفس المبلغ على مدة أطول", **terms})
                break

    room = INSTALMENT_CAP * app["income"] - app["existing_instalments"]
    costs = monthly_costs(app)
    if costs is not None:
        room = min(room, (1 - MIN_LEFT_SHARE) * app["income"] - sum(costs.values()))
    amount = int(room * _annuity_factor(app["months"]) // AMOUNT_STEP * AMOUNT_STEP) if room > 0 else 0
    if MIN_LOAN <= amount < app["amount"]:
        offers.append({"label": "مبلغ أصغر على نفس المدة", **loan_terms(app, amount, app["months"])})
    return offers


def has_income_proof(app: dict) -> bool:
    return any(proof not in PROOFS_OF_ACTIVITY_ONLY for proof in app["proofs"])


def bank_checks(app: dict, terms: dict) -> list[dict]:
    """The bank's rules, each with a pass or fail. An unknown answer never counts as a pass."""
    if terms["remaining"] is None:
        budget = "العميل ماتسألش عن مصاريفه (طلب قديم)"
    elif terms["remaining"] < 0:
        budget = f"المصاريف والقسط أعلى من الدخل بـ {money(-terms['remaining'])} في الشهر"
    else:
        budget = (f"هيتبقى {money(terms['remaining'])} في الشهر، وحد التجربة "
                  f"{money(MIN_LEFT_SHARE * app['income'])} ({MIN_LEFT_SHARE:.0%} من الدخل)")

    if has_income_proof(app):
        proof = "العميل قال إنه يقدر يقدم: " + "، ".join(PROOF_TEXTS[p] for p in app["proofs"])
    elif app["proofs"]:
        proof = "المستندات اللي معاه بتثبت النشاط، مش الدخل"
    else:
        proof = "العميل قال إنه مش معاه"

    return [
        {"key": "cap", "name": "القسط بالنسبة للدخل", "ok": terms["affordable"],
         "detail": f"كل الأقساط {terms['ratio']:.0%} من الدخل، والحد {INSTALMENT_CAP:.0%}"},
        {"key": "budget", "name": "المتبقي من الدخل بعد المصاريف", "ok": terms["fits_budget"] is True,
         "detail": budget},
        {"key": "age", "name": "السن عند نهاية القرض", "ok": _age_ok(app, app["months"]),
         "detail": f"{app['age'] + app['months'] / 12:g} سنة، وحد التجربة {MAX_AGE_AT_END}"},
        {"key": "proof", "name": "إثبات الدخل", "ok": has_income_proof(app), "detail": proof},
    ]


# ---------------------------------------------------------------- information for the officer

def insights(app: dict, bills: dict | None) -> dict[str, list[str]]:
    """Facts to check with the customer, and facts that support the request. They are never scored."""
    check, support = [], []

    if app["income_channel"] in ("cash", "mixed") and not has_income_proof(app):
        check.append("الدخل كله أو جزء منه ممكن يكون كاش، ومفيش مستند يثبته.")
    if app["extra_income"]:
        check.append(f"بيقول إن عنده دخل إضافي {money(app['extra_income'])} في الشهر. "
                     "مش محسوب في الميزانية لحد ما يتأكد.")
    if app["contract"] in ("temporary", "none"):
        check.append(f"عقد الشغل: {CONTRACTS[app['contract']]}.")
    if app["savings"] == "none":
        check.append("مفيش مدخرات يعتمد عليها لو الدخل وقف.")
    if app["living_costs"] == 0:
        check.append("كاتب إن مصاريف المعيشة صفر. اسأله مين بيصرف على البيت.")
    elif app["living_costs"] and bills and (bills["average"] or 0) > app["living_costs"]:
        check.append(f"متوسط الفواتير {money(bills['average'])} في الشهر (محاكاة)، "
                     f"وده أعلى من مصاريف المعيشة اللي كاتبها ({money(app['living_costs'])}).")
    if bills and bills["months"] >= MIN_BILL_MONTHS:
        paid = f"دفع {bills['on_time']} من {bills['total']} فاتورة في ميعادها (محاكاة)."
        share = bills["on_time"] / bills["total"]
        if share >= GOOD_BILLS_FROM:
            support.append(paid)
        elif share < BAD_BILLS_BELOW:
            check.append(paid)
    if bills and bills["unpaid"]:
        check.append(f"عدد الفواتير اللي ميعادها عدى ولسه ماتدفعتش: {bills['unpaid']} (محاكاة).")
    if bills and 0 < bills["months"] < MIN_BILL_MONTHS:
        check.append(f"سجل الفواتير أقل من {MIN_BILL_MONTHS} شهور، فمش كفاية نعرف منه العميل ملتزم ولا لأ (محاكاة).")
    for service in bills["services"] if bills else []:
        if service["status"] == "not_matched":
            check.append(f"رقم حساب {service['name']} مش مطابق (محاكاة). ممكن يكون الرقم غلط، أو العداد باسم "
                         "الأب أو صاحب الشقة. ده مش بيقلل التقييم.")
    if app["gameya_done"] and not app["gameya_proof"]:
        check.append("بيقول إنه خلّص جمعية، ومش معاه إثبات.")
    if app["shop_done"] and not app["shop_proof"]:
        check.append("بيقول إنه خلّص أقساط مع محل، ومش معاه إيصالات.")
    if app["has_account"]:
        check.append("بيقول إن عنده حساب في البنك. راجع حركة الحساب من سيستم البنك.")

    instalment = monthly_instalment(app["amount"], app["months"])
    if app["gameya_done"] and app["gameya_proof"]:
        early = " قبض في الأول وكمّل دفع، وده قريب من سداد قرض." if app["gameya_turn"] == "early" else ""
        support.append(f"بيقول إنه خلّص جمعية {money(app['gameya_monthly'])} في الشهر "
                       f"({app['gameya_monthly'] / instalment:.0%} من القسط المطلوب)، ومعاه إثبات.{early}")
    if app["shop_done"] and app["shop_proof"]:
        support.append(f"بيقول إنه خلّص أقساط مع محل، {money(app['shop_monthly'])} في الشهر "
                       f"({app['shop_monthly'] / instalment:.0%} من القسط المطلوب)، ومعاه إيصالات.")
    if app["savings"] == "over_3m":
        support.append("بيقول إن مدخراته تكفيه أكتر من 3 شهور.")
    support.extend(f"مستعد يقدّم: {GUARANTEES[g]}." for g in app["guarantees"] or [])
    return {"check": check, "support": support}


def documents_to_ask(app: dict) -> list[str]:
    """What the customer should bring so the bank can verify the request."""
    documents = [PROOF_TEXTS[proof] for proof in app["proofs"]]
    if not has_income_proof(app):
        documents.insert(0, "إثبات دخل")
    if app["gameya_done"] and app["gameya_proof"]:
        documents.append("إثبات الجمعية")
    if app["shop_done"] and app["shop_proof"]:
        documents.append("إيصالات أقساط المحل")
    return documents


def describe(app: dict) -> list[dict]:
    """The application as labelled sections for the bank page. Unknown answers are left out."""
    app = with_defaults(app)

    def amount(key: str) -> str | None:
        return None if app[key] is None else money(app[key])

    def finished(done: str, monthly: str, proof: str, extra: str = "") -> str | None:
        if app[done] is None:
            return None
        if not app[done]:
            return "مفيش"
        return f"{money(app[monthly])} في الشهر{extra}، {'ومعاه إثبات' if app[proof] else 'ومش معاه إثبات'}"

    bills = None
    if app["consent_bills"] is not None:
        # Only the end of each account number is shown: the officer does not need the rest.
        bills = "وافق: " + "، ".join(
            f"{SERVICES[s]} (آخره {number[-3:]})" for s, number in app["bill_accounts"].items()
        ) if app["consent_bills"] else "ماوافقش"
    cities = {None: None, False: "في نفس المدينة", True: "في مدينة تانية"}
    occupation = OCCUPATIONS.get(app["occupation"])
    if occupation is None and app["work_city_differs"] is not None:
        occupation = OTHER  # asked, but the customer's occupation was not in the list
    turn = f"، وقبض {GAMEYA_TURNS[app['gameya_turn']]}" if app["gameya_done"] else ""
    has_account = {True: "أيوه", False: "لأ", None: None}[app["has_account"]]

    sections = {
        "بيانات شخصية": [
            ("الاسم", app["name"]),
            ("السن", f"{app['age']} سنة"),
            ("التعليم", EDUCATION.get(app["education"])),
            ("الحالة الاجتماعية", FAMILY_STATUS.get(app["family_status"])),
            ("بيصرف على", None if app["dependents"] is None
             else f"{app['dependents']} غير نفسه" if app["dependents"] else "نفسه بس"),
            ("السكن", HOUSING[app["housing"]]),
            ("ساكن هنا بقاله", ADDRESS_TIME.get(app["address_time"])),
            ("مدينة عنوانه الدائم مقارنة بسكنه", cities[app["live_city_differs"]]),
            ("سنين بنفس رقم الموبايل", None if app["phone_years"] is None else f"{app['phone_years']:g}"),
            ("نفس رقم الموبايل بقاله", PHONE_TIME.get(app.get("phone_time"))),
            ("المحافظة (مش محسوبة في التجربة)", app["governorate"]),
        ],
        "الشغل والدخل": [
            ("الشغل", JOBS[app["job"]]),
            ("سنين الشغل", None if app["job"] in JOBS_WITHOUT_TENURE else f"{app['years_employed']:g}"),
            ("المهنة", occupation),
            ("المجال", SECTORS.get(app["sector"])),
            ("مدينة شغله مقارنة بعنوانه الدائم", cities[app["work_city_differs"]]),
            ("العقد", CONTRACTS.get(app["contract"])),
            ("حجم الشركة", EMPLOYER_SIZES.get(app["employer_size"])),
            ("صافي الدخل", amount("income")),
            ("بيستلم الدخل", INCOME_CHANNELS.get(app["income_channel"])),
            ("دخل إضافي (مش محسوب)", amount("extra_income")),
            ("مستندات يقدر يقدمها", "، ".join(PROOF_TEXTS[p] for p in app["proofs"]) or "مفيش"),
        ],
        "المصاريف والالتزامات": [
            ("الإيجار", amount("rent")),
            ("مصاريف المعيشة", amount("living_costs")),
            ("أقساط حالية", amount("existing_instalments")),
            ("جمعيات حالية", amount("gameya_now")),
            ("مدخراته تكفي", SAVINGS.get(app["savings"])),
        ],
        "تاريخ الدفع برا البنوك": [
            ("جمعية خلّصها", finished("gameya_done", "gameya_monthly", "gameya_proof", turn)),
            ("أقساط خلّصها مع محل", finished("shop_done", "shop_monthly", "shop_proof")),
            ("سجل الفواتير", bills),
            ("فواتير في ميعادها (كلام العميل)",
             f"{app['bills_on_time']} من 12 شهر" if "bills_on_time" in app else None),
            ("استخدام المحفظة (كلام العميل)",
             f"{app['wallet_months']} شهر" if app["consent_wallet"] else "ماوافقش"),
        ],
        "القرض": [
            ("المطلوب", f"{money(app['amount'])} على {app['months']} شهر"),
            ("الغرض", PURPOSES[app["purpose"]]),
            ("تفاصيل الغرض", app["purpose_details"] or None),
            ("عنده حساب في البنك", has_account),
            ("ضمانات ممكنة", None if app["guarantees"] is None
             else "، ".join(GUARANTEES[g] for g in app["guarantees"]) or "مفيش"),
        ],
    }
    return [
        {"title": title, "items": [{"label": label, "value": value} for label, value in items if value is not None]}
        for title, items in sections.items()
    ]


# ---------------------------------------------------------------- assessment

def assess(app: dict, risk: dict, bills: dict | None = None) -> dict:
    """Combine the model's risk with the bank rules into a recommendation for the officer.

    `risk` comes from risk.assess_risk(). Without a risk level, the platform never recommends approval.
    The model alone never recommends declining (PLAN.md decision 10): a high result needs an employee's
    review. Declining is recommended only when the loan breaks the cap or budget and no offer fits.
    `bills` is the simulated bill summary from demo_bills.lookup(), or None without consent. It only
    adds information for the officer.
    """
    app = with_defaults(app)
    level = risk["level"]
    terms = loan_terms(app, app["amount"], app["months"])
    checks = bank_checks(app, terms)
    offers = [] if _fits(terms) else alternative_offers(app)

    if not _fits(terms) and not offers:
        recommendation = "decline"
    elif level == "low" and all(check["ok"] for check in checks):
        recommendation = "approve"
    else:
        recommendation = "review"

    costs = monthly_costs(app)
    return {
        "risk": risk,
        "terms": terms,
        "checks": checks,
        "offers": offers,
        "recommendation": recommendation,
        # True when the offers fix the only problem, so sending one needs no extra justification.
        "offer_is_enough": bool(offers) and level == "low" and costs is not None
        and all(check["ok"] for check in checks if check["key"] in ("age", "proof")),
        "budget": None if costs is None else {
            "income": app["income"],
            "costs": [{"label": label, "amount": value} for label, value in costs.items()],
            "instalment": terms["instalment"],
            "left": terms["remaining"],
        },
        "insights": insights(app, bills),
        "documents": documents_to_ask(app),
        "bills": bills,
    }
