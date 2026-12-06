"""Local web prototype: a customer sends a loan request and a bank employee reviews it.

Run from the repo root (virtual environment active), then open http://localhost:8000 :
    python -m src.app.server

Pages:  /  customer (apply and track)      /bank  employee (review and decide)

Demo only. It listens on this computer alone (127.0.0.1) and has NO login, so anyone using this
computer can open both pages. Use made-up data. Requests are stored in data/demo/requests.db
(git-ignored); stop the server and delete that file to start over. No external services are called:
the I-Score result is picked by hand on the bank page, the bill history comes from made-up Excel
sheets in data/demo/bills (created on the first start). The risk comes from the website model
(risk.py, learned from Home Credit data, not Egyptian) and the bank rules from demo_rules.py.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from src.app import demo_bills as bills
from src.app import demo_rules as rules
from src.app import risk
from src.app.make_bill_sheets import create_missing
from src.config import DATA_DIR

STATIC_DIR = Path(__file__).parent / "static"
DB_PATH = Path(os.environ.get("FINYOLOGY_DEMO_DB", DATA_DIR / "demo" / "requests.db"))
MAX_BODY = 20_000
CODE_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # no look-alike characters

# Fixed map of public files, so a URL can never reach another file on disk.
PAGES = {
    "/": ("customer.html", "text/html; charset=utf-8"),
    "/bank": ("bank.html", "text/html; charset=utf-8"),
    "/static/style.css": ("style.css", "text/css; charset=utf-8"),
    "/static/common.js": ("common.js", "text/javascript; charset=utf-8"),
    "/static/customer.js": ("customer.js", "text/javascript; charset=utf-8"),
    "/static/bank.js": ("bank.js", "text/javascript; charset=utf-8"),
}

# status: what the bank sees, what the customer sees, and the customer's progress step (1-4)
STATUSES = {
    "new": ("جديد", "طلبك وصل للبنك، ومستني موظف يبدأ يراجعه.", 1),
    "needs_info": ("الاستعلام ماكملش", "استعلام I-Score ماكملش، والبنك محتاج يتأكد من بياناتك.", 2),
    "usual": ("إجراءات البنك العادية", "ليك سجل عند I-Score، فطلبك اتحول لإجراءات البنك العادية.", 2),
    "ready": ("جاهز للقرار", "مفيش سجل ليك عند I-Score، والموظف بيراجع طلبك دلوقتي.", 3),
    "needs_docs": ("مستني مستندات", "البنك محتاج منك مستندات عشان يكمّل.", 3),
    "offer": ("مستني رد العميل", "البنك بعتلك عرض بديل. شوفه وقرر.", 3),
    "offer_accepted": ("العميل قبل العرض", "قبلت العرض. الخطوة الجاية إن البنك يستكمل الإجراءات.", 4),
    "offer_declined": ("العميل رفض العرض", "رفضت العرض، والطلب اتقفل.", 4),
    "approved": ("موافقة مبدئية", "طلبك أخد موافقة مبدئية. البنك لسه هيستكمل الإجراءات.", 4),
    "declined": ("مرفوض", "البنك ماوافقش على الطلب.", 4),
}
ISCORE_RESULTS = {
    "no_record": ("ready", "لا يوجد سجل"),
    "has_record": ("usual", "يوجد سجل"),
    "error": ("needs_info", "خطأ أو بيانات مش متطابقة"),
}
DECISIONS = {
    "approve": ("approved", "موافقة مبدئية"),
    "offer": ("offer", "عرض بديل"),
    "documents": ("needs_docs", "طلب مستندات"),
    "decline": ("declined", "رفض"),
}


class DemoError(Exception):
    """An expected problem, shown to the user in Arabic."""

    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.status = status


# ---------------------------------------------------------------- storage

def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with database() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT NOT NULL UNIQUE,
            created_at TEXT NOT NULL, updated_at TEXT NOT NULL, status TEXT NOT NULL,
            application TEXT NOT NULL, assessment TEXT, final_terms TEXT,
            customer_message TEXT NOT NULL DEFAULT '')""")
        db.execute("""CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT, request_id INTEGER NOT NULL REFERENCES requests(id),
            at TEXT NOT NULL, actor TEXT NOT NULL, action TEXT NOT NULL, detail TEXT NOT NULL DEFAULT '')""")


@contextmanager
def database():
    """One short transaction: commits on success, rolls back on any error, always closes."""
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    try:
        with conn:
            conn.execute("BEGIN IMMEDIATE")  # two people cannot act on the same request at once
            yield conn
    finally:
        conn.close()


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def log_event(db, request_id: int, actor: str, action: str, detail: str = "") -> None:
    db.execute("INSERT INTO events (request_id, at, actor, action, detail) VALUES (?, ?, ?, ?, ?)",
               (request_id, now(), actor, action, detail))


def find_request(db, column: str, value) -> sqlite3.Row:
    assert column in ("id", "code")
    row = db.execute(f"SELECT * FROM requests WHERE {column} = ?", (value,)).fetchone()
    if row is None:
        raise DemoError("الطلب ده مش موجود. راجع الرقم.", 404)
    return row


def require_status(row, *allowed: str) -> None:
    if row["status"] not in allowed:
        raise DemoError("حالة الطلب اتغيرت، والخطوة دي مابقتش متاحة. حدّث الصفحة.", 409)


def loads(text):
    return json.loads(text) if text else None


def dumps(value) -> str:
    return json.dumps(value, ensure_ascii=False)


def text_field(body: dict, key: str, label: str, required: bool, limit: int = 500) -> str:
    value = body.get(key, "")
    if not isinstance(value, str) or len(value) > limit:
        raise DemoError(f"{label}: النص مش صالح أو أطول من {limit} حرف")
    value = value.strip()
    if required and not value:
        raise DemoError(f"اكتب: {label}")
    return value


# ---------------------------------------------------------------- customer actions

def create_request(body: dict) -> dict:
    try:
        application = rules.validate_application(body)
    except ValueError as exc:
        raise DemoError(str(exc)) from exc
    code = "FY-" + "".join(secrets.choice(CODE_ALPHABET) for _ in range(8))
    stamp = now()
    with database() as db:
        cur = db.execute(
            "INSERT INTO requests (code, created_at, updated_at, status, application) VALUES (?, ?, ?, 'new', ?)",
            (code, stamp, stamp, dumps(application)))
        bill_consent, wallet_consent = (
            "وافق" if application[key] else "ماوافقش" for key in ("consent_bills", "consent_wallet"))
        log_event(db, cur.lastrowid, "العميل", "قدّم الطلب",
                  f"وافق على الاستعلام التجريبي. سجل الفواتير: {bill_consent}. "
                  f"بيانات المحفظة: {wallet_consent}")
    return {"code": code}


def read_code(body: dict) -> str:
    return text_field(body, "code", "رقم الطلب", required=True, limit=20).upper()


def track_request(body: dict) -> dict:
    """What the customer may see: progress, the bank's message, and the terms. Never the assessment."""
    code = read_code(body)
    with database() as db:
        row = find_request(db, "code", code)
    application = loads(row["application"])
    terms = loads(row["final_terms"])
    _, message, step = STATUSES[row["status"]]
    return {
        "code": row["code"],
        "status": row["status"],
        "status_text": message,
        "step": step,
        "bank_message": row["customer_message"],
        "requested": {"amount": application["amount"], "months": application["months"]},
        "terms": terms and {key: terms[key] for key in ("amount", "months", "instalment", "total")},
    }


def answer_offer(body: dict) -> dict:
    code, accept = read_code(body), body.get("accept")
    if not isinstance(accept, bool):
        raise DemoError("اختار: قبول العرض أو رفضه")
    with database() as db:
        row = find_request(db, "code", code)
        require_status(row, "offer")
        db.execute("UPDATE requests SET status = ?, updated_at = ? WHERE id = ?",
                   ("offer_accepted" if accept else "offer_declined", now(), row["id"]))
        log_event(db, row["id"], "العميل", "قبل العرض البديل" if accept else "رفض العرض البديل")
    return track_request({"code": code})


# ---------------------------------------------------------------- bank actions

def list_requests() -> dict:
    with database() as db:
        rows = db.execute("SELECT * FROM requests ORDER BY id DESC LIMIT 200").fetchall()
    items = []
    for row in rows:
        app = loads(row["application"])
        items.append({"id": row["id"], "code": row["code"], "name": app["name"], "amount": app["amount"],
                      "months": app["months"], "status": row["status"],
                      "status_text": STATUSES[row["status"]][0], "created_at": row["created_at"],
                      "updated_at": row["updated_at"]})
    return {"requests": items}


def request_detail(request_id: int) -> dict:
    with database() as db:
        row = find_request(db, "id", request_id)
        events = db.execute("SELECT at, actor, action, detail FROM events WHERE request_id = ? ORDER BY id",
                            (request_id,)).fetchall()
    app = loads(row["application"])
    return {
        "id": row["id"], "code": row["code"], "status": row["status"],
        "status_text": STATUSES[row["status"]][0],
        "created_at": row["created_at"], "updated_at": row["updated_at"],
        "sections": rules.describe(app),
        "old_format": rules.is_old_format(app),
        "assessment": loads(row["assessment"]),
        "final_terms": loads(row["final_terms"]),
        "customer_message": row["customer_message"],
        "events": [dict(e) for e in events],
    }


def record_iscore(request_id: int, body: dict) -> dict:
    """Store the (hand-picked) I-Score result. Only a confirmed 'no record' is assessed here."""
    officer = text_field(body, "officer", "اسم الموظف", required=True, limit=60)
    result = body.get("result")
    if not isinstance(result, str) or result not in ISCORE_RESULTS:
        raise DemoError("اختار نتيجة الاستعلام")
    status, label = ISCORE_RESULTS[result]
    with database() as db:
        row = find_request(db, "id", request_id)
        require_status(row, "new", "needs_info")
        assessment = None
        if result == "no_record":
            # Bill history is fetched only now: a customer with a record never needs it here.
            app = loads(row["application"])
            try:
                history = bills.lookup(app.get("bill_accounts"), app["name"])
            except ValueError as exc:  # a mistake in an edited sheet: nothing is saved, so fix it and retry
                raise DemoError(str(exc)) from exc
            assessment = rules.assess(app, risk.assess_risk(app), history)
        db.execute("UPDATE requests SET status = ?, assessment = ?, updated_at = ? WHERE id = ?",
                   (status, dumps(assessment) if assessment else None, now(), request_id))
        log_event(db, request_id, officer, "سجّل نتيجة I-Score (محاكاة)", label)
        if assessment and assessment["bills"]:
            names = "، ".join(service["name"] for service in assessment["bills"]["services"])
            log_event(db, request_id, "المنصة", "جابت سجل الفواتير (محاكاة)", names)
        if assessment:
            pd_value = assessment["risk"]["pd"]
            result = "الموديل ماقدرش يقيّم الطلب" if pd_value is None else f"احتمال التعثر التجريبي {pd_value:.1%}"
            log_event(db, request_id, "المنصة", "تقييم بالموديل وقواعد البنك التجريبية",
                      f"{result}، والتوصية: {RECOMMENDATIONS[assessment['recommendation']]}")
    return request_detail(request_id)


RECOMMENDATIONS = {"approve": "موافقة", "review": "مراجعة", "decline": "رفض"}


def needs_note(decision: str, assessment: dict) -> bool:
    """The officer must explain any decision that goes beyond the platform's recommendation."""
    expected = {"approve": {"approve"}, "decline": {"decline"}, "review": {"documents"}}
    allowed = set(expected[assessment["recommendation"]])
    # Assessments saved by the first version of the demo used the second name.
    if assessment.get("offer_is_enough", assessment.get("only_cap_issue")):
        allowed.add("offer")
    return decision not in allowed


def decide(request_id: int, body: dict) -> dict:
    officer = text_field(body, "officer", "اسم الموظف", required=True, limit=60)
    decision = body.get("decision")
    if not isinstance(decision, str) or decision not in DECISIONS:
        raise DemoError("اختار القرار")
    message = text_field(body, "message", "رسالة للعميل", required=decision in ("decline", "documents"))
    status, label = DECISIONS[decision]

    with database() as db:
        row = find_request(db, "id", request_id)
        require_status(row, "ready", "needs_docs")
        assessment = loads(row["assessment"])
        note = text_field(body, "note", "سبب القرار (ملاحظة داخلية)",
                          required=needs_note(decision, assessment))
        terms = None
        if decision == "approve":
            terms = assessment["terms"]
            if not terms["affordable"]:
                raise DemoError("القسط المطلوب أعلى من الحد، فمينفعش موافقة على نفس الطلب.")
        elif decision == "offer":
            index = body.get("offer_index")
            if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < len(assessment["offers"]):
                raise DemoError("اختار عرض من العروض المتاحة")
            terms = assessment["offers"][index]

        db.execute("""UPDATE requests SET status = ?, final_terms = ?, customer_message = ?, updated_at = ?
                      WHERE id = ?""",
                   (status, dumps(terms) if terms else None, message, now(), request_id))
        parts = [f"توصية المنصة: {RECOMMENDATIONS[assessment['recommendation']]}"]
        if terms:
            parts.append(f"{terms['amount']:,} جنيه على {terms['months']} شهر")
        if message:
            parts.append(f"رسالة للعميل: {message}")
        if note:
            parts.append(f"ملاحظة داخلية: {note}")
        log_event(db, request_id, officer, f"القرار: {label}", " | ".join(parts))
    return request_detail(request_id)


# ---------------------------------------------------------------- HTTP

def route_get(path: str, query: dict) -> dict:
    if path == "/api/options":
        return rules.form_options()
    if path == "/api/quote":
        try:
            amount, months = rules.validate_loan(float(query["amount"][0]), float(query["months"][0]))
        except (KeyError, ValueError) as exc:
            raise DemoError("اكتب مبلغ ومدة صحيحين") from exc
        return {"instalment": round(rules.monthly_instalment(amount, months), 2)}
    if path == "/api/bank/requests":
        return list_requests()
    if match := re.fullmatch(r"/api/bank/requests/(\d{1,9})", path):
        return request_detail(int(match[1]))
    raise DemoError("الصفحة مش موجودة", 404)


def route_post(path: str, body: dict) -> dict:
    if path == "/api/requests":
        return create_request(body)
    if path == "/api/track":
        return track_request(body)
    if path == "/api/offer-answer":
        return answer_offer(body)
    if match := re.fullmatch(r"/api/bank/requests/(\d{1,9})/(iscore|decision)", path):
        action = record_iscore if match[2] == "iscore" else decide
        return action(int(match[1]), body)
    raise DemoError("الصفحة مش موجودة", 404)


class Handler(BaseHTTPRequestHandler):
    def _send(self, status: int, content: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' data:; base-uri 'none'")
        self.end_headers()
        self.wfile.write(content)

    def _run(self, action) -> None:
        """Run an API action and send its result, or a safe error message, as JSON."""
        try:
            self._check_local()
            status, result = 200, action()
        except DemoError as exc:
            status, result = exc.status, {"error": str(exc)}
        except Exception as exc:  # keep details in the terminal, not in the browser
            self.log_error("unexpected error: %r", exc)
            status, result = 500, {"error": "حصلت مشكلة في السيرفر. جرّب تاني."}
        self._send(status, dumps(result).encode("utf-8"), "application/json; charset=utf-8")

    def _check_local(self) -> None:
        """Refuse requests that other websites make through the user's browser."""
        port = self.server.server_address[1]
        hosts = {f"localhost:{port}", f"127.0.0.1:{port}"}
        origin = self.headers.get("Origin")
        if self.headers.get("Host") not in hosts or (origin and origin not in {f"http://{h}" for h in hosts}):
            raise DemoError("الطلب لازم ييجي من الصفحة المحلية", 403)

    def _read_body(self) -> dict:
        if self.headers.get_content_type() != "application/json":
            raise DemoError("نوع البيانات مش مدعوم", 415)
        try:
            length = int(self.headers.get("Content-Length", ""))
        except ValueError as exc:
            raise DemoError("حجم الطلب مش معروف", 411) from exc
        if not 0 < length <= MAX_BODY:
            raise DemoError("حجم الطلب مش مسموح", 413)
        try:
            body = json.loads(self.rfile.read(length))
        except ValueError as exc:
            raise DemoError("البيانات مش مكتوبة صح") from exc
        if not isinstance(body, dict):
            raise DemoError("البيانات مش مكتوبة صح")
        return body

    def do_GET(self) -> None:
        url = urlsplit(self.path)
        if url.path in PAGES:
            name, content_type = PAGES[url.path]
            self._send(200, (STATIC_DIR / name).read_bytes(), content_type)
        else:
            self._run(lambda: route_get(url.path, parse_qs(url.query)))

    def do_POST(self) -> None:
        self._run(lambda: route_post(urlsplit(self.path).path, self._read_body()))

    def log_request(self, code="-", size="-") -> None:
        if self.command != "GET":  # the pages poll every few seconds; keep the terminal readable
            super().log_request(code, size)


class Server(ThreadingHTTPServer):
    daemon_threads = True
    # On Windows, address reuse would let two servers share the port without any error.
    allow_reuse_address = os.name != "nt"


def main() -> None:
    parser = argparse.ArgumentParser(description="FinYology local web prototype")
    parser.add_argument("--port", type=int, default=8000)
    port = parser.parse_args().port
    init_db()
    create_missing()
    try:
        server = Server(("127.0.0.1", port), Handler)
    except OSError as exc:
        raise SystemExit(f"Port {port} is not available ({exc}). Try: python -m src.app.server --port 8001")
    print(f"Customer page: http://localhost:{port}/", flush=True)
    print(f"Bank page:     http://localhost:{port}/bank", flush=True)
    print(f"Bill sheets:   {bills.BILLS_DIR}", flush=True)
    print(f"Risk model:    {risk.model_status()}", flush=True)
    print("Press Ctrl+C to stop.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
