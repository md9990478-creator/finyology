"""The data template: the tables a bank fills so that Agent Watch can run on its own data.

The synthetic generator writes exactly these tables, so the same code runs on synthetic data now and on a
bank's data later. `python -m src.agentwatch.schema` writes the empty CSV templates and the data
dictionary into docs/.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

from src.config import ROOT


@dataclass(frozen=True)
class Column:
    name: str
    dtype: str  # text, date, datetime, bool, int
    meaning: str
    allowed: tuple[str, ...] = ()
    example: str = ""
    optional: bool = False


@dataclass(frozen=True)
class Table:
    name: str
    meaning: str
    columns: tuple[Column, ...]

    @property
    def names(self) -> list[str]:
        return [c.name for c in self.columns]


AGENT_TYPES = ("post_office", "payment_outlet", "mobile_shop")
AREA_TYPES = ("urban", "rural")
PRODUCTS = ("inclusion_account", "wallet", "standard_account", "card_delivery", "loan_application")
ROUTES = ("agent_in_person", "haweya_at_agent", "referred_from_haweya")
VERIFICATION_RESULTS = ("verified", "failed")
PRESENTED_BY = ("account_holder", "proxy")
DOC_TYPES = ("national_id_copy", "address_proof", "income_proof")
COMPLAINT_TYPES = ("account_not_requested", "wrong_fees", "poor_service", "data_misuse")
FRAUD_SOURCES = ("police_request", "internal_investigation", "customer_report")
AUDIT_OUTCOMES = ("no_problem", "defect_fixed", "defect_escalated", "fraud_suspected")
DAY_NAMES = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")  # index = Python weekday()

# Documents each product needs. An illustrative rule set for the demo, not a bank's real policy:
# a bank sets its own (circular clause 7-4 and EMLCU procedures). Inclusion products need fewer
# documents because simplified due diligence applies to them.
REQUIRED_DOCS: dict[str, tuple[str, ...]] = {
    "inclusion_account": ("national_id_copy",),
    "wallet": ("national_id_copy",),
    "standard_account": ("national_id_copy", "address_proof"),
    "card_delivery": ("national_id_copy",),
    "loan_application": ("national_id_copy", "income_proof"),
}

# The circular activity behind each product (clauses 4-1 to 4-7 of the CBE circular of 3 Nov 2026).
PRODUCT_CLAUSE = {
    "inclusion_account": "4-3",
    "wallet": "4-3",
    "standard_account": "4-3",
    "card_delivery": "4-5",
    "loan_application": "4-4",
}

TABLES: tuple[Table, ...] = (
    Table("agents", "One row per banking agent (the legal entity the bank contracts with).", (
        Column("agent_id", "text", "The bank's ID for the agent.", example="AG-001"),
        Column("agent_name", "text", "The agent's name.", example="DEMO Post Office 001"),
        Column("agent_type", "text", "Kind of agent.", AGENT_TYPES),
        Column("approval_date", "date", "Date of the CBE's written approval of the contract (clause 8-2).", example="2026-12-15"),
        Column("contract_end", "date", "End of the contract: at most three years after it starts (clause 10).", example="2029-12-14"),
        Column("allowed_products", "text", "Products the bank allows this agent to handle (clause 7-4), separated by ';'.", PRODUCTS,
               example="inclusion_account;wallet"),
    )),
    Table("outlets", "One row per outlet (a place where an agent serves customers).", (
        Column("outlet_id", "text", "The bank's ID for the outlet.", example="OUT-001-1"),
        Column("agent_id", "text", "The agent that runs the outlet.", example="AG-001"),
        Column("governorate", "text", "Governorate of the outlet (two-digit code).", example="24"),
        Column("area_type", "text", "Urban or rural area.", AREA_TYPES),
        Column("is_mobile_unit", "bool", "A mobile unit named in the contract (clause 10-10).", ("true", "false")),
        Column("open_days", "text", "Days the contract allows service (clause 10-16), separated by ';'.", DAY_NAMES, example="Sun;Mon;Tue;Wed;Thu"),
        Column("open_time", "text", "Opening time in the contract (24-hour clock).", example="08:00"),
        Column("close_time", "text", "Closing time in the contract (24-hour clock).", example="15:00"),
    )),
    Table("files", "One row per customer file an agent sends to the bank.", (
        Column("file_id", "text", "The bank's ID for the file.", example="F-000123"),
        Column("agent_id", "text", "Agent that sent the file.", example="AG-001"),
        Column("outlet_id", "text", "Outlet where the file was taken.", example="OUT-001-1"),
        Column("submitted_at", "datetime", "When the agent submitted the file.", example="2027-02-14 10:35"),
        Column("product", "text", "What the customer applied for.", PRODUCTS),
        Column("customer_id", "text", "The bank's ID for the customer.", example="C-000123"),
        Column("customer_name", "text", "Customer's name. Synthetic data uses tokens.", example="DEMO-PERSON-00123"),
        Column("family_name", "text", "Customer's family name, used to tell households apart. Synthetic data uses tokens.", example="FAM-0456"),
        Column("national_id", "text", "14-digit national ID number. Never shown in full on screen.", example="29504152401234"),
        Column("birth_date", "date", "Date of birth written in the file.", example="1995-04-15"),
        Column("gender", "text", "Gender written in the file.", ("F", "M")),
        Column("phone", "text", "Customer's mobile number. Synthetic data uses non-dialable tokens.", example="PH-0012345"),
        Column("address_id", "text", "Customer's address, as an ID. Synthetic data uses tokens.", example="ADDR-004567"),
        Column("presented_by", "text", "Who dealt with the agent. Only the account holder is allowed (clauses 6-2-4, 10-20).", PRESENTED_BY),
    )),
    Table("verifications", "How each file's identity check was done.", (
        Column("file_id", "text", "The file.", example="F-000123"),
        Column("route", "text", "In person at the agent (4-1), through the Digital Financial Identity system at the agent (4-2), "
               "or sent to the agent after electronic verification failed.", ROUTES),
        Column("result", "text", "Result of the identity check.", VERIFICATION_RESULTS),
        Column("verified_at", "datetime", "When the check was done.", example="2027-02-14 10:41"),
    )),
    Table("documents", "One row per document a file needs.", (
        Column("file_id", "text", "The file.", example="F-000123"),
        Column("doc_type", "text", "Kind of document.", DOC_TYPES),
        Column("received_at", "date", "Date the bank received it from the agent. Empty if not received (clause 10-11 sets 30 working days).",
               example="2027-02-20", optional=True),
    )),
    Table("complaints", "Customer complaints about an outlet (clauses 9 and 10-12).", (
        Column("complaint_id", "text", "The bank's ID for the complaint.", example="CMP-0001"),
        Column("outlet_id", "text", "Outlet the complaint is about.", example="OUT-001-1"),
        Column("file_id", "text", "The file it concerns, if known.", example="F-000123", optional=True),
        Column("received_at", "date", "Date the bank received the complaint.", example="2027-03-02"),
        Column("category", "text", "What the complaint is about.", COMPLAINT_TYPES),
    )),
    Table("fraud_confirmed", "Accounts the bank has confirmed were used to receive stolen money, with the customer details "
          "recorded at the time. Includes accounts opened before the agent channel.", (
        Column("account_ref", "text", "The file ID, or another account reference for accounts not opened by an agent.", example="F-000123"),
        Column("confirmed_at", "date", "Date the bank confirmed the fraud.", example="2027-04-10"),
        Column("source", "text", "How it was found.", FRAUD_SOURCES),
        Column("phone", "text", "Customer phone on the account.", example="PH-0012345"),
        Column("national_id", "text", "Customer national ID on the account.", example="29504152401234"),
        Column("address_id", "text", "Customer address on the account.", example="ADDR-004567"),
    )),
    Table("audit_decisions", "The auditors' decisions. Empty at the start; the demo fills it as files are reviewed.", (
        Column("review_id", "text", "ID of the review.", example="REV-0001"),
        Column("file_id", "text", "The file reviewed.", example="F-000123"),
        Column("reviewed_at", "date", "Date of the review.", example="2027-03-05"),
        Column("reviewer", "text", "Who reviewed it.", example="auditor-1"),
        Column("outcome", "text", "What the reviewer decided.", AUDIT_OUTCOMES),
        Column("note", "text", "Short explanation.", optional=True),
    )),
)

TABLE = {t.name: t for t in TABLES}


def dictionary_markdown() -> str:
    lines = [
        "# Agent Watch data dictionary",
        "",
        "The tables a bank fills so that Agent Watch can run on its own data. The synthetic demo data uses exactly the same "
        "tables. Empty templates are in [data-template/](data-template/). Generated from `src/agentwatch/schema.py`: "
        "change the schema there, then run `python -m src.agentwatch.schema`.",
        "",
        "Dates are `YYYY-MM-DD`, date-times `YYYY-MM-DD HH:MM`, lists use `;`, and true/false are written `true` and `false`.",
        "",
    ]
    for t in TABLES:
        lines += [f"## `{t.name}`", "", t.meaning, "", "| Column | Type | Meaning | Allowed values or example |", "|---|---|---|---|"]
        for c in t.columns:
            values = ", ".join(f"`{v}`" for v in c.allowed) if c.allowed else (f"e.g. `{c.example}`" if c.example else "")
            meaning = c.meaning + (" Optional." if c.optional else "")
            lines.append(f"| `{c.name}` | {c.dtype} | {meaning} | {values} |")
        lines.append("")
    lines += [
        "## Documents each product needs",
        "",
        "An illustrative rule set for the demo, not a bank's real policy. A bank sets its own (clause 7-4 and EMLCU procedures). "
        "Inclusion products need fewer documents because simplified due diligence applies to them.",
        "",
        "| Product | Circular clause | Required documents |",
        "|---|---|---|",
    ]
    lines += [f"| `{p}` | {PRODUCT_CLAUSE[p]} | {', '.join(f'`{d}`' for d in docs)} |" for p, docs in REQUIRED_DOCS.items()]
    lines.append("")
    return "\n".join(lines)


def write_docs(docs_dir: Path = ROOT / "docs") -> None:
    template_dir = docs_dir / "data-template"
    template_dir.mkdir(parents=True, exist_ok=True)
    for t in TABLES:
        (template_dir / f"{t.name}.csv").write_text(",".join(t.names) + "\n", encoding="utf-8")
    (docs_dir / "data-dictionary.md").write_text(dictionary_markdown(), encoding="utf-8")


if __name__ == "__main__":
    argparse.ArgumentParser(description="Write the empty CSV templates and the data dictionary into docs/.").parse_args()
    write_docs()
    print("wrote docs/data-dictionary.md and docs/data-template/")
