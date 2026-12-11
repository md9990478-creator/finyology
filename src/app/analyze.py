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
from src.agentwatch.checks import CHECKS
from src.agentwatch.data import DOC_DEADLINE, as_of_date, file_frame, load, mask_id, working_days
from src.agentwatch.links import link_groups
from src.agentwatch.schema import REQUIRED_DOCS
from src.agentwatch.score import alerts, file_scores
from src.app.export import AREA_AR, DAY_AR, DOC_AR, GOV_AR, PRODUCT_AR, RESULT_AR, ROUTE_AR, TYPE_AR, ar_detail, link_graphs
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
    "gender": {"ذكر": "M", "أنثى": "F", "انثى": "F", "m": "M", "f": "F"},
    "presented_by": {"صاحب الحساب": "account_holder", "توكيل": "proxy", "وكيل بتوكيل": "proxy"},
    "verification_route": {v: k for k, v in ROUTE_AR.items()},
    "verification_result": {"تم التحقق": "verified", "لم يتم التحقق": "failed", "verified": "verified", "failed": "failed"},
}
LEVELS = [("clean", "سليمة", 0, 0), ("low", "منخفضة", 1, 1), ("mid", "متوسطة", 2, 3), ("high", "عالية", 4, 99)]


@lru_cache(maxsize=1)
def bank() -> dict[str, pd.DataFrame]:
    """The bank's existing files (synthetic), loaded once."""
    return load(SYNTHETIC_DIR)


def read_batch(raw: bytes, filename: str) -> pd.DataFrame:
    if filename.lower().endswith((".xlsx", ".xls")):
        df = pd.read_excel(io.BytesIO(raw), dtype=str).fillna("")
    else:
        df = pd.read_csv(io.BytesIO(raw), dtype=str, keep_default_na=False, encoding="utf-8-sig")
    df.columns = [str(c).strip() for c in df.columns]
    return df.apply(lambda col: col.astype(str).str.strip())


def problems_in(batch: pd.DataFrame, base: dict[str, pd.DataFrame]) -> list[str]:
    """Everything that stops a batch from being checked, in plain Arabic."""
    missing = [c for c in FILE_COLUMNS if c not in batch.columns]
    if missing:
        return [f"أعمدة ناقصة في الملف: {', '.join(missing)}. استخدم قالب «دفعة ملفات»."]
    out = []
    if batch.empty:
        out.append("الملف لا يحتوي على أي صف.")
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
    when = pd.to_datetime(batch["submitted_at"], errors="coerce")
    if when.isna().any():
        out.append(f"تاريخ تقديم غير صالح في: {', '.join(batch.loc[when.isna(), 'file_id'].head(5))} (الصيغة: 2027-06-21 10:30)")
    unknown = batch.loc[~batch["product"].isin(REQUIRED_DOCS), "product"].unique()
    if len(unknown):
        out.append(f"خدمة غير معروفة: {', '.join(unknown[:5])}")
    return out


def normalise(batch: pd.DataFrame) -> pd.DataFrame:
    batch = batch.copy()
    for col in BATCH_COLUMNS:
        if col not in batch.columns:
            batch[col] = ""
    for col, mapping in SYNONYMS.items():
        batch[col] = batch[col].map(lambda v: mapping.get(v, mapping.get(v.lower(), v)) if isinstance(v, str) else v)
    batch["verification_route"] = batch["verification_route"].replace("", "agent_in_person")
    batch["verification_result"] = batch["verification_result"].replace("", "verified")
    batch["presented_by"] = batch["presented_by"].replace("", "account_holder")
    when = pd.to_datetime(batch["submitted_at"], errors="coerce")
    batch["submitted_at"] = when.dt.strftime("%Y-%m-%d %H:%M")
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
        batch = read_batch(raw, filename)
    except Exception as e:  # unreadable file
        return {"ok": False, "errors": [f"تعذّرت قراءة الملف: {e}"]}
    problems = problems_in(batch, base)
    if problems:
        return {"ok": False, "errors": problems}
    batch = normalise(batch)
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
        al = hit[hit["file_id"] == fid].sort_values("points", ascending=False)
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
                     "customer": f["customer_id"], "gender": "ذكر" if f["gender"] == "M" else "أنثى", "age": age,
                     "nid": mask_id(f["national_id"]), "phone": "…" + str(f["phone"])[-4:], "proxy": f["presented_by"] == "proxy",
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
    return {"ok": True, "name": filename, "asOf": as_of.strftime("%Y-%m-%d"), "files": len(rows),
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
    for c in res["byCheck"]:
        print(f"  {c['check']}: {c['n']}")
    print(f"  link groups touching the batch: {len(res['groups'])}")


if __name__ == "__main__":
    main()
