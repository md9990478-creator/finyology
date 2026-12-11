"""Analyse a batch of agent files uploaded on the website, with the platform's own checks.

A batch is one table in the bank's "batch" template (docs/data-template/upload_batch.csv): one row per customer
file, with its identity check and the dates its documents reached the bank. The batch is checked together with the
bank's existing files, so phones shared across families, repeated national IDs and links to accounts confirmed as
fraud are found across both. The result is plain JSON for the website. Synthetic demonstration only.

Usage: python -m src.app.analyze data/samples/02_mixed.csv      prints a summary
"""

from __future__ import annotations

import io
import sys
from functools import lru_cache

import numpy as np
import pandas as pd

from src.agentwatch.agents import agent_scores
from src.agentwatch import clean
from src.agentwatch.checks import CHECKS
from src.agentwatch.data import DOC_DEADLINE, as_of_date, file_frame, load, mask_id, working_days
from src.agentwatch.links import link_groups
from src.agentwatch.schema import REQUIRED_DOCS
from src.agentwatch.score import alerts, file_scores, strongest_first
from src.app.export import AREA_AR, DAY_AR, DETAIL_AR, DOC_AR, GENDER_AR, GOV_AR, PRODUCT_AR, RESULT_AR, ROUTE_AR, TYPE_AR, ar_detail, link_graphs
from src.agentwatch.egypt import GOVERNORATES
from src.config import SYNTHETIC_DIR

FILE_COLUMNS = ["file_id", "agent_id", "outlet_id", "submitted_at", "product", "customer_id", "customer_name", "family_name",
                "national_id", "birth_date", "gender", "phone", "address_id", "presented_by"]
EXTRA_COLUMNS = ["verification_route", "verification_result", "national_id_copy_received", "address_proof_received",
                 "income_proof_received"]
BATCH_COLUMNS = FILE_COLUMNS + EXTRA_COLUMNS
# Arabic values a bank employee may type, mapped to the template's codes
SYNONYMS = {
    "product": {v: k for k, v in PRODUCT_AR.items()},
    "presented_by": {"صاحب الحساب": "account_holder", "توكيل": "proxy", "وكيل بتوكيل": "proxy"},
    "verification_route": {v: k for k, v in ROUTE_AR.items()},
    "verification_result": {"تم التحقق": "verified", "لم يتم التحقق": "failed", "verified": "verified", "failed": "failed"},
}
DATES = ("birth_date", "national_id_copy_received", "address_proof_received", "income_proof_received")
CODES = ("agent_id", "outlet_id")
DETAIL_COLUMNS = {"national_id": "national ID", "birth_date": "birth date", "gender": "gender", "phone": "phone",
                  "family_name": "family name", "address_id": "address"}
LEVELS = [("clean", "سليمة", 0, 0), ("low", "منخفضة", 1, 1), ("mid", "متوسطة", 2, 3), ("high", "عالية", 4, 99)]


@lru_cache(maxsize=1)
def bank() -> dict[str, pd.DataFrame]:
    """The bank's existing files (synthetic), loaded once."""
    return load(SYNTHETIC_DIR)


def read_csv(raw: bytes) -> pd.DataFrame:
    """A CSV as Excel saves it on a Windows computer in Egypt: UTF-8 or Arabic Windows text, split by ',', ';' or tabs."""
    try:
        content = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        content = raw.decode("cp1256")
    header = content.lstrip("\r\n").split("\n", 1)[0]
    return pd.read_csv(io.StringIO(content), dtype=str, keep_default_na=False, sep=max(",;\t", key=header.count))


def read_batch(raw: bytes, filename: str) -> pd.DataFrame:
    if filename.lower().endswith((".xlsx", ".xls")):
        df = pd.read_excel(io.BytesIO(raw), dtype=str).fillna("")
    else:
        df = read_csv(raw)
    df.columns = [clean.text(c).lower().replace(" ", "_") for c in df.columns]
    df = df.fillna("").apply(lambda col: col.map(clean.text))
    return df[(df != "").any(axis=1)].reset_index(drop=True)  # Excel often keeps empty rows at the end


def tidy(raw: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """The batch with every value in the template's form, and notes in Arabic on what was changed or is missing."""
    batch, notes = clean.clean(raw), []
    for col in CODES:
        batch[col] = raw[col].map(clean.code)
    for col in DATES[1:]:
        if col in raw:
            batch[col] = raw[col].map(clean.date)
    batch["submitted_at"] = raw["submitted_at"].map(lambda v: clean.date(v, with_time=True))
    dates = int(sum(((batch[c] != "") & (batch[c] != raw[c])).sum() for c in (*DATES, "submitted_at") if c in raw))
    if dates:
        notes.append(f"{dates} من التواريخ مكتوبة بصيغة أخرى، وقُرئت باليوم أولًا: 04/05/2027 تعني 4 مايو 2027.")
    phones = int(((batch["phone"] != "") & (batch["phone"] != raw["phone"])).sum())
    if phones:
        notes.append(f"{phones} من أرقام الهاتف كُتبت بصيغة مختلفة، ووُحِّدت قبل المقارنة.")
    for col, label in DETAIL_COLUMNS.items():
        n = int((batch[col] == "").sum())
        if n:
            notes.append(f"{DETAIL_AR[label]}: ناقص أو غير مقروء في {n} من الملفات. لا يُقارن الحقل الفارغ بملفات أخرى.")
    if "verification_result" not in raw:
        notes.append("لا يوجد عمود لنتيجة التحقق من الهوية (verification_result)، فلم يُفحص هذا البند.")
    return batch, notes


def missing_columns(raw: pd.DataFrame) -> list[str]:
    missing = [c for c in FILE_COLUMNS if c not in raw.columns]
    return [f"أعمدة ناقصة في الملف: {', '.join(missing)}. استخدم قالب «دفعة ملفات»."] if missing else []


def problems_in(batch: pd.DataFrame, raw: pd.DataFrame, base: dict[str, pd.DataFrame]) -> list[str]:
    """Everything that stops a batch from being checked, in plain Arabic."""
    out = []
    if batch.empty:
        return ["الملف لا يحتوي على أي صف."]
    if (batch["file_id"] == "").any():
        rows = [str(i + 2) for i in batch.index[batch["file_id"] == ""][:5]]
        return [f"رقم الملف (file_id) فارغ في الصفوف: {', '.join(rows)}"]
    dup = batch["file_id"][batch["file_id"].duplicated()].unique()
    if len(dup):
        out.append(f"أرقام ملفات مكررة داخل الدفعة: {', '.join(dup[:5])}")
    old = batch["file_id"][batch["file_id"].isin(base["files"]["file_id"])].unique()
    if len(old):
        out.append(f"ملفات موجودة بالفعل لدى البنك: {', '.join(old[:5])}")
    outlets = base["outlets"].set_index("outlet_id")["agent_id"]
    bad = batch[~batch["outlet_id"].isin(outlets.index) | (batch["outlet_id"].map(outlets) != batch["agent_id"])]
    if len(bad):
        out.append(f"وكيل أو منفذ غير معروف للبنك في الصفوف: {', '.join(bad['file_id'].head(5))}")
    no_time = (batch["submitted_at"] == "") | batch["submitted_at"].str.endswith("00:00") & ~raw["submitted_at"].str.contains(r"0?0:00|\.", regex=True)
    if no_time.any():
        out.append(f"تاريخ أو وقت التقديم ناقص أو غير صالح في: {', '.join(batch.loc[no_time, 'file_id'].head(5))} (الصيغة: 2027-06-21 10:30)")
    for col in DATES[1:]:
        if col in raw:
            bad_date = (batch[col] == "") & (raw[col] != "")
            if bad_date.any():
                out.append(f"تاريخ وصول مستند غير مقروء ({col}) في: {', '.join(batch.loc[bad_date, 'file_id'].head(5))} (الصيغة: 2027-06-21)")
    unknown = batch.loc[~batch["product"].isin(REQUIRED_DOCS), "product"].unique()
    if len(unknown):
        out.append(f"خدمة غير معروفة: {', '.join(unknown[:5])}")
    return out


def normalise(batch: pd.DataFrame) -> pd.DataFrame:
    """Arabic words to the template's codes, and defaults for the columns a bank may leave out. An empty cell in
    verification_result means no result reached the bank, so the file is flagged; only a missing column is let through."""
    batch = batch.copy()
    if "verification_result" not in batch:
        batch["verification_result"] = "verified"
    for col in BATCH_COLUMNS:
        if col not in batch.columns:
            batch[col] = ""
    for col, mapping in SYNONYMS.items():
        mapping = {clean.text(k): v for k, v in mapping.items()}
        batch[col] = batch[col].map(lambda v: mapping.get(v, mapping.get(v.lower(), v)) if isinstance(v, str) else v)
    batch["verification_route"] = batch["verification_route"].replace("", "agent_in_person")
    batch["presented_by"] = batch["presented_by"].replace("", "account_holder")
    return batch


def merged(base: dict[str, pd.DataFrame], batch: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """The bank's tables with the batch added, in the template's shape."""
    t = dict(base)
    t["files"] = pd.concat([base["files"], batch[FILE_COLUMNS]], ignore_index=True)
    ver = pd.DataFrame({"file_id": batch["file_id"], "route": batch["verification_route"], "result": batch["verification_result"],
                        "verified_at": batch["submitted_at"]})
    t["verifications"] = pd.concat([base["verifications"], ver], ignore_index=True)
    docs = []
    for doc in ("national_id_copy", "address_proof", "income_proof"):
        got = batch[batch[f"{doc}_received"] != ""]
        docs.append(pd.DataFrame({"file_id": got["file_id"], "doc_type": doc, "received_at": got[f"{doc}_received"]}))
    t["documents"] = pd.concat([base["documents"], *docs], ignore_index=True)
    return t


def level(score: int) -> str:
    return next(code for code, _, lo, hi in LEVELS if lo <= score <= hi)


def analyse(raw: bytes, filename: str) -> dict:
    base = bank()
    try:
        table = read_batch(raw, filename)
    except Exception as e:  # unreadable file
        return {"ok": False, "errors": [f"تعذّرت قراءة الملف: {e}"]}
    if missing := missing_columns(table):
        return {"ok": False, "errors": missing}
    batch, notes = tidy(table)
    batch = normalise(batch)
    if problems := problems_in(batch, table, base):
        return {"ok": False, "errors": problems}
    t = merged(base, batch)
    as_of = max(as_of_date(base), pd.to_datetime(batch["submitted_at"]).max().normalize())
    found = alerts(t, as_of=as_of)
    scores = file_scores(t, found).set_index("file_id")
    ids = list(batch["file_id"])
    files = file_frame(t)
    mine = files[files["file_id"].isin(ids)].set_index("file_id").loc[ids]
    hit = found[found["file_id"].isin(ids)]

    groups = link_groups(t)
    touched = groups[groups["file_id"].isin(ids)]["group"].unique()
    group_of = {r.file_id: f"B:{r.group}" for r in groups[groups["group"].isin(touched)].itertuples()}
    rows = []
    for fid, f in mine.iterrows():
        sc = int(scores.loc[fid, "score"])
        al = strongest_first(hit[hit["file_id"] == fid])
        due = pd.Timestamp(np.busday_offset(f["when"].normalize().to_datetime64().astype("datetime64[D]"), DOC_DEADLINE,
                                            roll="forward", weekmask="Mon Tue Wed Thu Sun"))
        docs = []
        for d in REQUIRED_DOCS[f["product"]]:
            received = batch.loc[batch["file_id"] == fid, f"{d}_received"].iloc[0]
            days = int(working_days([f["when"]], [received or as_of.strftime("%Y-%m-%d")])[0])
            status = "late" if received and days > DOC_DEADLINE else "ok" if received else ("overdue" if days > DOC_DEADLINE else "waiting")
            docs.append({"type": DOC_AR[d], "received": received, "due": due.strftime("%Y-%m-%d"), "days": days, "status": status})
        gov = GOVERNORATES.get(f["governorate"], ("other",))[0]
        age = int((f["when"] - pd.to_datetime(f["birth_date"], errors="coerce")).days // 365.25) if f["birth_date"] else 0
        rows.append({"id": fid, "agent": f["agent_id"], "outlet": f["outlet_id"], "when": f["when"].strftime("%Y-%m-%d %H:%M"),
                     "day": DAY_AR[f["when"].strftime("%a")], "product": PRODUCT_AR.get(f["product"], f["product"]),
                     "customer": f["customer_id"], "gender": GENDER_AR.get(f["gender"], "النوع غير مسجَّل"), "age": age,
                     "nid": mask_id(f["national_id"]), "phone": "…" + f["phone"][-4:] if f["phone"] else "غير مسجَّل", "proxy": f["presented_by"] == "proxy",
                     "route": ROUTE_AR.get(f["route"], f["route"]), "result": RESULT_AR.get(f["result"], f["result"]),
                     "gov": GOV_AR.get(gov, gov), "area": AREA_AR.get(f["area_type"], f["area_type"]), "mobile": f["is_mobile_unit"] == "true",
                     "hours": f"{'، '.join(DAY_AR[d] for d in f['open_days'].split(';'))} · {f['open_time']}–{f['close_time']}",
                     "score": sc, "level": level(sc), "docs": docs, "group": group_of.get(fid), "review": None, "batch": filename,
                     "alerts": [{"check": a.check, "points": int(a.points), "clause": a.clause, "title": a.title_ar,
                                 "detail": ar_detail(a.check, a.detail)} for a in al.itertuples()]})
    rows.sort(key=lambda r: -r["score"])

    by_check = (hit.drop_duplicates(["file_id", "check"]).groupby(["check", "title_ar"]).size()
                .reset_index(name="n").sort_values("n", ascending=False))
    graphs = link_graphs(t, files, groups[groups["group"].isin(touched)], scores)
    for g in graphs:  # ids of their own, and the batch's files marked
        g["id"] = f"B:{g['id']}"
        g["batchFiles"] = [n["id"] for n in g["nodes"] if n["id"] in set(ids)]

    agents = agent_scores(t, found).set_index("agent_id")
    per_agent = []
    for agent, rs in pd.DataFrame(rows).groupby("agent"):
        a = agents.loc[agent]
        per_agent.append({"id": agent, "group": f"{TYPE_AR[a.agent_type]} · {AREA_AR[a.area]}", "files": int(len(rs)),
                          "flagged": int((rs["score"] > 0).sum()), "needsReview": bool(a.needs_review)})
    per_agent.sort(key=lambda r: (-r["flagged"], r["id"]))

    counts = {code: sum(r["level"] == code for r in rows) for code, *_ in LEVELS}
    return {"ok": True, "name": filename, "asOf": as_of.strftime("%Y-%m-%d"), "files": len(rows), "notes": notes,
            "flagged": sum(r["score"] > 0 for r in rows), "levels": counts,
            "levelNames": {code: name for code, name, *_ in LEVELS},
            "byCheck": [{"check": r.check, "title": r.title_ar, "n": int(r.n), "points": CHECKS[r.check].points} for r in by_check.itertuples()],
            "rows": rows, "groups": graphs, "agents": per_agent}


def main() -> None:
    path = sys.argv[1]
    with open(path, "rb") as fh:
        res = analyse(fh.read(), path)
    if not res["ok"]:
        print("\n".join(res["errors"]))
        return
    print(f"{res['files']} files, {res['flagged']} flagged; levels {res['levels']}")
    for n in res["notes"]:
        print(f"  note: {n}")
    for c in res["byCheck"]:
        print(f"  {c['check']}: {c['n']}")
    print(f"  link groups touching the batch: {len(res['groups'])}")


if __name__ == "__main__":
    main()
