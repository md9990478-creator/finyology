"""Agent scores: each agent compared only with similar agents.

An agent's rate of flagged files is compared with the rate of its peers (same agent type, and an urban or
rural area). With few files, an agent's rate is pulled towards its peers' rate, so a small outlet is not
ranked high or low by chance. Each agent shows how many files its figure rests on and how sure it is.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import beta

from src.agentwatch.data import file_frame

MIN_FILES = 30  # below this, the agent is shown but not ranked
PRIOR_FILES = 50  # how many files' worth of weight the peers' rate gets
IGNORED_FOR_RATE = {"fraud_link_old"}  # weak signal: the number may have been reassigned
# Clause 7-11: the bank must prevent "material or repeated violations". A violation known at submission that
# happens this many times at one agent raises the agent to the top, however large the agent is.
REPEATED = 3
# These count in the rate only. Documents, failed identity checks, empty fields and typing slips in an ID also go
# wrong now and then at a sound agent, so a busy one reaches three by volume alone; what matters is a rate above
# its peers'.
NOT_REPEATABLE = IGNORED_FOR_RATE | {"document_overdue", "document_late", "identity_not_verified", "details_missing",
                                     "id_mismatch"}
SURE_WORSE = 0.95  # how sure we must be that an agent's rate is above its peers' to ask for a review


def agent_scores(tables: dict[str, pd.DataFrame], found: pd.DataFrame, compare_with: str = "similar") -> pd.DataFrame:
    """One row per agent. compare_with="all" compares every agent with all others (used only to show why peers matter)."""
    files = file_frame(tables)
    flagged = set(found.loc[~found["check"].isin(IGNORED_FOR_RATE), "file_id"])
    files["flagged"] = files["file_id"].isin(flagged)
    per = files.groupby("agent_id").agg(agent_type=("agent_type", "first"), files=("file_id", "size"),
                                        flagged=("flagged", "sum"), rural=("area_type", lambda s: (s == "rural").mean()))
    per["area"] = np.where(per["rural"] >= 0.5, "rural", "urban")
    per["peer_group"] = per["agent_type"] + " / " + per["area"] if compare_with == "similar" else "all agents"

    # Peers' rate without the agent itself; the overall rate if the agent has no peers.
    group = per.groupby("peer_group")[["files", "flagged"]].transform("sum")
    peer_files = group["files"] - per["files"]
    overall = per["flagged"].sum() / per["files"].sum()
    per["peer_rate"] = ((group["flagged"] - per["flagged"]) / peer_files.where(peer_files > 0)).fillna(overall).clip(lower=1e-4)
    per["peers"] = per.groupby("peer_group")["files"].transform("size") - 1

    a = PRIOR_FILES * per["peer_rate"] + per["flagged"]
    b = PRIOR_FILES * (1 - per["peer_rate"]) + per["files"] - per["flagged"]
    per["rate"] = per["flagged"] / per["files"]
    per["estimate"] = a / (a + b)  # the agent's rate, pulled towards its peers when it has few files
    per["low"], per["high"] = beta.ppf(0.05, a, b), beta.ppf(0.95, a, b)
    per["vs_peers"] = per["estimate"] / per["peer_rate"]
    per["prob_worse"] = beta.sf(per["peer_rate"], a, b)  # how sure we are that the agent's rate is above its peers'
    per["enough_files"] = per["files"] >= MIN_FILES

    # Context that is shown but not scored
    reasons = found[found["file_id"].isin(flagged)].merge(files[["file_id", "agent_id"]], on="file_id")
    per["main_reasons"] = reasons.groupby("agent_id")["check"].agg(
        lambda s: "; ".join(f"{c} ({n})" for c, n in s.value_counts().head(2).items()))
    fraud = tables["fraud_confirmed"]
    per["later_fraud_accounts"] = files[files["file_id"].isin(fraud["account_ref"])].groupby("agent_id").size()
    outlet_agent = tables["outlets"].set_index("outlet_id")["agent_id"]
    per["complaints"] = tables["complaints"]["outlet_id"].map(outlet_agent).value_counts()
    counts = reasons[~reasons["check"].isin(NOT_REPEATABLE)].groupby(["agent_id", "check"]).size()
    counts = counts[counts >= REPEATED].reset_index(name="n").sort_values("n", ascending=False)
    counts["text"] = counts["check"] + " (" + counts["n"].astype(str) + ")"
    per["repeated"] = counts.groupby("agent_id")["text"].agg("; ".join)  # empty when no agent repeats a violation
    per = per.fillna({"main_reasons": "", "repeated": "", "later_fraud_accounts": 0, "complaints": 0}).astype(
        {"later_fraud_accounts": int, "complaints": int})
    # Needs review: clearly worse than peers, or a repeated violation (clause 7-11). A person decides what follows.
    worse = per["enough_files"] & (per["prob_worse"] >= SURE_WORSE)
    per["needs_review"] = worse | (per["repeated"] != "")
    per["why"] = np.select([worse & (per["repeated"] != ""), worse, per["repeated"] != ""],
                           ["rate above peers; repeated violation", "rate above peers", "repeated violation"], "")
    per = per.drop(columns="rural").reset_index()
    return per.sort_values(["needs_review", "prob_worse", "vs_peers"], ascending=False).reset_index(drop=True)
