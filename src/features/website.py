"""Features for the website model: questions a customer can answer, with the same meaning in the data.

The same definitions build the training table (`from_home_credit`) and one website application
(`from_application`), so the model sees the same kind of values in both places. For example, the
form asks for whole years of age, so the training ages are rounded down to whole years too.

Left out on purpose:
- money amounts and income ratios: Home Credit uses another currency, and its files do not say
  whether income is monthly or yearly, so EGP values would give misleading results;
- region ratings: Home Credit's own ratings, with no Egyptian equivalent;
- ANNUITY_TO_CREDIT: it depends on Home Credit's pricing and loan terms, not only on the customer;
- time since the ID or the address registration changed: the rules for these differ by country;
- documents, work phone and other details of how Home Credit processed the application.

Matching is approximate where Home Credit does not define its categories exactly: grouped work
sectors and occupations, "House / apartment" for an owned home, and "Working" and "Commercial
associate" for private work. Document this limit wherever results are shown.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

NUMERIC = ["AGE", "YEARS_EMPLOYED", "PHONE_YEARS", "WORK_CITY_DIFFERS", "LIVE_CITY_DIFFERS"]

# Fixed category order: training and the website must encode every category in the same way.
CATEGORIES = {
    "INCOME_GROUP": ["private", "state", "pensioner"],
    "OCCUPATION": ["manager", "office", "tech", "health", "sales", "driver", "labourer", "low_skill",
                   "service", "security"],
    "SECTOR": ["self_employed", "trade", "industry", "construction", "transport", "government",
               "education", "health", "uniformed", "finance", "security", "hospitality",
               "agriculture", "other"],
    "EDUCATION": ["basic", "secondary", "incomplete", "university"],
    "FAMILY_STATUS": ["married", "single", "civil", "separated", "widowed"],
    "HOUSING": ["owned", "rented", "family", "other"],
    "CONTRACT": ["cash", "revolving"],  # always "cash" on the website
}
WEBSITE_FEATURES = [*NUMERIC, *CATEGORIES]

# Home Credit value -> group. Values that are not listed become missing (too few rows, or unknown).
INCOME_GROUP = {"Working": "private", "Commercial associate": "private", "Businessman": "private",
                "State servant": "state", "Pensioner": "pensioner"}
OCCUPATION = {
    "Managers": "manager",
    "Core staff": "office", "Accountants": "office", "Secretaries": "office", "HR staff": "office",
    "High skill tech staff": "tech", "IT staff": "tech",
    "Medicine staff": "health",
    "Sales staff": "sales", "Realty agents": "sales",
    "Drivers": "driver",
    "Laborers": "labourer",
    "Low-skill Laborers": "low_skill",
    "Cooking staff": "service", "Cleaning staff": "service", "Waiters/barmen staff": "service",
    "Private service staff": "service",
    "Security staff": "security",
}
SECTOR = {
    "Self-employed": "self_employed", "Construction": "construction", "Government": "government",
    "School": "education", "Kindergarten": "education", "University": "education",
    "Medicine": "health",
    "Military": "uniformed", "Police": "uniformed", "Security Ministries": "uniformed", "Emergency": "uniformed",
    "Bank": "finance", "Insurance": "finance",
    "Security": "security", "Hotel": "hospitality", "Restaurant": "hospitality", "Agriculture": "agriculture",
}
SECTOR_PREFIXES = {"Trade:": "trade", "Industry:": "industry", "Transport:": "transport"}
NOT_WORKING = "XNA"  # organisation type of people without a job
EDUCATION = {"Lower secondary": "basic", "Secondary / secondary special": "secondary",
             "Incomplete higher": "incomplete", "Higher education": "university", "Academic degree": "university"}
FAMILY_STATUS = {"Married": "married", "Single / not married": "single", "Civil marriage": "civil",
                 "Separated": "separated", "Widow": "widowed"}
HOUSING = {"House / apartment": "owned", "Rented apartment": "rented", "With parents": "family",
           "Municipal apartment": "other", "Office apartment": "other", "Co-op apartment": "other"}
CONTRACT = {"Cash loans": "cash", "Revolving loans": "revolving"}

HOME_CREDIT_COLUMNS = [
    "AGE_YEARS", "YEARS_EMPLOYED", "YEARS_SINCE_PHONE_CHANGE", "REG_CITY_NOT_WORK_CITY",
    "REG_CITY_NOT_LIVE_CITY", "NAME_INCOME_TYPE", "OCCUPATION_TYPE", "ORGANIZATION_TYPE",
    "NAME_EDUCATION_TYPE", "NAME_FAMILY_STATUS", "NAME_HOUSING_TYPE", "NAME_CONTRACT_TYPE",
]


def _sector(value):
    if not isinstance(value, str) or value == NOT_WORKING:
        return None
    for prefix, group in SECTOR_PREFIXES.items():
        if value.startswith(prefix):
            return group
    return SECTOR.get(value, "other")


def _half_years(values):
    """Round down to half years, as the form does."""
    return np.floor(values * 2) / 2


def _typed(table: pd.DataFrame) -> pd.DataFrame:
    """Fixed column order, number types and category lists."""
    for column in NUMERIC:
        table[column] = table[column].astype("float32")
    for column, categories in CATEGORIES.items():
        table[column] = pd.Categorical(table[column], categories=categories)
    return table[WEBSITE_FEATURES]


def from_home_credit(df: pd.DataFrame) -> pd.DataFrame:
    """Website features for rows of the Phase 2 feature table (needs HOME_CREDIT_COLUMNS)."""
    def group(column: str, mapping: dict) -> pd.Series:
        return df[column].astype(object).map(mapping)

    return _typed(pd.DataFrame({
        "AGE": np.floor(df["AGE_YEARS"]),
        # Stays missing for people without a job. abs() only removes the sign of -0.0.
        "YEARS_EMPLOYED": _half_years(df["YEARS_EMPLOYED"].abs()),
        "PHONE_YEARS": _half_years(df["YEARS_SINCE_PHONE_CHANGE"].abs()),
        "WORK_CITY_DIFFERS": df["REG_CITY_NOT_WORK_CITY"],
        "LIVE_CITY_DIFFERS": df["REG_CITY_NOT_LIVE_CITY"],
        "INCOME_GROUP": group("NAME_INCOME_TYPE", INCOME_GROUP),
        "OCCUPATION": group("OCCUPATION_TYPE", OCCUPATION),
        "SECTOR": df["ORGANIZATION_TYPE"].astype(object).map(_sector),
        "EDUCATION": group("NAME_EDUCATION_TYPE", EDUCATION),
        "FAMILY_STATUS": group("NAME_FAMILY_STATUS", FAMILY_STATUS),
        "HOUSING": group("NAME_HOUSING_TYPE", HOUSING),
        "CONTRACT": group("NAME_CONTRACT_TYPE", CONTRACT),
    }, index=df.index))


# ---------------------------------------------------------------- one website application

JOB_TO_INCOME_GROUP = {"government": "state", "private": "private", "freelance": "private",
                       "business": "private", "retired": "pensioner"}
SELF_EMPLOYED_JOBS = {"freelance", "business"}
EMPLOYEE_JOBS = {"government", "private"}


def from_application(app: dict) -> pd.DataFrame:
    """One-row feature table for a checked website application. A missing answer stays missing."""
    job = app["job"]
    working = job in EMPLOYEE_JOBS or job in SELF_EMPLOYED_JOBS
    sector = None
    if job in SELF_EMPLOYED_JOBS:
        sector = "self_employed"
    elif job in EMPLOYEE_JOBS:
        sector = app["sector"]
    return _typed(pd.DataFrame([{
        "AGE": app["age"],
        "YEARS_EMPLOYED": _half_years(app["years_employed"]) if working else np.nan,
        "PHONE_YEARS": _half_years(app["phone_years"]),
        # Home Credit stores 0 for people without a job.
        "WORK_CITY_DIFFERS": float(app["work_city_differs"]) if working else 0.0,
        "LIVE_CITY_DIFFERS": float(app["live_city_differs"]),
        "INCOME_GROUP": JOB_TO_INCOME_GROUP.get(job),
        "OCCUPATION": app["occupation"] if working else None,
        "SECTOR": sector,
        "EDUCATION": app["education"],
        "FAMILY_STATUS": app["family_status"],
        "HOUSING": app["housing"],
        "CONTRACT": "cash",
    }]))
