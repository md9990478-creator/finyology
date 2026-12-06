# FinYology – Project Plan

This file is the map of the project: what we are building, what the final result looks like, and the phases to get there. Anyone joining the repo should start here, then read [README.md](README.md) for setup and [CLAUDE.md](CLAUDE.md) for the full context and working rules.

## Status

| Phase | What | Status |
|---|---|---|
| 0 | Setup: repo, environment, data download | Done |
| 1 | Data understanding (EDA) | Done; findings in `notebooks/01_eda.ipynb` (team to review decisions 1-2) |
| 2 | Features + synthetic alternative data | Done; pipeline `python -m src.features.build`, checks in `notebooks/02_features.ipynb` |
| 3 | Models + evaluation | Done except risk bands A-E; results in `notebooks/03_modeling.ipynb` |
| 4 | Explainability + fairness | In progress: fairness reviews of both models done (`notebooks/04_fairness.ipynb`), and decision 10 applied. Explainability is next |
| 5 | Business case (bank terms) | Not started |
| 6 | Web app for loan officers | Working prototype (customer and employee pages); final app not started (decision 9) |
| 7 | Presentation prep | Not started |

---

## 1. The problem

Problem statement #1 of the competition, word for word:

> A financial institutions trying to provide loan to clients with no credit history but unable to do so because he cannot get proper risk assessment. So how can we help banks have a proper risk assessment platform to extend loans to clients with no credit history?

In short: banks rely on credit-bureau history (I-Score in Egypt). Applicants without that history get rejected or priced badly, even though most of them would repay. I-Score's database covers about **14.5 million citizens**, out of roughly 70 million adults (I-Score's CEO, Nov 2026; an attributed estimate, not an official count).

## 2. Our answer

A **risk assessment platform** for applicants whose I-Score enquiry succeeds but **returns no file** (a verified no-hit). For each applicant it:

1. estimates the **probability of default (PD)** from application data, the bank's own account data, and alternative data (only with the customer's consent),
2. turns the PD into a **score and a risk band (A–E)**,
3. **recommends** a decision (approve / review / decline) that a **loan officer confirms or overrides**, and a **credit limit** that respects the CBE instalment cap (50% of monthly income),
4. explains **why**, in plain language (top reasons behind the score), and what would improve the result,
5. proposes **how to make the loan safer**: loan options within the cap, and conditions such as a smaller first loan, salary deduction, or a guarantor (section 7),
6. records every decision in an **audit log**, monitors **fairness** and **model performance** the way CBE rules for scoring models expect (section 6), and flags **early-warning signs** after the loan is paid out.

The problem statement asks for a *platform*, so the working web app is a core part of the solution, not an extra.

## 3. What the final result looks like

### The web app

The final product is a **web app built with Streamlit**: a loan officer opens it in the browser. For the demo it runs on our laptop, so it works without internet. A public link (Streamlit Community Cloud) is optional and can only use synthetic sample data, never the Home Credit data.

| Page | What the loan officer sees |
|---|---|
| **Applicant assessment** | Pick a demo persona or enter data. See the I-Score result, score, risk band, PD, recommendation, suggested limit, affordability check (instalment vs. the 50% cap), loan options within the cap, risk-mitigation conditions, the top reasons, and "what would improve this result". The officer confirms or overrides with a comment. |
| **Portfolio & cut-off simulator** | A slider for the approval cut-off. Shows approval rate, expected default rate, and expected loss as the cut-off moves. |
| **Fairness, monitoring & model governance** | Approval and default rates by gender, age band, and region, with disparity flags. Model version, validation status, and model performance against portfolio quality, with a quarterly summary export. |
| **Audit log** | Every decision: time, I-Score result, model version, inputs used, score, reasons, conditions, and the officer's final decision or override. |
| **Early warning** (stretch goal) | Simulated loans after disbursement, with alerts when wallet inflows drop or a bill or instalment is late. |

Illustrative sketch of the main page (all numbers are made up):

```
+----------------------------------------------------------------------+
| FinYology - Applicant assessment                                     |
+---------------------------+------------------------------------------+
| Applicant                 |  I-Score: no file found (verified)       |
| [ select or enter data ]  |  Risk band: B (low-medium)               |
|                           |  Score: 642        PD: 6.1%              |
| Income, employment,       |                                          |
| family, documents ...     |  Recommendation: APPROVE (officer review)|
|                           |  Suggested limit:    EGP 40,000          |
| [x] Customer consents to  |  Affordability: 31% of income (cap 50%)  |
|     alternative data use  |  Condition: salary deduction or guarantor|
|                           |  Why this result                         |
| [ Assess ]                |   + Pays bills on time (12 of 12 months) |
|                           |   + 4 years with current employer        |
|                           |   - Short mobile-wallet history          |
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
    F --> M["Risk model<br/>scorecard + gradient boosting"]
    M --> P["PD, score, risk band"]
    P --> D["Policy rules<br/>decision, limit, loan options,<br/>risk-mitigation conditions"]
    M --> X["Explanations<br/>SHAP reason codes"]
    D --> UI["Loan officer web app"]
    X --> UI
    UI --> O["Officer decision<br/>confirm or override"]
    O --> L[("Audit log")]
    L --> FM["Fairness, monitoring &<br/>model governance page"]
    L --> EW["Early warning<br/>after disbursement (stretch)"]
```

## 5. Data

| Source | Real or synthetic | In git? |
|---|---|---|
| [Home Credit Default Risk](https://www.kaggle.com/competitions/home-credit-default-risk) (Kaggle) | Real, public, anonymized | **No.** Too large for GitHub, and Kaggle rules govern sharing. Each member downloads it with `python -m src.data.download` (see README). |
| Egyptian alternative-data features (mobile wallet, bill payments, income stability) | **Synthetic**, generated by our code | No. Regenerated from a fixed seed. Every synthetic column is prefixed `SYN_`. |

**Our definition of "no credit history" (thin-file):** an applicant with no record at all in `bureau.csv`. Code: `thin_file_mask()` in `src/data/load.py`.

In a real Egyptian bank, the equivalent is a **verified no-hit**: the I-Score enquiry succeeds and returns no file. An identity mismatch, a failed enquiry, or a thin existing file are different cases and stay out of this workflow.

First numbers (from the Phase 0 check of `application_train.csv`):

| | |
|---|---|
| Applicants | 307,511 |
| Default rate | 8.07% |
| Thin-file applicants | 44,020 (14.3%) |
| Default rate, thin-file vs with history | 10.12% vs 7.73% |

About 90% of thin-file applicants repaid. A lender that rejects all of them loses many good customers. That is the gap this project addresses.

## 6. How this would work in Egypt

The model is the easy part. The first question a bank will ask is **where the data comes from, legally, for applicants with no credit history**. Our answer is a staged rollout. The facts below come from the `egypt-lending` skill (`.claude/skills/egypt-lending/`), which labels how far each one has been verified. Anything marked *(verify)* must be checked against the official source before it goes into slides.

**Positioning: we complement I-Score, we do not replace it.** The bank runs its I-Score enquiry as usual. Our platform is used only when the enquiry succeeds and **returns no file**.

```mermaid
flowchart LR
    A["Loan application"] --> I{"I-Score enquiry"}
    I -- "File found" --> N["Bank's usual credit process"]
    I -- "Verified no-hit" --> F["FinYology assessment"]
    I -- "Error or identity mismatch" --> R["Resolve first"]
    F --> O["Loan officer reviews<br/>recommendation + reasons"]
    O --> D["Decision logged for audit"]
```

### Regulators have opened this door, for specific products

- **CBE, April 2021:** mobile-wallet loans (up to EGP 5,000, at most one year) may use alternative data and digital scoring for people with no loan or card history. The bank needs a risk and loss strategy and must test and revise the model periodically.
- **CBE, 22 Feb 2021:** alternative data through digital scoring models for micro and small enterprises (turnover up to EGP 20m), under six governance controls (see "Model governance" below).
- **FRA Decision 2863 of 2026:** consumer finance companies must obtain an I-Score behavioural score based on alternative data from 1 Apr 2027, once the bureau's system is ready.

Neither CBE rule covers ordinary branch personal loans. So we pitch a **pilot under the bank's governance**, not a claim that no-file personal lending is already permitted.

### Rollout stages

| Stage | Who | Data used | Why this order |
|---|---|---|---|
| **1. Pilot** | The bank's own customers who have an account but never had a loan and return a verified I-Score no-hit ("banked but credit-invisible") | Application form + the bank's own account data: salary transfers, inflows and outflows, balance stability | The bank already holds this data, so no new data-sharing agreement is needed. Banque Misr already estimates income from account data, so the idea is familiar to banks. Route: a pilot with the bank as sponsor, possibly through the CBE regulatory sandbox, which accepts applications from banks |
| **2. Expand** | New customers with no bank history | Stage 1 data + alternative data shared **with the customer's explicit consent**: mobile-wallet activity, telecom and utility bill payments | **Consent alone is not a data feed.** Each source needs a named provider, the fields shared, a purpose, a retention period, and a technical interface. Wallet data sits with the bank that issues the wallet, not the telecom brand. |
| **3. Scale** | All thin-file applicants | Stage 2 data + repayment results of the loans we approve, used to retrain the model | Shrinks the reject-inference gap over time |

### Consent and data protection

Which rules apply depends on **who holds the data**. The details and sources are in `.claude/skills/egypt-lending/references/data-protection.md`. The article and decree numbers below come from the ChatGPT research report and still need a check against the Gazette text *(verify)*.

| Data | Held by | Rules that apply |
|---|---|---|
| Application form and the bank's own account data (stage 1) | The bank | Banking secrecy under Law No. 194 of 2020 (Art. 140 ff.) and CBE rules. The Personal Data Protection Law (Law No. 151 of 2020) **does not apply** to personal data held by the CBE and entities it supervises (issuing law Art. 3(6)). |
| Mobile-wallet data | The bank that issues the wallet | Banking secrecy at that bank. If it is not our bank, we need an agreement with it. |
| Telecom and utility bill payments (stage 2) | Non-bank companies | The Personal Data Protection Law applies to the data source: explicit consent, and financial data counts as sensitive. Its executive regulations (Ministerial Decision No. 816 of 2025) took effect on 2 Nov 2025, and the one-year compliance window ended in early Nov 2026. |

What our design does, whichever rule applies:

- Alternative data is used only with explicit, recorded consent (consent checkbox + audit log in the web app).
- Refusing consent never blocks an application: the model still works on application and bank data alone.
- Collect only what the model needs; the customer can be told the reasons behind a decision.
- The demo runs locally, so no personal data is sent outside Egypt. Transfers abroad would need a licence from the Personal Data Protection Center.

Safe wording for slides: "Alternative data is used only with the customer's explicit, recorded consent, in line with banking secrecy and CBE rules for bank-held data, and the Personal Data Protection Law for third-party data providers."

### Model governance (mirrors the CBE's controls)

The CBE's 22 Feb 2021 circular on alternative-data scoring models is the closest official template for governing a model like ours. We map each of its controls to something we build or propose:

| CBE control | Our equivalent |
|---|---|
| Board-approved policy and procedures for the models, reviewed periodically | Model card plus a short model policy for the bank to approve |
| Test, evaluate, and adjust the model periodically; review performance and inputs against portfolio quality | Phase 3 evaluation, plus the monitoring page tracking performance and input drift |
| Independent validation, with a report to the CBE at first use | Our validation report (Phases 3-4). In a real pilot, an independent validator |
| Notify the CBE when the bank starts using the model | Part of the pilot plan, done by the bank |
| Strategy for expected risks and losses, and the expected NPL ratio | Phase 5 business case |
| Quarterly portfolio statement with its NPL ratio | Quarterly summary export from the monitoring page |

The platform gives **recommendations, not automatic decisions**: a loan officer confirms or overrides each one with a comment. Reason codes also support the customer's right to know why they were rejected, where possible (CBE bank customer-protection instructions, 2019).

### Risks we state upfront

- **Digital exclusion:** people without a mobile wallet or smartphone must not be shut out again. The model also works on application and bank data alone (consent not given → no alternative data).
- **Proxy discrimination:** alternative data can correlate with gender or region, so fairness is monitored on every release.
- **Proxy data:** our demo uses Home Credit (not Egyptian) and synthetic features. The numbers show that the method works, not how it performs on Egyptian customers. A pilot on real bank data is the required next step.
- **We are not first to market:** I-Score (with Synapse Analytics), MNT-Halan, valU, Contact with e& money, and Banque Misr already use alternative data or AI scoring. Our difference: verified no-hits inside a bank's credit workflow, reason codes, fairness monitoring, CBE-style model governance, and an audit trail.
- **Overstating regulation:** the CBE permissions so far are product-specific, so we never say general no-file lending is already approved.

---

## 7. Managing the risk: before and after the loan

Bills and wallet activity show that someone is **regular**. They do not prove the person can **afford** the instalment, and they do not protect the bank if payments stop. So the platform does three things: it learns more about the applicant, designs a safer loan, and watches for trouble after the money is paid out.

### 7.1 More signals about the applicant (before the loan)

| Signal group | Examples | Why it matters | Source in a real bank | In our demo |
|---|---|---|---|---|
| **Income and job verification** (the biggest unknown for cash-paid workers) | Social insurance record (برنت تأمينات), salary certificate, employer's commercial registration, size, and sector | Proves capacity to pay, not just regularity | Documents from the applicant; government data (I-Score is developing tools on government-obligation data) | Synthetic: `SYN_income_verified`, `SYN_employer_size`. Real Home Credit fields: `ORGANIZATION_TYPE`, `DAYS_EMPLOYED`, `FLAG_DOCUMENT_*` |
| **Informal repayment history** | Paid receipts from shop instalments, regular ROSCA (جمعية) payments, rent paid on time | Shows payment discipline that I-Score cannot see | Documents uploaded by the applicant; patterns in wallet data | Synthetic: `SYN_informal_instalments_paid`, `SYN_rosca_regular` |
| **Deeper wallet behaviour** | Salary-like inflows on a fixed date, balance left at month end, spending vs. income | Capacity and buffer, not just activity | The bank that issues the wallet, with consent | Synthetic `SYN_wallet_*` features |
| **Stability** | Years at the same address, home owned or rented, dependents, phone number stability, other declared obligations | Stable lives repay more reliably | Application form, telecom data with consent | Real Home Credit fields: `NAME_HOUSING_TYPE`, `CNT_FAM_MEMBERS`, `DAYS_REGISTRATION`, `DAYS_LAST_PHONE_CHANGE` |

**Data we will not use, even if available:** phone contacts, social media, photos, and location history. They intrude on privacy, and in other markets lenders have used them to shame late payers in front of their families. Gender and religion are never model inputs.

### 7.2 Making the loan safer (risk-mitigation plan)

The platform recommends **how** to lend, not just whether to lend. These are the tools:

- **Start small, then grow (graduated lending):** a smaller first loan, with a larger limit unlocked after 6 on-time instalments. This is the strongest tool for applicants with no history, and the same logic as the CBE's EGP 5,000 cap on wallet loans.
- **Deduction at source:** salary transfer to the bank, or the employer deducts the instalment from the salary.
- **Guarantor** with a good I-Score record.
- **Cash collateral** (deposit or certificates) where the applicant has it.
- **Credit life insurance** in the bank's favour, common for personal loans.
- **Risk-based pricing:** a higher-risk band pays a higher rate, so expected loss is covered.

Default plan per risk band (a policy table the bank can edit):

| Band | Recommendation |
|---|---|
| A | Approve, no extra conditions |
| B | Approve with salary transfer or deduction at source |
| C | Smaller first loan (graduated), or a guarantor |
| D | Full manual review |
| E | Decline, with reasons and "what would improve this result" |

Legal instruments (such as promissory notes or cheques) and payroll-deduction arrangements have their own rules. Check them against the bank's policy before they go into slides *(verify)*.

The graduated path also **builds a credit history**: the bank reports the loan to I-Score, so the customer leaves the "no file" group. That is an inclusion result we can measure.

### 7.3 After the loan: early warning and collections

- **Early-warning signals:** wallet inflows drop sharply, a bill is paid late, an instalment is close to its due date with no funds. The platform alerts the officer **before** a payment is missed. Reminders go to the customer before each due date.
- **Response ladder:**
  1. reminder;
  2. contact and restructure (better for the bank than a default);
  3. late payments reported to I-Score, which now hurts the customer's new credit file (a strong incentive);
  4. legal steps under the bank's policy, as a last resort.
- **Demo scope:** a simulated early-warning view is a stretch goal (idea 10 in section 8).

## 8. Ideas to strengthen the project (proposals for the team)

The team picks which ideas to build. "Must" means we propose it for the demo; "Should" if time allows; "Could" and "Future" are for the pitch or later.

| # | Idea | What it adds | Effort | Priority |
|---|---|---|---|---|
| 1 | **Loan options within the cap:** an automatic table of amount and tenor combinations that keep the instalment under the 50% cap | Turns "too big" into an offer instead of a rejection | Low | Must |
| 2 | **"What would improve your result":** the smallest change that turns a decline into an approval (smaller amount, longer tenor, salary transfer, verified income) | Actionable, fair, and supports the customer's right to know why | Medium | Must |
| 3 | **Risk-mitigation plan per band** (section 7.2) | From "how risky" to "how we manage it" | Low | Must |
| 4 | **Demo personas:** 5-6 fictional applicants covering approve, conditional, graduated, decline, no consent, and bureau error | A reliable, story-driven live demo | Low | Must |
| 5 | **Income estimation from wallet inflows**, cross-checked against declared income | Catches over-declared income; the same idea Banque Misr uses with account data | Medium | Should |
| 6 | **Profit view per band:** interest income − expected loss − cost of funds (CBE policy rate) − operating cost | Speaks the bank's language: risk-adjusted return, not just accuracy | Low | Should |
| 7 | **Stress test:** sliders for PD × 1.5 and interest rate +2 points, showing affordability and expected loss | Shows prudence, a favourite of risk committees | Low | Should |
| 8 | **Drift monitoring (PSI)** on the governance page | A concrete version of the CBE's "periodic review" control | Low | Should |
| 9 | **Arabic customer-facing text:** a decision letter or SMS with reasons, plus Arabic labels in the app | Fits an Egyptian bank and its customers | Medium | Should |
| 10 | **Early-warning view** (section 7.3), simulated | Shows risk management after disbursement | Medium | Could |
| 11 | **Inclusion metric:** how many no-hit customers end up with a positive I-Score file after the graduated path | The social-impact story, in numbers | Low | Should |
| 12 | **Learn-from-pilot design:** in a real pilot, a small, capped number of approvals just below the cut-off, to learn about people the model would reject | Reduces reject-inference bias over time | - | Future (pilot design) |

---

## 9. Phases

Each phase lists its goal, tasks, and output. Owners are assigned by the team (see section 11).

### Phase 0 – Setup ✅

- [x] Repo structure, `.gitignore`, pinned `requirements.txt`, global seed in `src/config.py`
- [x] Python 3.12 virtual environment
- [x] Home Credit download script (`src/data/download.py`) and data downloaded locally
- [x] Data loading helpers and thin-file definition (`src/data/load.py`)
- [x] First sanity check of the data

### Phase 1 – Data understanding (EDA) ✅

**Goal:** understand the data and the thin-file segment well enough to make the open decisions (section 10).

- [x] Target balance and data-quality issues (missing values, placeholder values such as `DAYS_EMPLOYED`, `CODE_GENDER = XNA`, income outliers)
- [x] Thin-file vs. applicants with history: size, default rate, profile (age, income, employment, income type, education)
- [x] Default rate by key attributes (age band, income type, education, employment length, region rating, contract type)
- [x] `EXT_SOURCE_1/2/3`: missing rates per segment and predictive power (input for decision 2)
- [x] Preview of sensitive attributes (gender, age band) for the fairness work
- [x] Real Home Credit fields usable as stability and job signals (section 7.1): `DAYS_LAST_PHONE_CHANGE`, `NAME_HOUSING_TYPE`, `CNT_FAM_MEMBERS`, `DAYS_REGISTRATION`, `ORGANIZATION_TYPE`, `FLAG_DOCUMENT_*`

**Output:**
- `notebooks/01_eda.ipynb`, with key findings at the top and the implications for decisions 1-2 at the end.
- Six charts in `reports/figures/eda_*.png`.
- A shared chart style in `src/viz.py`.

**Headline results:**
- **Thin-file applicants:** 14.3% of the data. Default rate 10.1% vs. 7.7% for applicants with a record, and 89.9% repaid.
- **Most of them are known to the lender:** 94.4% had a previous Home Credit application.
- **`EXT_SOURCE_3` looks bureau-linked:** it is missing for 96.9% of thin-file applicants.
- **No strong single signal:** apart from `EXT_SOURCE`, no feature has an AUC above 0.58 on its own.

### Phase 2 – Features + synthetic alternative data ✅

**Goal:** a model-ready table that uses only what a lender has at application time, without a bureau record.

- [x] Clean the application data using the EDA rules:
  - turn `DAYS_EMPLOYED = 365243` into a "not employed / pensioner" flag;
  - cap income at the 99.9th percentile;
  - set `CODE_GENDER = XNA` to missing;
  - drop or summarize the mostly empty building columns.
- [x] Applicant features: ratios such as credit/income, annuity/income, employment length/age
- [x] Synthetic data generator (`src/data/synthetic.py`), in two groups that match the rollout stages (section 6): **bank account data** (salary transfers, balance stability) and **consented alternative data** (mobile-wallet activity, bill-payment regularity, telecom tenure). Generation logic documented, fixed seed, `SYN_` prefix
- [x] Extra synthetic signals from section 7.1: income verified via social insurance, employer size, paid informal instalments, regular ROSCA payments, deeper wallet behaviour (salary-like inflows, month-end balance)
- [ ] Income estimate from wallet inflows and its gap vs. declared income (idea 5). Partly done: `SYN_ALT_WALLET_INFLOW_TO_INCOME` gives the ratio; a real estimation model comes later if time allows
- [x] WoE/IV binning for the scorecard
- [x] Train / validation / test split, stratified, fixed seed

**Output:**
- One command builds everything: `python -m src.features.build`. It writes `data/processed/features.parquet` (not in git).
- Code:
  - `src/data/clean.py`, `src/data/split.py`, `src/data/synthetic.py`;
  - `src/features/engineer.py` (feature sets and exclusions);
  - `src/features/woe.py` (WoE/IV).
- `notebooks/02_features.ipynb`, plus `reports/iv_train.csv` and two charts.

**Headline results:**
- **Feature sets:** `real` 45 features, `real_ext2` 46, `real_synthetic` 59.
- **More columns excluded:** bureau-enquiry counts (bureau data), social-circle default counts (social-network data), and application timing.
- **Real signal is weak and spread out:** only 2 real features reach medium IV. `EXT_SOURCE_2` is the strongest single feature, with IV 0.32.
- **Synthetic features are about as strong as real ones, by design:** IV up to 0.10.
- **No leakage flags.**

### Phase 3 – Models + evaluation

**Goal:** a calibrated PD model, compared against a bank-style baseline.

- [x] Baseline: logistic regression scorecard (WoE), converted to points
- [x] Main model: LightGBM, XGBoost and CatBoost compared with the same budget and early stopping (decision 3). No class weights, so the predicted PDs stay close to real default rates
- [x] Website model: 12 features, 11 from the customer's answers and the loan type (decision 8)
- [x] Calibration: checked for both models. The website model is also calibrated for applicants with no bureau record
- [x] Metrics: ROC-AUC, Gini and KS **overall and on the thin-file segment**; precision and recall at the approval cut-off on the thin-file segment; calibration curves
- [x] Compare variants: with / without `EXT_SOURCE`, with / without synthetic features
- [ ] Risk bands A–E with a PD range for each band. The website has three demo levels for now

**Results (30 Nov 2026), test data, applicants with no bureau record:**

| Model | AUC (95% interval) | Approved at the cut-off | Their default rate (95% interval) |
|---|---|---|---|
| Scorecard, 45 features | 0.673 (0.649-0.695) | 80.4% | 7.71% (7.0-8.5%) |
| **CatBoost, 45 features (full model)** | **0.721 (0.699-0.741)** | **86.2%** | **7.74% (7.1-8.5%)** |
| **XGBoost, 12 features (website model)** | **0.657 (0.635-0.679)** | **76.4%** | **7.67% (7.0-8.4%)** |

- **Approval measure:** the cut-off was chosen on validation applicants with no record, so that the approved group defaults at 7.73% or less (the default rate of training applicants **with** a record). It was then applied to test. The full model's test result (7.74%) is **just above** that benchmark, so say "at about the benchmark", not "below it". Without a cut-off, 10.1% of test applicants with no record default.
- **Limit of this measure:** it covers only people Home Credit had already approved, so it does not estimate approvals for everyone without a record. It also describes the approved group on average, not each person in it.
- **The libraries are practically tied:** the validation AUC difference between first and second place is 0.001 for the full model and 0.0001 for the website model. CatBoost ran without combining category columns because of limited disk space, so this is not proof that one library is better.
- **Cost of website questions only:** AUC for applicants with no record falls from 0.721 to 0.657. Adding instalment/loan gives 0.697, but it depends on Home Credit's pricing and loan terms, so the website does not use it.
- **Calibration:** the website model's average PD on test applicants with no record went from 9.15% to 10.12%. Their actual default rate is 10.12%. This checks the average, not each individual PD.
- **First fairness checks (validation applicants with no record, website model):** 49% of people aged 20-24 and almost 100% of those aged 60+ are within the limit. So are 65% of men and 83% of women, although gender is not an input, and 63% of single and 81% of married applicants. The model may overstate the risk of ages 20-24 (average PD 13.9%, actual 11.1%, only 512 people). The larger Phase 4 review below replaces these first checks. **Do not use test data to choose a fix.**

**Output:** `notebooks/03_modeling.ipynb`, `src/models/`, saved models in `models/` (not in git), metrics in `reports/`.

### Phase 4 – Explainability + fairness

**Goal:** every decision can be justified, and we can show the model treats groups fairly.

- [ ] SHAP global importance (what drives the model overall)
- [ ] Per-applicant reason codes in plain language, worded for the officer and for telling a rejected customer why
- [ ] "What would improve your result" (idea 2): the smallest change in amount, tenor, salary transfer, or verified income that changes the recommendation
- [x] Fairness review of the **website model**: limit, high-risk, PD and default results by gender, age band, family status and region; disparity ratios (`python -m src.explain.fairness`). Gender is never a model input
- [x] Fairness review of the **full model** (`python -m src.explain.fairness --model full`)
- [ ] Validation report and model card, following the CBE controls in section 6
- [ ] Known limitations written down: reject inference (we only see approved loans), proxy dataset, synthetic features

**Fairness results (30 Nov 2026), website model:** 37,417 train + validation applicants with no bureau record, using 5-fold cross-validation. Test data was never loaded. The results describe this model design, not the exact saved model.

- **Ages 20-24 are overstated by 1.4 points:** average PD 14.0%, actual 12.5%. The first check showed 2.8 points, but from only 512 people. Ages 30-34 are understated by 1.25 points.
- **Good payers get different chances by age:** 51% of good payers aged 20-29 are within the limit, against almost 100% at ages 60+. **22% of good payers aged 20-29 are in the high level** (33% of men and 14% of women in that age group). When the review ran, the website recommended declining for this level. Younger people do default more often, but this explains only part of the gap; we did not measure how much.
- **Gender:** 67% of good-paying men and 83% of good-paying women are within the limit. On average, the model understates men's risk by 1.1 points and overstates women's by 0.7. Gender must not set scores or limits.
- **Region (risk-control gap):** region is not a website input. The model understates risk by 4.1 points in Home Credit's weakest-rated regions. Below the limit, people in those regions default at 11.3%, against 4.7% in the best. Those ratings cannot be used for Egypt, so a pilot must check region with Egyptian data.
- **Six alternatives, none passed all five rules set before the review.** Adjusting calibration for ages 20-29 was closest (4 of 5 rules). It raised good payers aged 20-29 within the limit by 4.3 points, but 5 were required. Removing age lowered accuracy too much, widened the gender gap and understated one age band. We did not relax the rules afterwards. The website model has not changed. One side result appeared only after the review: leaving out family status narrows the single-married gap among good payers from 17.9 to 10.9 points. It also slightly lowers AUC (-0.002) and understates single people's risk by 1.5 points. Testing this properly needs new rules and new data.
- **Decision 10, applied on 30 Nov 2026:** the website model stays as it is, but a "high" result now recommends employee review, not declining. The gaps have not gone away: employee decisions must also be checked for fairness.

**Fairness results (30 Nov 2026), full model:** the same people and method as above. Test data was never loaded, and the website does not use this model.

- **Age:** 79% of good payers aged 20-29 are within the limit (website model: 51%), against 99% at ages 60+. The full model also approves more people overall at the same default target (86.8% against 75.2%), so this is not proof that using more features makes it fair. Ages 20-24 are still flagged (ratio 0.79), and their risk is still overstated by 1.4 points.
- **Gender:** 86% of good-paying men and 91% of good-paying women are within the limit (ratio 0.94).
- **Family status:** 84% of good-paying single people and 91% of good-paying married people are within the limit. Leaving out this question has no detectable effect on AUC and only slightly narrows the gap (6.4 to 5.5 points).
- **Region:** 77% of good payers in the weakest-rated regions are within the limit, against 99% in the best (ratio 0.78, flagged). The model's risk estimate for the weakest regions is close to the actual rate (14.4% predicted, 14.8% actual). A bank must review any use of location with its compliance team.
- **Four alternatives, none passed all six rules fixed before the review.** Leaving out age made things worse for young people (-1.4 points), widened the gender gap, and understated the risk of ages 30-34. Leaving out region helped good payers in the weakest regions (+7.3 points), but understated risk there by 3.2 points. Adjusting calibration for ages 20-29 raised good payers aged 20-29 within the limit by 2.5 points, but 5 were required. Leaving out family status did not help young people (-0.6 points).
- **Recommendation:** keep the full model and decision 7, report the gaps with the main results, and never claim that the model is fair. The full model has not changed.

**Output:** `notebooks/04_fairness.ipynb` (done), `notebooks/05_explainability.ipynb`, `src/explain/`, explainability and fairness report in `reports/`.

### Phase 5 – Business case

**Goal:** translate model results into the numbers a bank committee cares about.

- [ ] Cut-off curve: approval rate vs. expected default rate
- [ ] Expected loss = PD × LGD × EAD (LGD is a stated assumption)
- [ ] Headline: share of thin-file applicants that can be approved at a given default rate, vs. rejecting everyone without history
- [ ] Credit-limit rule based on income and risk band (a policy rule, not ML). It respects the CBE instalment cap of 50% of monthly income, kept as a configurable parameter
- [ ] Age-at-maturity rule: the loan must end before a maximum age (retirement), with the tenor shortened or the applicant referred otherwise. The age limit follows the bank's policy *(verify)*, and pension income counts in the affordability check
- [ ] Egyptian context numbers from the skill (`references/market-and-business.md`), such as the CBE policy rate and one bank's loan pricing. NPL ratios are context only, never a PD
- [ ] Loan options within the cap (idea 1) and the risk-mitigation plan per band (section 7.2), including the graduated path: first-loan size and the rule that unlocks a larger limit
- [ ] Profit view per band (idea 6) and stress test (idea 7)
- [ ] Inclusion metric (idea 11): no-hit customers approved, and how many would leave the "no file" group after on-time repayment

**Output:** business case report and figures in `reports/`.

### Phase 6 – Web app

**Goal:** the platform from section 3, running reliably on a laptop.

- [ ] Applicant assessment page, with the I-Score result, affordability check, loan options, risk-mitigation conditions, "what would improve this result", and officer confirm / override
- [ ] Demo personas (idea 4): 5-6 fictional applicants covering approve, conditional, graduated, decline, no consent, and bureau error
- [ ] Arabic customer-facing decision text and Arabic labels (idea 9)
- [ ] Drift monitoring (PSI) on the governance page (idea 8)
- [ ] Early-warning page, simulated (idea 10, stretch goal)
- [ ] Portfolio & cut-off simulator page
- [ ] Fairness, monitoring & model governance page (model version, validation status, performance against portfolio quality, quarterly summary export)
- [ ] Audit log (local SQLite file) with the officer's final decision
- [ ] Consent checkbox: alternative data is used only when ticked
- [ ] Runs offline from the saved model and sample applicants

**Prototype so far:** customer and employee pages with the website model, bank rules, loan options, simulated utility bills and a request history (`python -m src.app.server`). The boxes above stay open until each feature is complete in the final app.

**Output:** `src/app/`. How to start it depends on decision 9: `streamlit run src/app/main.py` or `python -m src.app.server`.

### Phase 7 – Presentation prep

- [ ] Architecture diagram and model card
- [ ] "How this works in Egypt" slides from section 6: I-Score positioning, regulatory precedents, rollout stages, consent, model governance mapping
- [ ] Market slide: competitors and our difference, plus the I-Score coverage figure with attribution
- [ ] Risk-management slide from section 7: more signals, the mitigation plan per band, early warning
- [ ] Demo script built on the personas: one story per outcome
- [ ] Verify every regulatory claim before it goes into slides. Anything the skill labels "ChatGPT-cited" or "Search summary" must be opened in a browser first
- [ ] Prepared answers for expected questions: where the data comes from in Egypt, "is this allowed?", "who else does this?", reject inference, synthetic data, `EXT_SOURCE`, fairness, digital exclusion
- [ ] Demo script and rehearsal
- [ ] Deck (made outside this repo)

---

## 10. Open decisions (need team approval)

| # | Decision | Proposal | Evidence so far |
|---|---|---|---|
| 1 | Definition of "no credit history" | **Decided (26 Nov 2026).** No record in `bureau.csv`. The main model uses application-time data only: no `bureau`, `previous_application`, `installments_payments`, `POS_CASH_balance`, or `credit_card_balance` features. Report the 2,470 applicants with no bureau record and no previous application separately. | Simulates a verified I-Score no-hit. EDA: 94.4% of thin-file applicants had a previous Home Credit application, which is lender-held credit history that our target (never had a loan) would not have |
| 2 | `EXT_SOURCE_1/2/3` (strongest features in the dataset, origin unknown) | **Decided (26 Nov 2026).** Never use `EXT_SOURCE_3`. The main model uses no `EXT_SOURCE`. A clearly labelled variant with `EXT_SOURCE_2` shows what an external score adds | EDA: `EXT_SOURCE_3` is missing for 96.9% of thin-file applicants vs. 6.9% of applicants with a record, so it looks bureau-linked. `EXT_SOURCE_2` covers 99.7% of thin-file applicants and has AUC 0.67 on its own, but its origin is unknown |
| 3 | Which boosting library | **Decided (Nov 2026).** Compare LightGBM, XGBoost and CatBoost with the same budget, and choose the highest validation AUC for each feature set. Chosen: **CatBoost** for the full model and **XGBoost** for the website model | Validation AUC, full model: CatBoost 0.7139, XGBoost 0.7129, LightGBM 0.7121. Website model: XGBoost 0.6548, LightGBM 0.6547, CatBoost 0.6524. The differences are very small (Phase 3 results) |
| 4 | Role of synthetic data | **Decided (26 Nov 2026).** Shown as a proof of concept of how alternative data plugs in; headline numbers come from real Home Credit data only | We design the link between synthetic features and default ourselves, so their "gain" is not a finding |
| 5 | First customer segment for a real pilot | The bank's own account holders who never had a loan and return a verified no-hit (section 6, stage 1) | The bank already holds their data, banks such as Banque Misr already estimate income from account data, and banks can apply to the CBE sandbox |
| 6 | Which ideas from section 8 to build | Build the "Must" ideas (1-4) by M3; the "Should" ideas only if time allows | The "Must" ideas are low or medium effort and change how the demo feels to a banker |
| 7 | Age and region as model inputs | **Decided (27 Nov 2026).** Keep `AGE_YEARS` and the region ratings as inputs, and check outcomes by age band and region in Phase 4. Handle "close to retirement" with a policy rule on age at loan maturity (Phase 5), not only through the model | Phase 2 IV: age 0.085, region rating about 0.05. In this data older applicants default *less* (60+: 4.7% with a record, 6.2% thin-file), so the model will not penalise age on its own. Gender is already excluded. **Phase 4 check (30 Nov 2026), full model:** leaving out age made things worse for young people, and leaving out region understated risk in the weakest regions. This gives no good reason to remove either, but does not show that using them is fair or allowed in Egypt. Keep checking both |
| 8 | Website risk estimate | **Decided (30 Nov 2026).** A model trained on Home Credit data replaces the made-up points. It uses only features the customer can answer, plus the fixed loan type, and excludes money amounts, region ratings, time since the ID changed and instalment/loan. Bank rules stay separate. Utility bills (simulated) and other extra information help the employee, but do not change the model result or recommendation | Home Credit uses another currency and has no utility bills. Its region ratings and pricing do not transfer to Egypt, and ID rules differ by country. A real bill service would need an agreement with each company, customer consent and an identity check |
| 9 | Final app: keep the current website or use Streamlit | **Open.** The current prototype is a plain local website with customer and employee pages. The original plan was Streamlit | Both run offline. Keeping the website reuses what is already built and tested; Streamlit makes charts and dashboards easier to add |
| 10 | What the website recommends when the model result is "high" | **Decided and applied (30 Nov 2026).** The model alone never recommends declining. "High" recommends employee review. Declining is recommended only when the loan breaks the instalment cap or monthly budget and no offer fits. No one is approved automatically. If an employee declines when the platform recommended review, they must add an internal note. For requests scored with the model, the suggested decline message lists only failed bank rules, not model factors such as age or family status | 22% of good payers aged 20-29 (33% of men) are in the high level. The model is trained on non-Egyptian data and has an AUC of about 0.65. Cost: more employee reviews, because about 10% of applicants with no record are in the high level |

## 11. Team and roles

| Track | Covers | Owner |
|---|---|---|
| Data & features | Phases 1–2, synthetic generator | **[TODO]** |
| Modeling & evaluation | Phase 3 | **[TODO]** |
| Explainability, fairness & compliance | Phase 4, regulatory checks | **[TODO]** |
| Web app, business case & presentation | Phases 5–7 | **[TODO]** |

Team: Mohamed Soliman (leader), Loay Ayman, Ahmed Mamdouh, Abdelrahman Hossam.

## 12. Timeline

Deadlines are **[TODO]**: internal presentation ____ ; bank committee ____.

Milestones, in order:

1. **M1 – End-to-end skeleton:** baseline model plus a bare app page that scores one applicant. Proves the whole pipeline works early.
2. **M2 – Main model:** the chosen models with reason codes, loan options, and the risk-mitigation plan shown in the app.
3. **M3 – Complete platform:** fairness and governance page, business case, audit log, demo personas, "what would improve this result", polish.
4. **M4 – Ready to present:** deck, demo script, rehearsal.

## 13. How we work

- Work on a branch per task (for example `eda-thin-file`), then open a pull request into `main` and have one teammate review it.
- Never commit data, model files, or tokens; `.gitignore` already excludes them.
- Use `SEED` from `src/config.py` everywhere so results are reproducible.
- Code, comments, and docs in English.
