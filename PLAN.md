# FinYology – Project Plan

This file is the map of the project: what we are building, what the final result looks like, and the phases to get there. Anyone joining the repo should start here, then read [README.md](README.md) for setup and [CLAUDE.md](CLAUDE.md) for the full context and working rules.

## Status

| Phase | What | Status |
|---|---|---|
| 0 | Setup: repo, environment, data download | Done |
| 1 | Data understanding (EDA) | Next |
| 2 | Features + synthetic alternative data | Not started |
| 3 | Models + evaluation | Not started |
| 4 | Explainability + fairness | Not started |
| 5 | Business case (bank terms) | Not started |
| 6 | Web app for loan officers | Not started |
| 7 | Presentation prep | Not started |

---

## 1. The problem

Problem statement #1 of the competition, word for word:

> A financial institutions trying to provide loan to clients with no credit history but unable to do so because he cannot get proper risk assessment. So how can we help banks have a proper risk assessment platform to extend loans to clients with no credit history?

In short: banks rely on credit-bureau history (I-Score in Egypt). Applicants without that history get rejected or priced badly, even though most of them would repay.

## 2. Our answer

A **risk assessment platform** for applicants with no credit history. For each applicant it:

1. estimates the **probability of default (PD)** from application data and alternative data (only with the customer's consent),
2. turns the PD into a **score and a risk band (A–E)**,
3. suggests a **decision** (approve / review / decline) and a **credit limit**,
4. explains **why**, in plain language (top reasons behind the score),
5. records every decision in an **audit log** and monitors **fairness** across customer groups.

The problem statement asks for a *platform*, so the working web app is a core part of the solution, not an extra.

## 3. What the final result looks like

### The web app

The final product is a **web app built with Streamlit**: a loan officer opens it in the browser. For the demo it runs on our laptop, so it works without internet. A public link (Streamlit Community Cloud) is optional and can only use synthetic sample data, never the Home Credit data.

| Page | What the loan officer sees |
|---|---|
| **Applicant assessment** | Pick a sample applicant or enter data. Get score, risk band, PD, suggested decision and limit, and the top reasons. Can override the decision with a comment. |
| **Portfolio & cut-off simulator** | A slider for the approval cut-off. Shows approval rate, expected default rate, and expected loss as the cut-off moves. |
| **Fairness & monitoring** | Approval and default rates by gender, age band, and region, with disparity flags. |
| **Audit log** | Every decision: time, model version, inputs used, score, reasons, and any officer override. |

Illustrative sketch of the main page (all numbers are made up):

```
+----------------------------------------------------------------------+
| FinYology - Applicant assessment                                     |
+---------------------------+------------------------------------------+
| Applicant                 |  Risk band: B (low-medium)               |
| [ select or enter data ]  |  Score: 642        PD: 6.1%              |
|                           |                                          |
| Income, employment,       |  Suggested decision: APPROVE             |
| family, documents ...     |  Suggested limit:    EGP 40,000          |
|                           |                                          |
| [x] Customer consents to  |  Why this result                         |
|     alternative data use  |   + Pays bills on time (12 of 12 months) |
|                           |   + 4 years with current employer        |
| [ Assess ]                |   - Short mobile-wallet history          |
|                           |                                          |
|                           |  [ Override ]   [ Log decision ]         |
+---------------------------+------------------------------------------+
```

### Other deliverables

- Notebooks for each phase (`notebooks/01_eda` to `04_explainability`) with outputs saved.
- Evaluation report: model metrics overall and on the no-credit-history segment.
- Explainability and fairness report.
- Business case in bank terms (approval rate, default rate, expected loss).
- Architecture diagram (below) and a model card (data sources, assumptions, limitations).
- Presentation deck for the professor and the bank committee (made outside this repo).

## 4. Architecture

```mermaid
flowchart LR
    A["Application data<br/>(Home Credit, real)"] --> F["Feature pipeline"]
    B["Alternative data<br/>(synthetic, needs consent)"] --> F
    F --> M["Risk model<br/>scorecard + LightGBM"]
    M --> P["PD, score, risk band"]
    P --> D["Policy rules<br/>decision + credit limit"]
    M --> X["Explanations<br/>SHAP reason codes"]
    D --> UI["Loan officer web app"]
    X --> UI
    UI --> L[("Audit log")]
    L --> FM["Fairness & monitoring page"]
```

## 5. Data

| Source | Real or synthetic | In git? |
|---|---|---|
| [Home Credit Default Risk](https://www.kaggle.com/competitions/home-credit-default-risk) (Kaggle) | Real, public, anonymized | **No.** Too large for GitHub, and Kaggle rules govern sharing. Each member downloads it with `python -m src.data.download` (see README). |
| Egyptian alternative-data features (mobile wallet, bill payments, income stability) | **Synthetic**, generated by our code | No. Regenerated from a fixed seed. Every synthetic column is prefixed `SYN_`. |

**Our definition of "no credit history" (thin-file):** an applicant with no record at all in `bureau.csv`. Code: `thin_file_mask()` in `src/data/load.py`.

First numbers (from the Phase 0 check of `application_train.csv`):

| | |
|---|---|
| Applicants | 307,511 |
| Default rate | 8.07% |
| Thin-file applicants | 44,020 (14.3%) |
| Default rate, thin-file vs with history | 10.12% vs 7.73% |

About 90% of thin-file applicants repaid. A lender that rejects all of them loses many good customers. That is the gap this project addresses.

## 6. How this would work in Egypt

The model is the easy part. The first question a bank will ask is **where the data comes from, legally, for applicants with no credit history**. Our answer is a staged rollout. Anything marked *(verify)* must be checked against official sources before it goes into slides.

**Positioning: we complement I-Score, we do not replace it.** The bank checks I-Score first as usual. Our platform is used only when I-Score has no record for the applicant.

```mermaid
flowchart LR
    A["Loan application"] --> I{"I-Score record?"}
    I -- "Yes" --> N["Bank's usual credit process"]
    I -- "No" --> F["FinYology assessment"]
    F --> D["Decision + reasons<br/>logged for audit"]
```

### Rollout stages

| Stage | Who | Data used | Why this order |
|---|---|---|---|
| **1. Pilot** | The bank's own customers who have an account but never had a loan ("banked but credit-invisible") | Application form + the bank's own account data: salary transfers, inflows and outflows, balance stability | The bank already holds this data, so no new data-sharing agreement is needed |
| **2. Expand** | New customers with no bank history | Stage 1 data + alternative data shared **with the customer's explicit consent**: mobile-wallet activity, telecom and utility bill payments | Needs consent flows and agreements with data providers. Candidate route: the CBE fintech regulatory sandbox *(verify)* |
| **3. Scale** | All thin-file applicants | Stage 2 data + repayment results of the loans we approve, used to retrain the model | Shrinks the reject-inference gap over time |

### Consent and data protection

Which rules apply depends on **who holds the data**. Everything in this table is *(verify)* before it goes into slides. The details and sources are in `.claude/skills/egypt-lending/references/data-protection.md`.

| Data | Held by | Rules that apply |
|---|---|---|
| Application form and the bank's own account data (stage 1) | The bank | CBE rules on customer data, and banking confidentiality under Law No. 194 of 2020. The Personal Data Protection Law (Law No. 151 of 2020) reportedly **does not apply** to personal data held by the CBE and entities it supervises (Art. 3). |
| Telecom and utility bill payments (stage 2) | Non-bank companies | The Personal Data Protection Law applies to the data source: explicit consent, and financial data counts as sensitive. Its executive regulations (reported as Ministerial Decision No. 816 of 2025) are in force since about November 2026. |

What our design does, whichever rule applies:

- Alternative data is used only with explicit, recorded consent (consent checkbox + audit log in the web app).
- Refusing consent never blocks an application: the model still works on application and bank data alone.
- Collect only what the model needs; the customer can be told the reasons behind a decision.
- The demo runs locally, so no personal data is sent outside Egypt. Transfers abroad would need a licence from the Personal Data Protection Center.

Safe wording for slides: "Alternative data is used only with the customer's explicit, recorded consent, in line with CBE data rules for banks and the Personal Data Protection Law for third-party data providers."

### Risks we state upfront

- **Digital exclusion:** people without a mobile wallet or smartphone must not be shut out again. The model also works on application and bank data alone (consent not given → no alternative data).
- **Proxy discrimination:** alternative data can correlate with gender or region, so fairness is monitored on every release.
- **Proxy data:** our demo uses Home Credit (not Egyptian) and synthetic features. The numbers show that the method works, not how it performs on Egyptian customers. A pilot on real bank data is the required next step.

---

## 7. Phases

Each phase lists its goal, tasks, and output. Owners are assigned by the team (see section 9).

### Phase 0 – Setup ✅

- [x] Repo structure, `.gitignore`, pinned `requirements.txt`, global seed in `src/config.py`
- [x] Python 3.12 virtual environment
- [x] Home Credit download script (`src/data/download.py`) and data downloaded locally
- [x] Data loading helpers and thin-file definition (`src/data/load.py`)
- [x] First sanity check of the data

### Phase 1 – Data understanding (EDA)

**Goal:** understand the data and the thin-file segment well enough to make the open decisions (section 8).

- [ ] Target balance and data-quality issues (missing values, placeholder values such as `DAYS_EMPLOYED`, `CODE_GENDER = XNA`, income outliers)
- [ ] Thin-file vs. applicants with history: size, default rate, profile (age, income, employment, income type, education)
- [ ] Default rate by key attributes (age band, income type, education, employment length, region rating, contract type)
- [ ] `EXT_SOURCE_1/2/3`: missing rates per segment and predictive power (input for decision 2)
- [ ] Preview of sensitive attributes (gender, age band) for the fairness work

**Output:** `notebooks/01_eda.ipynb`, figures in `reports/figures/`, a short findings summary.

### Phase 2 – Features + synthetic alternative data

**Goal:** a model-ready table that uses only what a lender has at application time, without a bureau record.

- [ ] Clean the application data (placeholders, categories, missing values)
- [ ] Applicant features: ratios such as credit/income, annuity/income, employment length/age
- [ ] Synthetic data generator (`src/data/synthetic.py`), in two groups that match the rollout stages (section 6): **bank account data** (salary transfers, balance stability) and **consented alternative data** (mobile-wallet activity, bill-payment regularity, telecom tenure). Generation logic documented, fixed seed, `SYN_` prefix
- [ ] WoE/IV binning for the scorecard
- [ ] Train / validation / test split, stratified, fixed seed

**Output:** `notebooks/02_features.ipynb`, `src/features/`, `src/data/synthetic.py`, tables in `data/processed/` (not in git).

### Phase 3 – Models + evaluation

**Goal:** a calibrated PD model, compared against a bank-style baseline.

- [ ] Baseline: logistic regression scorecard (WoE), converted to points
- [ ] Main model: LightGBM with class weights and early stopping
- [ ] Calibration, so PDs can be used for expected loss
- [ ] Metrics: ROC-AUC, Gini, KS, precision/recall at cut-offs, calibration curve, **overall and on the thin-file segment**
- [ ] Compare variants: with / without `EXT_SOURCE`, with / without synthetic features
- [ ] Risk bands A–E with a PD range for each band

**Output:** `notebooks/03_modeling.ipynb`, `src/models/`, saved models in `models/` (not in git), metrics in `reports/`.

### Phase 4 – Explainability + fairness

**Goal:** every decision can be justified, and we can show the model treats groups fairly.

- [ ] SHAP global importance (what drives the model overall)
- [ ] Per-applicant reason codes in plain language
- [ ] Fairness: approval and default rates by gender, age band, region; disparity ratios. Gender is never a model input
- [ ] Known limitations written down: reject inference (we only see approved loans), proxy dataset, synthetic features

**Output:** `notebooks/04_explainability.ipynb`, `src/explain/`, explainability and fairness report in `reports/`.

### Phase 5 – Business case

**Goal:** translate model results into the numbers a bank committee cares about.

- [ ] Cut-off curve: approval rate vs. expected default rate
- [ ] Expected loss = PD × LGD × EAD (LGD is a stated assumption)
- [ ] Headline: share of thin-file applicants that can be approved at a given default rate, vs. rejecting everyone without history
- [ ] Credit-limit rule based on income and risk band (a policy rule, not ML)

**Output:** business case report and figures in `reports/`.

### Phase 6 – Web app

**Goal:** the platform from section 3, running reliably on a laptop.

- [ ] Applicant assessment page
- [ ] Portfolio & cut-off simulator page
- [ ] Fairness & monitoring page
- [ ] Audit log (local SQLite file) with officer overrides
- [ ] Consent checkbox: alternative data is used only when ticked
- [ ] Runs offline from the saved model and sample applicants

**Output:** `src/app/`, started with `streamlit run src/app/main.py`.

### Phase 7 – Presentation prep

- [ ] Architecture diagram and model card
- [ ] "How this works in Egypt" slides from section 6: I-Score positioning, rollout stages, consent
- [ ] Verify every regulatory claim from official sources (CBE, fintech sandbox, Personal Data Protection Law No. 151 of 2020) before it goes into slides
- [ ] Prepared answers for expected questions: where the data comes from in Egypt, reject inference, synthetic data, `EXT_SOURCE`, fairness, digital exclusion
- [ ] Demo script and rehearsal
- [ ] Deck (made outside this repo)

---

## 8. Open decisions (need team approval)

| # | Decision | Proposal | Evidence so far |
|---|---|---|---|
| 1 | Definition of "no credit history" | No record in `bureau.csv`, and the model never uses bureau features | Simulates a bank that cannot see I-Score for the applicant |
| 2 | `EXT_SOURCE_1/2/3` (strongest features in the dataset, origin unknown) | Report the model with and without them; the main story uses the version without the bureau-linked ones | `EXT_SOURCE_3` is missing for 96.9% of thin-file applicants vs 19.8% overall, so it looks tied to bureau data. `EXT_SOURCE_2` is present for almost everyone |
| 3 | LightGBM or XGBoost | LightGBM: faster on a laptop, similar quality | – |
| 4 | Role of synthetic data | Shown as a proof of concept of how alternative data plugs in; headline numbers come from real Home Credit data only | We design the link between synthetic features and default ourselves, so their "gain" is not a finding |
| 5 | First customer segment for a real pilot | The bank's own account holders who never had a loan (section 6, stage 1) | The bank already holds their data, so this is the most realistic starting point |

## 9. Team and roles

| Track | Covers | Owner |
|---|---|---|
| Data & features | Phases 1–2, synthetic generator | **[TODO]** |
| Modeling & evaluation | Phase 3 | **[TODO]** |
| Explainability, fairness & compliance | Phase 4, regulatory checks | **[TODO]** |
| Web app, business case & presentation | Phases 5–7 | **[TODO]** |

Team: Mohamed Soliman (leader), Loay Ayman, Ahmed Mamdouh, Abdelrahman Hossam.

## 10. Timeline

Deadlines are **[TODO]**: internal presentation ____ ; bank committee ____.

Milestones, in order:

1. **M1 – End-to-end skeleton:** baseline model plus a bare app page that scores one applicant. Proves the whole pipeline works early.
2. **M2 – Main model:** LightGBM with reason codes shown in the app.
3. **M3 – Complete platform:** fairness page, business case, audit log, polish.
4. **M4 – Ready to present:** deck, demo script, rehearsal.

## 11. How we work

- Work on a branch per task (for example `eda-thin-file`), then open a pull request into `main` and have one teammate review it.
- Never commit data, model files, or tokens; `.gitignore` already excludes them.
- Use `SEED` from `src/config.py` everywhere so results are reproducible.
- Code, comments, and docs in English.
