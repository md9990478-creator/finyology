"""Export the platform's results as JSON for the Arabic demo website (src/app/web).

Usage: python -m src.app.export [--data data/synthetic]
Writes src/app/web/data/*.json (git-ignored: it is generated synthetic data). Then run python -m src.app.serve.

The website shows only what the platform itself computes: checks, links, scores, the weekly plans and the
simulated auditors' decisions. It never reads the truth table. Every screen says the data is synthetic.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from src.agentwatch import audit
from src.agentwatch.agents import agent_scores
from src.agentwatch.checks import CHECKS
from src.agentwatch.data import DOC_DEADLINE, as_of_date, file_frame, load, mask_id, working_days
from src.agentwatch.egypt import GOVERNORATES
from src.agentwatch.links import link_groups
from src.agentwatch.schema import REQUIRED_DOCS
from src.agentwatch.score import alerts, file_scores, strongest_first
from src.config import REPORTS_DIR, SEED, SYNTHETIC_DIR

WEB = Path(__file__).resolve().parent / "web"
CIRCULAR = Path(__file__).resolve().parents[2] / "docs" / "research" / "2026-11-03-cbe-banking-agents-circular-ar.txt"

GOV_AR = {"Cairo": "القاهرة", "Alexandria": "الإسكندرية", "Port Said": "بورسعيد", "Suez": "السويس", "Damietta": "دمياط",
          "Dakahlia": "الدقهلية", "Sharqia": "الشرقية", "Qalyubia": "القليوبية", "Kafr El Sheikh": "كفر الشيخ",
          "Gharbia": "الغربية", "Menoufia": "المنوفية", "Beheira": "البحيرة", "Ismailia": "الإسماعيلية", "Giza": "الجيزة",
          "Beni Suef": "بني سويف", "Fayoum": "الفيوم", "Minya": "المنيا", "Assiut": "أسيوط", "Sohag": "سوهاج", "Qena": "قنا",
          "Aswan": "أسوان", "Luxor": "الأقصر", "Red Sea": "البحر الأحمر", "New Valley": "الوادي الجديد", "Matrouh": "مطروح",
          "North Sinai": "شمال سيناء", "South Sinai": "جنوب سيناء"}
# Tile map: (column from west, row from north). A rough layout of Egypt, not a map.
TILES = {"Alexandria": (2, 1), "Kafr El Sheikh": (3, 1), "Dakahlia": (4, 1), "Damietta": (5, 1), "Port Said": (6, 1),
         "Matrouh": (1, 2), "Beheira": (2, 2), "Gharbia": (3, 2), "Sharqia": (4, 2), "Ismailia": (5, 2), "North Sinai": (7, 2),
         "Menoufia": (3, 3), "Qalyubia": (4, 3), "Suez": (5, 3), "South Sinai": (6, 3), "Giza": (3, 4), "Cairo": (4, 4),
         "Fayoum": (2, 5), "Beni Suef": (3, 5), "Minya": (3, 6), "New Valley": (1, 7), "Assiut": (3, 7), "Red Sea": (5, 7),
         "Sohag": (3, 8), "Qena": (4, 8), "Luxor": (4, 9), "Aswan": (4, 10)}
TYPE_AR = {"post_office": "مكتب بريد", "payment_outlet": "منفذ مدفوعات", "mobile_shop": "متجر هواتف"}
AREA_AR = {"urban": "حضر", "rural": "ريف"}
PRODUCT_AR = {"inclusion_account": "حساب الشمول المالي", "wallet": "محفظة إلكترونية", "card_delivery": "تسليم بطاقة",
              "standard_account": "حساب مصرفي", "loan_application": "طلب تمويل"}
GENDER_AR = {"M": "ذكر", "F": "أنثى"}
DETAIL_AR = {"national ID": "الرقم القومي", "birth date": "تاريخ الميلاد", "gender": "النوع", "phone": "الهاتف",
             "family name": "اسم العائلة", "address": "العنوان"}
DOC_AR = {"national_id_copy": "صورة بطاقة الرقم القومي", "address_proof": "إثبات العنوان", "income_proof": "إثبات الدخل"}
DAY_AR = {"Sun": "الأحد", "Mon": "الاثنين", "Tue": "الثلاثاء", "Wed": "الأربعاء", "Thu": "الخميس", "Fri": "الجمعة", "Sat": "السبت"}
ROUTE_AR = {"agent_in_person": "تحقق حضوري لدى الوكيل", "haweya_at_agent": "تحقق رقمي (هوية) لدى الوكيل",
            "referred_from_haweya": "محال من التحقق الرقمي"}
RESULT_AR = {"": "لم تصل نتيجة", "verified": "تم التحقق", "failed": "لم يتم التحقق"}
COMPLAINT_AR = {"wrong_fees": "رسوم غير صحيحة", "poor_service": "سوء الخدمة", "account_not_requested": "حساب لم يطلبه العميل",
                "data_misuse": "إساءة استخدام البيانات"}
FRAUD_SOURCE_AR = {"internal_investigation": "تحقيق داخلي", "police_request": "طلب من جهة إنفاذ القانون", "customer_report": "بلاغ عميل"}
OUTCOME_AR = {"no_problem": "لا توجد مشكلة", "defect_escalated": "عيب في الملف", "fraud_suspected": "اشتباه احتيال"}
ROUTE_PLAN_AR = {"ranked": "مرتّبة بالأدلة", "coverage": "تغطية منفذ", "random": "عشوائية", "spare": "خانة إضافية"}
WHY_AR = {"rate above peers": "نسبة التنبيهات أعلى من المماثلين", "repeated violation": "مخالفة متكررة (بند 7-11)",
          "rate above peers; repeated violation": "أعلى من المماثلين، ومخالفة متكررة (بند 7-11)"}
AGE_BANDS = [(18, 24), (25, 34), (35, 49), (50, 64), (65, 120)]

# Clauses quoted in the website. The text is the official circular's, with the punctuation that PDF extraction
# reversed put back; quote_checks() makes sure every quote's words appear in the source in the same order.
CLAUSES = {
    "4-1": ("الأنشطة المسموح بها", "التعرف على العملاء والتحقق من هوياتهم، وكذا تحديث البيانات والمعلومات والمستندات"),
    "6-2-4": ("التعامل مع صاحب الحساب", "يقتصر التعامل مع الوكلاء المصرفيين على العميل صاحب الحساب وليس من خلال وكيل أو"),
    "7-3": ("إجراءات التعرف على العملاء", "التأكد من التزام الوكيل المصرفي بتطبيق إجراءات التعرف على العملاء والتحقق من هوياتهم وإجراءات"),
    "7-4": ("الخدمات المسموح بها لكل وكيل", "يتعين على البنك تحديد الخدمات التي يمكن أن يقدمها كل وكيل وفقا لدراسة معدة في هذا الشأن شاملة"),
    "7-7": ("مراقبة الوكلاء", "مراقبة جميع الوكلاء لضمان تقييم ومعالجة المخاطر النظامية، مثل التطبيق غير الصحيح للخدمات أو"),
    "7-8": ("مسؤولية البنك", "تقع المسئولية النهائية الكاملة عن الاستعانة بالوكيل المصرفي على عاتق البنك، ويكون البنك صاحب عقد"),
    "7-10": ("التفتيش السنوي", "إدراج التفتيش على الوكلاء المصرفيين ضمن خطة التفتيش الداخلي السنوية للبنك."),
    "7-11": ("التحقق الدوري من الالتزام", "وضع إجراءات مناسبة للتحقق بشكل دوري من التزام الوكيل المصرفي بكافة مسئولياته المنصوص"),
    "10-11": ("حفظ الوثائق ونقلها إلى البنك", "على أن يقوم الوكيل بحفظ تلك الوثائق بشكل آمن حتى تمام نقلها إلى البنك بحد أقصى 30 يوم عمل."),
    "10-16": ("أيام وساعات العمل", "تحديد أيام وساعات العمل التي يتم فيها تقديم خدمات الوكالة المصرفية."),
    "10-20": ("التواجد الفعلي للعميل", "لا يجوز للوكيل إجراء المعاملات نيابة عن العميل دون التواجد الفعلي للعميل والتحقق من هويته والاطلاع على مستند تحقيق الشخصية الساري."),
    "9": ("إعداد التقارير", "يجب على كل بنك تقديم تقرير ربع سنوي لقطاع الشمول المالي بالبنك المركزي، على أن يتضمن التقرير ما يلي كحد أدني:"),
}
REPORT_ITEMS = {  # clause 9's minimum contents, in the circular's words
    "9-1": "العدد الإجمالي للوكلاء المتعاقد معهم وتوزيعهم الجغرافي.",
    "9-2": "عدد المعاملات التي نفذها كل وكيل على حده وفقا لنوع المنتج أو الخدمة، التوزيع الجغرافي، النوع (ذكر أو انثى)، الشرائح العمرية.",
    "9-3": "إجمالي عدد الشكاوى وموقف التعامل معها",
    "9-4": "عدد منافذ الوكيل التي تعمل متضمنة عناوينها وأرقام هواتفها.",
    "9-5": "عدد منافذ الوكيل التي تم إغلاقها متضمنة عناوينها.",
    "9-6": "عدد الأيام التي لم يستطع الوكيل تقديم الخدمة فيها ومتوسط مدة توقف أنظمة العمل الإلكترونية (إن وجدت).",
    "9-7": "عدد وحجم عمليات الاحتيال أو النصب أو السرقة أو اختراق البيانات التي حدثت في أي منفذ للوكيل (إن وجد) والإجراءات التي تم اتخاذها في هذا الشأن.",
}


def _letters(text: str) -> str:
    return re.sub(r"[^\u0621-\u064A0-9]", "", text)


def quote_checks() -> None:
    """Every quoted clause must appear, letter for letter, in the official text."""
    source = _letters(CIRCULAR.read_text(encoding="utf-8"))
    for number, (_, text) in list(CLAUSES.items()) + [(k, (None, v)) for k, v in REPORT_ITEMS.items()]:
        assert _letters(text) in source, f"clause {number} is not quoted exactly"


def ar_detail(check: str, detail: str) -> str:
    """The check's English detail, in Arabic."""
    m = None
    if check == "outside_hours" and (m := re.match(r"(\w+) (\d\d:\d\d); contract (.+) (\d\d:\d\d)-(\d\d:\d\d)", detail)):
        days = "، ".join(DAY_AR[d.strip()] for d in m[3].split(","))
        return f"قُدِّم يوم {DAY_AR[m[1]]} الساعة {m[2]}. أيام العقد: {days}، من {m[4]} إلى {m[5]}."
    if check == "product_not_allowed" and (m := re.match(r"(\w+); allowed: (.+)", detail)):
        allowed = "، ".join(PRODUCT_AR[p.strip()] for p in m[2].split(","))
        return f"الخدمة: {PRODUCT_AR[m[1]]}. المسموح لهذا الوكيل: {allowed}."
    if check == "proxy":
        return "قدّم الملفَ شخصٌ آخر بتوكيل، ولم يحضر صاحب الحساب."
    if check == "id_mismatch" and (m := re.match(r"ID says (\S+), (\S); file says (\S+), (\S)", detail)):
        g = {"M": "ذكر", "F": "أنثى", "?": "غير معروف"}
        return f"الرقم القومي يشير إلى ميلاد {m[1]} ({g[m[2]]})، والملف يسجّل {m[3]} ({g[m[4]]})."
    if check == "id_mismatch" and (m := re.search(r"it has (\d+)", detail)):
        return f"الرقم القومي في الملف ليس 14 رقمًا، بل {m[1]}."
    if check == "details_missing":
        return "ناقص أو غير مقروء: " + "، ".join(DETAIL_AR[d] for d in detail.split(": ")[1].split(", ")) + "."
    if check == "identity_not_verified" and (m := re.match(r"identity check result: (.+); route: (.+)", detail)):
        result = "لم تصل نتيجة التحقق إلى البنك" if m[1] == "missing" else f"نتيجة التحقق من الهوية: {RESULT_AR.get(m[1], m[1])}"
        return f"{result}. طريقة التحقق: {ROUTE_AR.get(m[2], 'غير معروفة')}."
    if check in ("document_overdue", "document_late"):
        parts = []
        for part in detail.split("; "):
            if m := re.match(r"(\w+) not received after (\d+) working days", part):
                parts.append(f"{DOC_AR[m[1]]}: لم تصل بعد {count_ar(int(m[2]), WORKDAYS_W)}")
            elif m := re.match(r"(\w+) received after (\d+) working days", part):
                parts.append(f"{DOC_AR[m[1]]}: وصلت بعد {count_ar(int(m[2]), WORKDAYS_W)}")
        return "؛ ".join(parts) + f". الحد الأقصى {DOC_DEADLINE} يوم عمل."
    if check == "shared_phone" and (m := re.match(r"(\S+) is on (\d+) files of (\d+) families at (\d+) agent", detail)):
        agents = "وكيل واحد" if m[4] == "1" else count_ar(int(m[4]), AGENTS_W)
        return f"رقم الهاتف المنتهي بـ{m[1][-4:]} على {count_ar(int(m[2]), FILES_W)} لـ{count_ar(int(m[3]), FAMILIES_W)} مختلفة، لدى {agents}."
    if check == "shared_phone_agents" and (m := re.match(r"(\S+) at (\d+) agents", detail)):
        return f"الرقم المنتهي بـ{m[1][-4:]} ظاهر لدى {count_ar(int(m[2]), AGENTS_W)}."
    if check == "duplicate_id" and (m := re.search(r"of (\d+) customers", detail)):
        return f"الرقم القومي نفسه على ملفات {m[1]} عملاء مختلفين."
    if check.startswith("fraud_link") and (m := re.match(r"(.+) matches account (\S+), confirmed as fraud (\d+) days", detail)):
        field = {"phone": "رقم الهاتف", "national": "الرقم القومي", "address": "العنوان"}[m[1].split()[0]]
        when = "في يوم تقديم هذا الملف" if m[3] == "0" else f"قبل {count_ar(int(m[3]), DAYS_W)} من تقديم هذا الملف"
        return f"{field} يطابق الحساب {m[2]} الذي ثبت احتياله {when}."
    return detail


def count_ar(n: int, forms: tuple[str, str, str, str]) -> str:
    """An Arabic counted noun: 1, 2, 3-10, 11-99, then by the last two digits."""
    if n == 2:
        return forms[1]
    k = n % 100
    noun = forms[0] if n == 1 or (n >= 100 and k <= 2) else forms[2] if 3 <= k <= 10 else forms[3]
    return f"{n} {noun}"


DAYS_W = ("يوم", "يومان", "أيام", "يومًا")
WORKDAYS_W = ("يوم عمل", "يوما عمل", "أيام عمل", "يوم عمل")
FILES_W = ("ملف", "ملفان", "ملفات", "ملفًا")
FAMILIES_W = ("عائلة", "عائلتان", "عائلات", "عائلة")
AGENTS_W = ("وكيل", "وكيلان", "وكلاء", "وكيلًا")


def age_band(age: float) -> str:
    for a, b in AGE_BANDS:
        if a <= age <= b:
            return f"{a}-{b}" if b < 120 else f"{a}+"
    return "غير معروف"


def link_graphs(tables: dict[str, pd.DataFrame], files: pd.DataFrame, groups: pd.DataFrame, scores: pd.DataFrame) -> list[dict]:
    """Each link group as a graph: its files, the phones, addresses and IDs they share, and fraud accounts."""
    link_rows = []
    gf = files.set_index("file_id")
    for g, members in groups.groupby("group"):
        ids = list(members["file_id"])
        sub = gf.loc[ids]
        nodes = [{"id": i, "kind": "file", "agent": sub.loc[i, "agent_id"], "family": sub.loc[i, "family_name"],
                  "score": int(scores.loc[i, "score"])} for i in ids]
        edges = []
        for field, label in (("phone", "هاتف"), ("address_id", "عنوان"), ("national_id", "رقم قومي")):
            for value, rows in sub.groupby(field):
                if value and len(rows) > 1 and rows["family_name"].nunique() > 1:
                    node = f"{field}:{value}"
                    nodes.append({"id": node, "kind": field, "label": f"{label} …{str(value)[-4:]}"})
                    edges += [{"from": i, "to": node} for i in rows.index]
        fraud = tables["fraud_confirmed"]
        by_file = {n["id"]: n for n in nodes}
        for r in fraud[fraud["account_ref"].isin(ids)].itertuples():  # a file of the group later confirmed as fraud
            by_file[r.account_ref]["fraud"] = r.confirmed_at
        outside = fraud[~fraud["account_ref"].isin(ids)]
        for field in ("phone", "national_id", "address_id"):
            for r in outside[outside[field].isin(sub[field]) & (outside[field] != "")].itertuples():
                node = f"fraud:{r.account_ref}"
                if node not in {n["id"] for n in nodes}:
                    nodes.append({"id": node, "kind": "fraud", "label": f"حساب احتيال {r.account_ref}", "date": r.confirmed_at})
                edges += [{"from": i, "to": node} for i in sub.index[sub[field] == getattr(r, field)]]
        link_rows.append({"id": g, "files": len(ids), "families": int(members["group_families"].iloc[0]),
                          "agents": sorted(sub["agent_id"].unique().tolist()), "nodes": nodes, "edges": edges})
    return link_rows


def build(tables: dict[str, pd.DataFrame]) -> dict[str, object]:
    as_of = as_of_date(tables)
    files = file_frame(tables)
    files["gov"] = files["governorate"].map(lambda c: GOVERNORATES.get(c, ("other",))[0])
    files["age"] = ((files["when"] - pd.to_datetime(files["birth_date"])).dt.days // 365.25).fillna(0).astype(int)
    found = alerts(tables)
    scores = file_scores(tables, found).set_index("file_id")
    agents = agent_scores(tables, found)
    groups = link_groups(tables)
    reviews, _ = audit.simulate(tables, seed=SEED)
    advice = audit.advice(tables, reviews, as_of)
    first = files["when"].min().normalize()
    weeks = pd.date_range(first + pd.Timedelta(days=6), as_of, freq="7D")

    # Checks and clauses
    checks = [{"code": c.code, "clause": c.clause, "points": c.points, "title": c.title_ar, "known": c.known,
               "advice": advice.loc[c.code, "advice"], "reviewed": int(advice.loc[c.code, "reviewed_files"]),
               "confirmed": None if pd.isna(advice.loc[c.code, "confirmed_share"]) else round(float(advice.loc[c.code, "confirmed_share"]), 3),
               "weight": None if pd.isna(advice.loc[c.code, "model_weight"]) else round(float(advice.loc[c.code, "model_weight"]), 2)}
              for c in CHECKS.values()]
    clauses = {k: {"title": t, "text": x} for k, (t, x) in CLAUSES.items()}

    # Agents
    found_f = found.merge(files[["file_id", "agent_id", "when"]], on="file_id")
    per_check = found_f.groupby(["agent_id", "check"]).size()
    files["month"] = files["when"].dt.strftime("%Y-%m")
    flagged_ids = set(found.loc[found["check"] != "fraud_link_old", "file_id"])
    monthly = files.assign(flagged=files["file_id"].isin(flagged_ids)).groupby(["agent_id", "month"]).agg(
        files=("file_id", "size"), flagged=("flagged", "sum"))
    outlets = tables["outlets"].assign(gov=lambda d: d["governorate"].map(lambda c: GOVERNORATES[c][0]))
    agent_rows = []
    for a in agents.itertuples():
        mine = outlets[outlets["agent_id"] == a.agent_id]
        meta = tables["agents"].set_index("agent_id").loc[a.agent_id]
        checks_here = per_check.get(a.agent_id, pd.Series(dtype=int)).sort_values(ascending=False)
        agent_rows.append({
            "id": a.agent_id, "name": meta["agent_name"], "type": TYPE_AR[a.agent_type], "area": AREA_AR[a.area],
            "group": f"{TYPE_AR[a.agent_type]} · {AREA_AR[a.area]}", "peers": int(a.peers),
            "files": int(a.files), "flagged": int(a.flagged), "rate": round(a.rate, 4), "peerRate": round(a.peer_rate, 4),
            "estimate": round(a.estimate, 4), "low": round(a.low, 4), "high": round(a.high, 4),
            "probWorse": round(a.prob_worse, 4), "enough": bool(a.enough_files), "needsReview": bool(a.needs_review),
            "why": WHY_AR.get(a.why, ""), "checks": [{"code": c, "n": int(n)} for c, n in checks_here.items()],
            "repeated": re.findall(r"(\w+) \(\d+\)", a.repeated), "complaints": int(a.complaints),
            "laterFraud": int(a.later_fraud_accounts), "approved": meta["approval_date"], "contractEnd": meta["contract_end"],
            "allowed": [PRODUCT_AR[p] for p in meta["allowed_products"].split(";")],
            "outlets": [{"id": o.outlet_id, "gov": GOV_AR[o.gov], "area": AREA_AR[o.area_type], "mobile": o.is_mobile_unit == "true",
                         "days": [DAY_AR[d] for d in o.open_days.split(";")], "open": o.open_time, "close": o.close_time}
                        for o in mine.itertuples()],
            "monthly": [{"m": m, "files": int(r.files), "flagged": int(r.flagged)}
                        for m, r in monthly.loc[a.agent_id].iterrows()],
        })

    # Files shown in the website: flagged, reviewed, or in a link group
    keep = set(found["file_id"]) | set(reviews["file_id"]) | set(groups["file_id"])
    docs = tables["documents"]
    review_by_file = reviews.set_index("file_id")
    file_rows = {}
    for f in files[files["file_id"].isin(keep)].itertuples():
        due = pd.Timestamp(np.busday_offset(f.when.normalize().to_datetime64().astype("datetime64[D]"), DOC_DEADLINE,
                                            roll="forward", weekmask="Mon Tue Wed Thu Sun"))
        got = docs[docs["file_id"] == f.file_id].set_index("doc_type")["received_at"]
        doc_rows = []
        for d in REQUIRED_DOCS[f.product]:
            received = got.get(d, "")
            days = int(working_days([f.when], [received or as_of.strftime("%Y-%m-%d")])[0])
            status = "late" if received and days > DOC_DEADLINE else "ok" if received else (
                "overdue" if days > DOC_DEADLINE else "waiting")
            doc_rows.append({"type": DOC_AR[d], "received": received, "due": due.strftime("%Y-%m-%d"), "days": days, "status": status})
        mine = strongest_first(found[found["file_id"] == f.file_id])
        rv = review_by_file.loc[f.file_id] if f.file_id in review_by_file.index else None
        grp = groups.loc[groups["file_id"] == f.file_id, "group"]
        file_rows[f.file_id] = {
            "id": f.file_id, "agent": f.agent_id, "outlet": f.outlet_id, "when": f.when.strftime("%Y-%m-%d %H:%M"),
            "day": DAY_AR[f.when.strftime("%a")], "product": PRODUCT_AR[f.product], "customer": f.customer_id,
            "gender": GENDER_AR.get(f.gender, "النوع غير مسجَّل"), "age": int(f.age), "ageBand": age_band(f.age),
            "nid": mask_id(f.national_id), "phone": "…" + f.phone[-4:] if f.phone else "غير مسجَّل", "proxy": f.presented_by == "proxy",
            "route": ROUTE_AR.get(f.route, f.route), "result": RESULT_AR.get(f.result, f.result),
            "gov": GOV_AR[f.gov], "area": AREA_AR[f.area_type], "mobile": f.is_mobile_unit == "true",
            "hours": f"{'، '.join(DAY_AR[d] for d in f.open_days.split(';'))} · {f.open_time}–{f.close_time}",
            "score": int(scores.loc[f.file_id, "score"]), "docs": doc_rows,
            "alerts": [{"check": r.check, "points": int(r.points), "clause": r.clause, "title": r.title_ar,
                        "detail": ar_detail(r.check, r.detail)} for r in mine.itertuples()],
            "group": grp.iloc[0] if len(grp) else None,
            "review": None if rv is None else {"week": int(rv["week"]), "route": ROUTE_PLAN_AR[rv["route"]],
                                               "outcome": OUTCOME_AR[rv["outcome"]], "code": rv["outcome"]},
        }

    link_rows = link_graphs(tables, files, groups, scores)

    # Weekly plans and simulated decisions
    plans = []
    for wk, rows in reviews.groupby("week"):
        rows = rows.copy()
        rows["pts"] = rows["file_id"].map(scores["score"]).fillna(0).astype(int)
        plans.append({"week": int(wk), "end": str(rows["week_end"].iloc[0]), "files": int(rows["n_week_files"].iloc[0]),
                      "rows": [{"file": r.file_id, "agent": r.agent_id, "outlet": r.outlet_id, "route": r.route,
                                "routeAr": ROUTE_PLAN_AR[r.route], "points": int(r.pts),
                                "why": " | ".join(a["title"] for a in file_rows[r.file_id]["alerts"][:2]) or {
                                    "coverage": "منفذ لم يُراجَع منذ أربعة أسابيع", "random": "اختيار عشوائي لتقدير نسبة المشكلات",
                                    "spare": "خانة إضافية، اختيار عشوائي"}.get(r.route, ""),
                                "outcome": r.outcome, "outcomeAr": OUTCOME_AR[r.outcome]} for r in rows.itertuples()]})

    # Cases opened from the simulated decisions, each with its recheck: did the same violation come back in the
    # agent's later files? Document checks count only files whose 30-working-day deadline has passed.
    doc_cutoff = pd.Timestamp(np.busday_offset(as_of.to_datetime64().astype("datetime64[D]"), -DOC_DEADLINE,
                                               roll="backward", weekmask="Mon Tue Wed Thu Sun"))
    checks_by_file = found[found["check"] != "fraud_link_old"].groupby("file_id")["check"].agg(set)
    by_agent = {a: g.sort_values("when") for a, g in files[["file_id", "agent_id", "when"]].groupby("agent_id")}
    group_of = {r["id"]: r["group"] for r in agent_rows}
    is_doc = lambda code: code.startswith("document")
    per = found[["file_id", "check"]].drop_duplicates().merge(files[["file_id", "agent_id", "when"]], on="file_id")
    per = per[~per["check"].map(is_doc) | (per["when"] <= doc_cutoff)]
    hits_by = per.groupby(["agent_id", "check"]).size()
    files_all = files.groupby("agent_id").size()
    files_doc = files[files["when"] <= doc_cutoff].groupby("agent_id").size()

    def peer_rate(agent: str, code: str) -> float:
        """The share of similar agents' files with this violation (the agent itself left out)."""
        others = [a for a, g in group_of.items() if g == group_of[agent] and a != agent]
        base = files_doc if is_doc(code) else files_all
        n = sum(int(base.get(a, 0)) for a in others)
        return sum(int(hits_by.get((a, code), 0)) for a in others) / n if n else 0.0

    def recheck(agent: str, codes: set[str], after: pd.Timestamp) -> dict:
        """After a case was opened: is the same violation still clearly above similar agents' level?"""
        later = by_agent[agent][by_agent[agent]["when"] > after + pd.Timedelta(days=1)]
        rows = []
        for code in codes:
            pool = later[later["when"] <= doc_cutoff] if is_doc(code) else later
            hit = [f for f in pool["file_id"] if code in checks_by_file.get(f, set())]
            rows.append({"code": code, "after": int(len(pool)), "repeats": len(hit), "peer": peer_rate(agent, code), "hit": hit})
        ready = [r for r in rows if r["after"] >= 5]
        if not codes:
            return {"status": "none", "checks": []}
        if not ready:
            return {"status": "early", "checks": sorted(codes), "after": max((r["after"] for r in rows), default=0)}
        bad = [r for r in ready if r["repeats"] >= 2 and r["repeats"] / r["after"] > max(2 * r["peer"], r["peer"] + 0.01)]
        main = max(bad or ready, key=lambda r: (r["repeats"] / r["after"], CHECKS[r["code"]].points))
        return {"status": "recurring" if bad else "stopped", "checks": sorted(codes), "main": main["code"],
                "after": main["after"], "repeats": main["repeats"], "rate": round(main["repeats"] / main["after"], 4),
                "peer": round(main["peer"], 4), "examples": main["hit"][:6]}

    cases = []
    problems = reviews[reviews["outcome"] != "no_problem"].reset_index(drop=True)
    for i, r in problems.iterrows():
        week_end = pd.Timestamp(r["week_end"])
        alerts_here = file_rows[r["file_id"]]["alerts"]
        fraud = r["outcome"] == "fraud_suspected"
        action = "escalation" if fraud else ("correction" if any(a["check"].startswith("document") for a in alerts_here) else "coaching")
        rc = recheck(r["agent_id"], {a["check"] for a in alerts_here} - {"fraud_link_old"}, week_end)
        due = week_end + pd.Timedelta(days=28)
        age = (as_of - week_end).days
        if action == "escalation" or rc["status"] == "none":
            status = "closed" if age > 42 else ("second_review" if action == "escalation" and age > 14 else "open")
        else:  # closed only once the recheck date has passed and the violation stopped
            status = "closed" if rc["status"] == "stopped" and due <= as_of else "open"
        cases.append({"id": f"CASE-{i + 1:04d}", "file": r["file_id"], "agent": r["agent_id"], "outlet": r["outlet_id"],
                      "opened": week_end.strftime("%Y-%m-%d"), "outcome": r["outcome"], "outcomeAr": OUTCOME_AR[r["outcome"]],
                      "action": action, "status": status, "recheck": due.strftime("%Y-%m-%d"), "recheckResult": rc,
                      "simulated": True})

    # Each agent before and after its first follow-up action, for the violation its cases were most often about
    for row in agent_rows:
        mine = [c for c in cases if c["agent"] == row["id"] and c["recheckResult"]["checks"]]
        if not mine:
            continue
        first = pd.Timestamp(min(c["opened"] for c in mine))
        main = pd.Series([code for c in mine for code in c["recheckResult"]["checks"]]).value_counts().index[0]
        g = by_agent[row["id"]]
        g = g[g["when"] <= doc_cutoff] if is_doc(main) else g
        before, after = g[g["when"] <= first + pd.Timedelta(days=1)], g[g["when"] > first + pd.Timedelta(days=1)]
        share = lambda d: round(float(np.mean([main in checks_by_file.get(f, set()) for f in d["file_id"]])), 4) if len(d) else None
        row["afterAction"] = {"first": first.strftime("%Y-%m-%d"), "check": main, "before": share(before), "beforeFiles": int(len(before)),
                              "after": share(after), "afterFiles": int(len(after)), "peer": round(peer_rate(row["id"], main), 4),
                              "cases": len(mine)}

    # Quarterly report (clause 9), Q1 and Q2 2027
    quarters = []
    for q, (start, end) in {"الربع الأول 2027": ("2027-01-01", "2027-03-31"), "الربع الثاني 2027": ("2027-04-01", "2027-06-30")}.items():
        inq = files[(files["when"] >= start) & (files["when"] <= end + " 23:59")]
        comp = tables["complaints"][(tables["complaints"]["received_at"] >= start) & (tables["complaints"]["received_at"] <= end)]
        fraud_files = inq[inq["file_id"].isin(tables["fraud_confirmed"]["account_ref"])]
        rq = reviews[(pd.to_datetime(reviews["week_end"]) >= start) & (pd.to_datetime(reviews["week_end"]) <= end)]
        fq = found[found["file_id"].isin(inq["file_id"])]
        quarters.append({
            "name": q, "start": start, "end": end, "files": len(inq),
            "agents": int(inq["agent_id"].nunique()), "outlets": int(inq["outlet_id"].nunique()),
            "byGov": inq.groupby("gov").size().rename(index=GOV_AR).sort_values(ascending=False).to_dict(),
            "byProduct": inq.groupby("product").size().rename(index=PRODUCT_AR).sort_values(ascending=False).to_dict(),
            "byGender": inq.groupby("gender").size().rename(index={"M": "ذكور", "F": "إناث"}).to_dict(),
            "byAge": inq["age"].map(age_band).value_counts().sort_index().to_dict(),
            "byAgent": inq.groupby("agent_id").size().sort_values(ascending=False).to_dict(),
            "complaints": int(len(comp)), "complaintTypes": comp["category"].map(COMPLAINT_AR).value_counts().to_dict(),
            "fraud": int(len(fraud_files)), "fraudAgents": sorted(fraud_files["agent_id"].unique().tolist()),
            "alerts": fq.groupby("title_ar").size().sort_values(ascending=False).to_dict(),
            "reviews": int(len(rq)), "problemsFound": int((rq["outcome"] != "no_problem").sum()),
            "fraudSuspected": int((rq["outcome"] == "fraud_suspected").sum()),
        })

    # Governorates for the tile map
    need = set(agents.loc[agents["needs_review"], "agent_id"])
    by_gov = files.assign(flag=files["file_id"].isin(flagged_ids)).groupby("gov").agg(files=("file_id", "size"), flagged=("flag", "sum"))
    govs = []
    for name, (col, row) in TILES.items():
        o = outlets[outlets["gov"] == name]
        govs.append({"name": GOV_AR[name], "col": col, "row": row, "outlets": int(len(o)), "agents": int(o["agent_id"].nunique()),
                     "needReview": int(len(set(o["agent_id"]) & need)),
                     "files": int(by_gov["files"].get(name, 0)), "flagged": int(by_gov["flagged"].get(name, 0))})

    # Weekly series for the overview
    weekly = []
    for i, end in enumerate(weeks, 1):
        wf = files[(files["when"] > end - pd.Timedelta(days=7)) & (files["when"] < end + pd.Timedelta(days=1))]
        rv = reviews[reviews["week"] == i]
        weekly.append({"week": i, "end": end.strftime("%Y-%m-%d"), "files": int(len(wf)),
                       "flagged": int(wf["file_id"].isin(flagged_ids).sum()), "reviews": int(len(rv)),
                       "found": int((rv["outcome"] != "no_problem").sum())})

    # Audit trail: what the platform did, and the simulated decisions
    events = []
    for w in weekly:
        events.append({"at": w["end"] + " 18:00", "who": "المنصة", "kind": "rules", "text": f"تشغيل الفحوص والروابط على ملفات الأسبوع {w['week']} (إصدار القواعد 1.0)"})
        events.append({"at": w["end"] + " 18:05", "who": "المنصة", "kind": "plan", "text": f"إنشاء خطة المراجعة للأسبوع {w['week']}: 25 خانة"})
    for r in reviews.itertuples():
        events.append({"at": f"{r.week_end} 15:00", "who": "مراجِع (محاكاة)", "kind": "review",
                       "text": f"قرار مراجعة الملف {r.file_id}: {OUTCOME_AR[r.outcome]}", "file": r.file_id})
    events.sort(key=lambda e: e["at"], reverse=True)

    evaluation = {}
    methods = REPORTS_DIR / "tables" / "04_methods.csv"
    if methods.exists():
        m = pd.read_csv(methods, index_col=0)
        evaluation["methods"] = [{"method": k, "reviews": int(r["reviews"]), "found": int(r["problems_found"]),
                                  "perReview": round(float(r["problems per review"]), 3)} for k, r in m.iterrows()]
    ranking = REPORTS_DIR / "tables" / "04_model_ranking.csv"
    if ranking.exists():  # the phase 4 test behind decision 8: the points against a model ranking on its own
        names = {"late_documents": "مستندات متأخرة", "after_hours_bulk": "ملفات بالجملة خارج ساعات العقد",
                 "missing_after_referral": "مستندات ناقصة", "shared_phone_ring": "شبكة عملاء على هاتف واحد",
                 "id_mismatch": "رقم قومي غير مطابق", "service_not_allowed": "خدمة غير مسموحة", "cross_agent_spread": "شبكة عبر عدة وكلاء",
                 "proxy_used": "توكيل بدل صاحب الحساب", "fraud_linked": "صلة بحساب احتيال"}
        mr = pd.read_csv(ranking, index_col=0)
        evaluation["modelRanking"] = [{"scenario": names.get(k, k), "points": round(float(r.iloc[0]), 3), "model": round(float(r.iloc[1]), 3)}
                                      for k, r in mr.iterrows() if k in names]
    sens = REPORTS_DIR / "tables" / "04_business_value_sensitivity.csv"
    if sens.exists():
        evaluation["hoursSaved"] = pd.read_csv(sens).to_dict("records")

    sc = scores["score"]
    levels = {"clean": int((sc == 0).sum()), "low": int((sc == 1).sum()), "mid": int(sc.between(2, 3).sum()), "high": int((sc >= 4).sum())}
    meta = {"synthetic": True, "levels": levels, "dataDate": as_of.strftime("%Y-%m-%d"), "start": first.strftime("%Y-%m-%d"),
            "seed": SEED, "files": int(len(files)), "agents": int(len(agents)), "outlets": int(tables["outlets"].shape[0]),
            "alerts": int(len(found)), "flaggedFiles": int(found["file_id"].nunique()),
            "needReview": int(agents["needs_review"].sum()), "reviews": int(len(reviews)),
            "problemsFound": int((reviews["outcome"] != "no_problem").sum()), "linkGroups": len(link_rows),
            "slots": audit.SLOTS, "shares": audit.SHARES, "minutesPerReview": 20,
            "routes": ROUTE_PLAN_AR, "outcomes": OUTCOME_AR, "evaluation": evaluation}
    return {"meta": meta, "checks": checks, "clauses": clauses, "reportItems": REPORT_ITEMS, "agents": agent_rows,
            "files": file_rows, "links": link_rows, "plans": plans, "cases": cases, "quarters": quarters,
            "governorates": govs, "weekly": weekly, "events": events}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data", type=Path, default=SYNTHETIC_DIR)
    parser.add_argument("--out", type=Path, default=WEB / "data")
    args = parser.parse_args()
    quote_checks()
    out = build(load(args.data))
    args.out.mkdir(parents=True, exist_ok=True)
    # One JavaScript file, so the site also opens from disk without a server
    body = json.dumps(out, ensure_ascii=False, separators=(",", ":"), default=str)
    (args.out / "data.js").write_text("window.AW_DATA = " + body + ";\n", encoding="utf-8")
    print(f"wrote {args.out / 'data.js'} ({len(body) / 1e6:.1f} MB): {len(out['agents'])} agents, {len(out['files'])} files, "
          f"{len(out['links'])} link groups, {len(out['plans'])} weekly plans, {len(out['cases'])} cases")


if __name__ == "__main__":
    main()
