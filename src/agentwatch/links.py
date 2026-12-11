"""Links between files, and from files to accounts confirmed as fraud.

A shared customer phone is harmless inside one family (same family name and address) and a warning sign
between unrelated customers. The agent's own tablet is not in the data at all: every customer at an outlet
uses it. Links to old fraud accounts get few points, because phone numbers are reassigned over time.
An empty phone, address or ID never links two files.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from src.agentwatch.checks import ALERT_COLUMNS
from src.agentwatch.clean import count_families
from src.agentwatch.data import file_frame

RECENT_FRAUD_DAYS = 180


def shared_by_families(files: pd.DataFrame, field: str) -> pd.DataFrame:
    """The values of a field that appear on files of two or more families, with the number of files and families."""
    files = files[files[field] != ""]
    groups = files.groupby(field).agg(n_files=("file_id", "size"), families=("family_name", "nunique"), agents=("agent_id", "nunique"))
    groups = groups[groups["families"] >= 2].copy()
    rows = files[files[field].isin(groups.index)]
    for value, g in rows.groupby(field):
        groups.loc[value, "families"] = count_families(g["family_name"], g["address_id"])
    return groups[groups["families"] >= 2]


def shared_phone_alerts(files: pd.DataFrame) -> list[pd.DataFrame]:
    unrelated = shared_by_families(files, "phone")
    hit = files[files["phone"].isin(unrelated.index)].join(unrelated, on="phone")
    detail = (hit["phone"] + " is on " + hit["n_files"].astype(str) + " files of " + hit["families"].astype(str)
              + " families at " + hit["agents"].astype(str) + " agent(s)")
    out = [pd.DataFrame({"file_id": hit["file_id"], "check": "shared_phone", "detail": detail})]
    many = hit[hit["agents"] >= 2]
    out.append(pd.DataFrame({"file_id": many["file_id"], "check": "shared_phone_agents",
                             "detail": many["phone"] + " at " + many["agents"].astype(str) + " agents"}))
    return out


def duplicate_id_alerts(files: pd.DataFrame) -> pd.DataFrame:
    """The same ID under two names. A customer who comes back, or a file sent twice, keeps its name or its customer ID."""
    known = files[files["national_id"] != ""].groupby("national_id")
    people = np.minimum(known["customer_name"].nunique(), known["customer_id"].nunique())
    hit = files[files["national_id"].map(people) >= 2]
    return pd.DataFrame({"file_id": hit["file_id"], "check": "duplicate_id",
                         "detail": "this national ID is on files of " + hit["national_id"].map(people).astype(str) + " customers"})


def fraud_link_alerts(files: pd.DataFrame, fraud: pd.DataFrame) -> pd.DataFrame:
    """Files sharing a phone, national ID or address with an account confirmed as fraud before the file came in."""
    fraud = fraud.assign(confirmed=pd.to_datetime(fraud["confirmed_at"]))
    matches = []
    for field in ("phone", "national_id", "address_id"):
        m = files.loc[files[field] != "", ["file_id", "when", field]].merge(fraud[["account_ref", "confirmed", field]], on=field)
        matches.append(m.assign(field=field))
    m = pd.concat(matches, ignore_index=True)
    m = m[(m["account_ref"] != m["file_id"]) & (m["confirmed"] < m["when"])]
    m = m.assign(days=(m["when"].dt.normalize() - m["confirmed"]).dt.days).sort_values("days").drop_duplicates("file_id")
    m["check"] = np.where(m["days"] <= RECENT_FRAUD_DAYS, "fraud_link_recent", "fraud_link_old")
    m["detail"] = (m["field"].str.replace("_id", "").str.replace("_", " ") + " matches account " + m["account_ref"]
                   + ", confirmed as fraud " + m["days"].astype(str) + " days earlier")
    return m[ALERT_COLUMNS]


def link_alerts(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    files = file_frame(tables)
    parts = shared_phone_alerts(files) + [duplicate_id_alerts(files), fraud_link_alerts(files, tables["fraud_confirmed"])]
    return pd.concat(parts, ignore_index=True)[ALERT_COLUMNS]


def link_groups(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Groups of files joined by a shared phone, address or national ID between different families.
    Links inside one family are left out. Returns one row per file that belongs to a group of two or more."""
    files = file_frame(tables).reset_index(drop=True)
    edges = []
    for field in ("phone", "address_id", "national_id"):
        idx = files.groupby(field).indices
        for value in shared_by_families(files, field).index:
            rows = idx[value]
            edges += [(rows[0], r) for r in rows[1:]]
    if not edges:
        return pd.DataFrame(columns=["file_id", "group", "group_files", "group_families", "group_agents"])
    a, b = np.array(edges).T
    graph = coo_matrix((np.ones(len(a)), (a, b)), shape=(len(files), len(files)))
    _, labels = connected_components(graph, directed=False)
    files["group"] = labels
    sizes = files.groupby("group").agg(group_files=("file_id", "size"), group_families=("family_name", "nunique"),
                                       group_agents=("agent_id", "nunique"))
    grouped = files.join(sizes, on="group")
    grouped = grouped[grouped["group_files"] >= 2].copy()
    order = {g: i for i, g in enumerate(grouped.sort_values("when").drop_duplicates("group")["group"], 1)}
    grouped["group"] = grouped["group"].map(lambda g: f"G-{order[g]:03d}")
    return grouped[["file_id", "group", "group_files", "group_families", "group_agents"]].reset_index(drop=True)
