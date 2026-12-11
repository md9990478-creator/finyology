"""File checks: each one tied to a clause of the CBE circular of 3 November 2026 on banking agents.

A check never decides anything. It adds points and a reason to a file, so that an auditor knows what to look
at. The points are demo weights, to be agreed with the bank; they are not a regulatory scale.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.agentwatch import schema
from src.agentwatch.data import DOC_DEADLINE, as_of_date, file_frame, working_days


@dataclass(frozen=True)
class Check:
    code: str
    clause: str
    points: int
    title: str
    title_ar: str
    known: str  # when the bank can know it: "at submission" or "later" (document deadlines)


CHECKS: dict[str, Check] = {c.code: c for c in (
    Check("outside_hours", "10-16", 3, "Submitted outside the contract's days or hours",
          "قُدِّم الملف خارج أيام أو ساعات العمل المحددة في العقد", "at submission"),
    Check("product_not_allowed", "7-4", 3, "A product this agent is not allowed to handle",
          "خدمة غير مصرَّح للوكيل بتقديمها", "at submission"),
    Check("proxy", "6-2-4, 10-20", 4, "Presented by a proxy, not the account holder",
          "قُدِّم الملف بتوكيل، لا من صاحب الحساب نفسه", "at submission"),
    Check("id_mismatch", "4-1, 7-3", 3, "National ID digits do not match the birth date or gender in the file",
          "الرقم القومي لا يطابق تاريخ الميلاد أو النوع المسجَّلين", "at submission"),
    Check("details_missing", "4-1, 7-3", 2, "Customer details are missing or cannot be read",
          "بيانات أساسية للعميل ناقصة أو غير مقروءة", "at submission"),
    Check("identity_not_verified", "4-1, 7-3", 3, "The customer's identity was not verified",
          "لم يتم التحقق من هوية العميل", "at submission"),
    Check("document_overdue", "10-11, 7-3", 3, "A required document has not reached the bank after 30 working days",
          "مستند مطلوب لم يصل إلى البنك بعد 30 يوم عمل", "later"),
    Check("document_late", "10-11", 1, "A required document reached the bank after more than 30 working days",
          "مستند وصل إلى البنك بعد أكثر من 30 يوم عمل", "later"),
    Check("shared_phone", "7-3, 7-7", 4, "Customer phone also used by unrelated customers",
          "رقم هاتف العميل مستخدم لعملاء لا تربطهم صلة عائلية", "at submission"),
    Check("shared_phone_agents", "7-7", 1, "That shared phone appears at more than one agent",
          "رقم الهاتف نفسه ظاهر لدى أكثر من وكيل", "at submission"),
    Check("duplicate_id", "4-1, 7-3", 4, "The same national ID is on files of different customers",
          "الرقم القومي نفسه على ملفات عملاء مختلفين", "at submission"),
    Check("fraud_link_recent", "7-7", 4, "Phone, ID or address of an account confirmed as fraud in the last 180 days",
          "مرتبط بحساب ثبت احتياله خلال آخر 180 يومًا", "at submission"),
    Check("fraud_link_old", "7-7", 1, "Phone, ID or address of an account confirmed as fraud over 180 days earlier; "
          "the number may have been reassigned", "مرتبط بحساب ثبت احتياله قبل أكثر من 180 يومًا، وقد يكون الرقم أُعيد تخصيصه", "at submission"),
)}

ALERT_COLUMNS = ["file_id", "check", "detail"]


def _alerts(files: pd.DataFrame, mask: pd.Series, code: str, detail: pd.Series) -> pd.DataFrame:
    return pd.DataFrame({"file_id": files.loc[mask, "file_id"], "check": code, "detail": detail[mask]})


def contract_checks(files: pd.DataFrame) -> list[pd.DataFrame]:
    out = []
    # Contract days and hours (clause 10-16)
    minute = files["when"].dt.hour * 60 + files["when"].dt.minute
    to_min = lambda s: s.str[:2].astype(int) * 60 + s.str[3:].astype(int)
    day = files["when"].dt.day_of_week.map(dict(enumerate(schema.DAY_NAMES)))
    open_day = pd.Series([d in days.split(";") for d, days in zip(day, files["open_days"])], index=files.index)
    inside = open_day & (minute >= to_min(files["open_time"])) & (minute < to_min(files["close_time"]))
    detail = (day + " " + files["when"].dt.strftime("%H:%M") + "; contract " + files["open_days"].str.replace(";", ", ")
              + " " + files["open_time"] + "-" + files["close_time"])
    out.append(_alerts(files, ~inside, "outside_hours", detail))
    # Products the bank allows this agent (clause 7-4)
    allowed = pd.Series([p in a.split(";") for p, a in zip(files["product"], files["allowed_products"])], index=files.index)
    detail = files["product"] + "; allowed: " + files["allowed_products"].str.replace(";", ", ")
    out.append(_alerts(files, ~allowed, "product_not_allowed", detail))
    # Only the account holder, in person (clauses 6-2-4, 10-20)
    out.append(_alerts(files, files["presented_by"] == "proxy", "proxy", pd.Series("presented by a proxy", index=files.index)))
    return out


DETAILS = {"national_id": "national ID", "birth_date": "birth date", "gender": "gender", "phone": "phone",
           "family_name": "family name", "address_id": "address"}


def details_check(files: pd.DataFrame) -> pd.DataFrame:
    """Details the bank needs to know its customer that are empty, or that cannot be read (clauses 4-1, 7-3)."""
    empty = pd.DataFrame({label: files[col].eq("") for col, label in DETAILS.items()})
    detail = pd.Series("missing or unreadable: ", index=files.index) + [", ".join(empty.columns[row]) for row in empty.to_numpy()]
    return _alerts(files, empty.any(axis=1), "details_missing", detail)


def id_check(files: pd.DataFrame) -> pd.DataFrame:
    """Digits 1-7 give the century and birth date; digit 13 is odd for men and even for women.
    An empty ID, birth date or gender is left to details_check: there is nothing to compare."""
    nid = files["national_id"]
    century = nid.str[0].map({"2": "19", "3": "20"}).fillna("??")
    id_birth = century + nid.str[1:3] + "-" + nid.str[3:5] + "-" + nid.str[5:7]
    id_gender = pd.to_numeric(nid.str[12], errors="coerce").mod(2).map({1: "M", 0: "F"})
    ok = (nid == "") | (nid.str.fullmatch(r"\d{14}") & ((files["birth_date"] == "") | (id_birth == files["birth_date"]))
                        & ((files["gender"] == "") | (id_gender == files["gender"])))
    detail = ("ID says " + id_birth + ", " + id_gender.fillna("?") + "; file says " + files["birth_date"].replace("", "?") + ", "
              + files["gender"].replace("", "?"))
    detail = detail.where(nid.str.fullmatch(r"\d{14}"), "the national ID is not 14 digits; it has " + nid.str.len().astype(str))
    return _alerts(files, ~ok, "id_mismatch", detail)


def identity_check(files: pd.DataFrame) -> pd.DataFrame:
    """Any file without a "verified" identity check: it failed, or no result reached the bank (clauses 4-1, 7-3)."""
    result = files["result"].fillna("").replace("", "missing")
    detail = "identity check result: " + result + "; route: " + files["route"].fillna("").replace("", "unknown")
    return _alerts(files, result != "verified", "identity_not_verified", detail)


def document_checks(files: pd.DataFrame, documents: pd.DataFrame, as_of: pd.Timestamp) -> list[pd.DataFrame]:
    """Every document the file's product needs, against the 30-working-day deadline (clause 10-11)."""
    needed = pd.DataFrame([(f, d) for f, p in zip(files["file_id"], files["product"]) for d in schema.REQUIRED_DOCS[p]],
                          columns=["file_id", "doc_type"])
    docs = needed.merge(documents, on=["file_id", "doc_type"], how="left").fillna({"received_at": ""})
    docs = docs.merge(files[["file_id", "when"]], on="file_id")
    received = docs["received_at"] != ""
    end = docs["received_at"].where(received, as_of.strftime("%Y-%m-%d"))
    docs["days"] = working_days(docs["when"], end)
    overdue = ~received & (docs["days"] > DOC_DEADLINE)
    late = received & (docs["days"] > DOC_DEADLINE)
    docs["detail"] = docs["doc_type"] + (" not received after " + docs["days"].astype(str) + " working days").where(
        ~received, " received after " + docs["days"].astype(str) + " working days")
    out = []
    for code, mask in (("document_overdue", overdue), ("document_late", late)):
        hit = docs[mask].groupby("file_id")["detail"].agg("; ".join).reset_index()
        out.append(hit.assign(check=code)[ALERT_COLUMNS])
    return out


def file_checks(tables: dict[str, pd.DataFrame], as_of: pd.Timestamp | None = None) -> pd.DataFrame:
    """All checks on single files. Returns one row per file and failed check."""
    files = file_frame(tables)
    as_of = as_of if as_of is not None else as_of_date(tables)
    parts = contract_checks(files) + [id_check(files), details_check(files), identity_check(files)] + document_checks(files, tables["documents"], as_of)
    return pd.concat(parts, ignore_index=True)[ALERT_COLUMNS]
