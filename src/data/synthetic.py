"""Synthetic Egyptian-style alternative data. Every column starts with SYN_.

WHY SYNTHETIC
    We have no Egyptian bank, wallet, telecom, or social-insurance data. These columns show how such
    data would plug into the platform (PLAN.md sections 6 and 7.1).

THE LINK TO DEFAULT IS DESIGNED, NOT DISCOVERED
    Each feature is generated from (a) real applicant attributes, for realism, and (b) the real TARGET
    label, with a strength we chose (SIGNAL below, in standard deviations of a hidden "good payer"
    score). Any accuracy gain from SYN_ features is therefore built in by us. Per decision 4, headline
    results use real data only; SYN_ features are a proof of concept for the demo.

AVAILABILITY FOLLOWS THE ROLLOUT (PLAN.md section 6)
    SYN_BANK_*    only for applicants with an account at the bank
    SYN_ALT_*     only when the applicant consents (wallet features also need a wallet)
    SYN_VERIFY_*  documents the applicant brings (social insurance record, receipts)
    A missing value means "not available". Consent is random here and is never a model input,
    because refusing consent must not lower anyone's score.

The ranges (months, counts, ratios) are plausible guesses, not Egyptian statistics.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.config import SEED

# Shift of the hidden "good payer" score for defaulters, in standard deviations.
SIGNAL = {
    "bank": 0.30,
    "wallet": 0.25,
    "bills": 0.45,
    "line": 0.20,
    "verify": 0.30,
    "informal": 0.30,
}
CONSENT_RATE = 0.85

SPEC = [
    {"column": "SYN_HAS_BANK_ACCOUNT", "group": "bank", "meaning": "Has an account at the bank", "available": "all", "designed link": "none (income type only)"},
    {"column": "SYN_BANK_SALARY_TRANSFER", "group": "bank", "meaning": "Salary (or pension) paid into the account", "available": "account holders", "designed link": "bank 0.30"},
    {"column": "SYN_BANK_MONTHS_ACTIVE", "group": "bank", "meaning": "Months since the account was opened", "available": "account holders", "designed link": "bank 0.30"},
    {"column": "SYN_BANK_BALANCE_MONTHS", "group": "bank", "meaning": "Average balance, in months of declared income", "available": "account holders", "designed link": "bank 0.30"},
    {"column": "SYN_BANK_INFLOW_REGULARITY", "group": "bank", "meaning": "Share of months with a salary-like inflow", "available": "account holders", "designed link": "bank 0.30"},
    {"column": "SYN_ALT_WALLET_MONTHS", "group": "alt (consent)", "meaning": "Months the mobile wallet has been active", "available": "consent and wallet", "designed link": "wallet 0.25"},
    {"column": "SYN_ALT_WALLET_TXN_PER_MONTH", "group": "alt (consent)", "meaning": "Wallet transactions per month", "available": "consent and wallet", "designed link": "wallet 0.25"},
    {"column": "SYN_ALT_WALLET_INFLOW_TO_INCOME", "group": "alt (consent)", "meaning": "Monthly wallet inflows / declared monthly income", "available": "consent and wallet", "designed link": "wallet 0.25"},
    {"column": "SYN_ALT_BILLS_ON_TIME_12M", "group": "alt (consent)", "meaning": "Electricity and mobile bills paid on time, last 12 months", "available": "consent", "designed link": "bills 0.45"},
    {"column": "SYN_ALT_LINE_YEARS", "group": "alt (consent)", "meaning": "Years the mobile line has existed", "available": "consent", "designed link": "line 0.20"},
    {"column": "SYN_VERIFY_INCOME_VERIFIED", "group": "verify", "meaning": "Income confirmed by social insurance record or salary certificate", "available": "all", "designed link": "verify 0.30"},
    {"column": "SYN_VERIFY_EMPLOYER_SIZE", "group": "verify", "meaning": "Employer size: none, small, medium, large", "available": "all", "designed link": "verify 0.15"},
    {"column": "SYN_VERIFY_INFORMAL_INSTALMENTS_PAID", "group": "verify", "meaning": "Paid receipts from shop instalment plans (0-4)", "available": "all", "designed link": "informal 0.30"},
    {"column": "SYN_VERIFY_ROSCA_REGULAR", "group": "verify", "meaning": "Pays a ROSCA (jam'iya) regularly", "available": "all", "designed link": "informal 0.30"},
]

SYN_FEATURES = [s["column"] for s in SPEC]
SYN_FLAGS = ["SYN_CONSENT_ALT_DATA", "SYN_HAS_WALLET"]  # bookkeeping only, never model inputs

EMPLOYER_SIZES = ["none", "small", "medium", "large"]


def _z(x) -> np.ndarray:
    x = np.asarray(x, dtype=float)
    return (x - np.nanmean(x)) / np.nanstd(x)


def _sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


def _logit(p):
    return np.log(p / (1.0 - p))


def _latent(rng, y, strength, covariate=None, weight=0.0) -> np.ndarray:
    """Hidden 'good payer' score: standard normal, optionally tied to a real covariate,
    shifted down by `strength` standard deviations for applicants who defaulted (the designed link)."""
    noise = rng.standard_normal(len(y))
    base = noise if covariate is None else weight * covariate + np.sqrt(1.0 - weight**2) * noise
    return base - strength * y


def _masked(values, available) -> np.ndarray:
    out = np.asarray(values, dtype=float).copy()
    out[~available] = np.nan
    return out


def generate_synthetic(df: pd.DataFrame, seed: int = SEED) -> pd.DataFrame:
    """Generate SYN_ columns for every row of df (output of engineer(); needs TARGET)."""
    rng = np.random.default_rng(seed)
    n = len(df)
    y = df["TARGET"].to_numpy(dtype=float)
    inc = df["NAME_INCOME_TYPE"].astype(str)
    age = df["AGE_YEARS"].to_numpy(dtype=float)

    # Real-attribute "stability" index, so synthetic behaviour also tracks age, income and tenure.
    stab = _z(
        0.5 * _z(age)
        + 0.3 * _z(np.log(df["AMT_INCOME_TOTAL"]))
        + 0.2 * _z(df["YEARS_EMPLOYED"].fillna(0))
    )
    is_state = (inc == "State servant").to_numpy()
    is_working = (inc == "Working").to_numpy()
    no_job = inc.isin(["Pensioner", "Unemployed", "Student", "Maternity leave"]).to_numpy()

    # Bank account data (rollout stage 1)
    p_account = inc.map({"State servant": 0.85, "Working": 0.55, "Commercial associate": 0.60,
                         "Pensioner": 0.70}).fillna(0.30).to_numpy()
    has_account = rng.random(n) < p_account
    l_bank = _latent(rng, y, SIGNAL["bank"], stab, 0.4)
    salary_transfer = rng.random(n) < _sigmoid(-0.4 + 1.0 * is_state + 0.4 * is_working - 1.0 * no_job + 0.8 * l_bank)
    months_active = np.clip(np.round(np.exp(3.3 + 0.35 * l_bank + 0.25 * rng.standard_normal(n))), 1, 240)
    balance_months = np.clip(np.exp(-1.0 + 0.45 * l_bank + 0.30 * rng.standard_normal(n)), 0, 12)
    inflow_regularity = _sigmoid(1.2 + 0.9 * l_bank + 0.3 * rng.standard_normal(n))

    # Consented alternative data (rollout stage 2)
    consent = rng.random(n) < CONSENT_RATE
    has_wallet = rng.random(n) < np.where(age < 35, 0.85, np.where(age < 55, 0.70, 0.40))
    wallet_ok = consent & has_wallet
    l_wallet = _latent(rng, y, SIGNAL["wallet"], stab, 0.3)
    wallet_months = np.clip(np.round(np.exp(3.0 + 0.40 * l_wallet + 0.30 * rng.standard_normal(n))), 1, 120)
    wallet_txn = np.clip(np.round(np.exp(2.6 + 0.30 * l_wallet + 0.40 * rng.standard_normal(n))), 0, 200)
    wallet_inflow = np.clip(np.exp(-1.2 + 0.40 * l_wallet + 0.50 * rng.standard_normal(n)), 0, 5)
    l_bills = _latent(rng, y, SIGNAL["bills"], stab, 0.2)
    bills_on_time = rng.binomial(12, _sigmoid(2.0 + 0.9 * l_bills))
    phone = df["YEARS_SINCE_PHONE_CHANGE"]
    l_line = _latent(rng, y, SIGNAL["line"], _z(phone.fillna(phone.median())), 0.4)
    line_years = np.clip(np.exp(1.6 + 0.5 * l_line), 0.1, 25)

    # Verification and informal repayment history (documents the applicant brings)
    p_verify = inc.map({"State servant": 0.90, "Pensioner": 0.90, "Working": 0.60,
                        "Commercial associate": 0.45}).fillna(0.30).to_numpy()
    income_verified = rng.random(n) < _sigmoid(_logit(p_verify) + 0.8 * _latent(rng, y, SIGNAL["verify"]))
    size_score = _latent(rng, y, SIGNAL["verify"] / 2, stab, 0.3) + 0.8 * is_state
    employer_size = np.select([size_score > 0.8, size_score > -0.3], ["large", "medium"], default="small").astype(object)
    employer_size[no_job] = "none"
    informal_paid = np.minimum(rng.poisson(np.exp(-0.9 + 0.5 * _latent(rng, y, SIGNAL["informal"]))), 4)
    rosca_regular = rng.random(n) < _sigmoid(-1.1 + 0.8 * _latent(rng, y, SIGNAL["informal"]))

    return pd.DataFrame({
        "SK_ID_CURR": df["SK_ID_CURR"].to_numpy(),
        "SYN_HAS_BANK_ACCOUNT": has_account.astype(float),
        "SYN_BANK_SALARY_TRANSFER": _masked(salary_transfer, has_account),
        "SYN_BANK_MONTHS_ACTIVE": _masked(months_active, has_account),
        "SYN_BANK_BALANCE_MONTHS": _masked(balance_months, has_account),
        "SYN_BANK_INFLOW_REGULARITY": _masked(inflow_regularity, has_account),
        "SYN_CONSENT_ALT_DATA": consent.astype(float),
        "SYN_HAS_WALLET": _masked(has_wallet, consent),  # known only with consent
        "SYN_ALT_WALLET_MONTHS": _masked(wallet_months, wallet_ok),
        "SYN_ALT_WALLET_TXN_PER_MONTH": _masked(wallet_txn, wallet_ok),
        "SYN_ALT_WALLET_INFLOW_TO_INCOME": _masked(wallet_inflow, wallet_ok),
        "SYN_ALT_BILLS_ON_TIME_12M": _masked(bills_on_time, consent),
        "SYN_ALT_LINE_YEARS": _masked(line_years, consent),
        "SYN_VERIFY_INCOME_VERIFIED": income_verified.astype(float),
        "SYN_VERIFY_EMPLOYER_SIZE": pd.Categorical(employer_size, categories=EMPLOYER_SIZES),
        "SYN_VERIFY_INFORMAL_INSTALMENTS_PAID": informal_paid.astype(float),
        "SYN_VERIFY_ROSCA_REGULAR": rosca_regular.astype(float),
    })
