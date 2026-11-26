# FinYology – Project Context for Claude Code

> Read this file first. It explains what this project is, who is on the team, what we are building, and how to work with us.
> Sections marked **[TODO]** must be filled in by the team — never invent their content.

---

## 1. What FinYology is

- **FinYology** is a fintech competition run in partnership with a bank in Egypt, organized through our university (**ECU – Egyptian Chinese University, Faculty of Computer Science**).
- Organizers published a set of **FinTech problem statements**. Each team picks **one** and builds an **AI & Data Science** solution for it.
- Presentation flow:
  1. Present to our professor (internal review).
  2. Present to a **committee from the bank**.
- The judges are **bankers and regulators-minded people, not only engineers**. Business value, risk logic, regulatory fit, and a clear demo matter as much as model accuracy.

## 2. Team

All four members are **Data Science majors** (comfortable with Python, pandas, scikit-learn, ML basics).

| Name | Role |
|---|---|
| Mohamed Soliman | Team leader |
| Loay Ayman | Member |
| Ahmed Mamdouh | Member |
| Abdelrahman Hossam | Member |

**[TODO]** Assign sub-roles (data / modeling / app & demo / presentation & business).

## 3. Chosen problem statement

**Track:** RegTech
**Topic:** Loan risk assessment for clients with **no credit history** (thin-file / "credit-invisible" / unbanked customers).

**Official problem statement (#1 of the 12 published by the organizers), word for word:**

> A financial institutions trying to provide loan to clients with no credit history but unable to do so because he cannot get proper risk assessment. So how can we help banks have a proper risk assessment platform to extend loans to clients with no credit history?

Treat that text as the source of truth over this summary.

### The problem in plain words
Banks decide on loans largely using credit-bureau history. A large share of people in Egypt (young people, informal-sector workers, freelancers, small merchants, recent graduates) have little or no bureau record, so they are either rejected or priced badly. We need a way to **assess their credit risk fairly and in a regulator-acceptable way** using other signals.

## 4. Solution direction (current plan — can change)

**Alternative-data credit risk scoring with explainability and compliance built in.**

1. **Alternative data signals** (examples, to be confirmed against what is realistic in Egypt):
   - Mobile wallet / e-payment transaction behavior (frequency, stability, balance patterns)
   - Utility and telecom bill payment regularity
   - Income stability proxies (salary transfers, freelance payments)
   - Basic demographics and employment info (used carefully — see fairness below)
   - Application/behavioral data
2. **Risk model** that outputs a probability of default (PD) and a risk band/score.
3. **Explainability layer**: every decision comes with reasons (top factors), because a bank and the regulator must be able to justify approvals and rejections.
4. **RegTech / compliance layer**: fairness checks, consent and data-privacy handling, audit trail of decisions.
5. **Demo app** that a loan officer could use: enter or select an applicant → get score, risk band, reasons, and a suggested decision/limit.

## 5. Data strategy

- We do **not** have real bank data. Use:
  - **Public proxy datasets** — the best fit is **Home Credit Default Risk (Kaggle)**, which is specifically about lending to people with little/no credit history. Other credit datasets (e.g., German Credit, Give Me Some Credit) only as secondary baselines.
  - **Synthetic Egyptian alternative-data features** generated to look realistic (mobile wallet usage, bill payments, etc.), clearly labeled as synthetic in code and in the presentation.
- Always document where every dataset/feature comes from. Never present synthetic data as real.

## 6. Modeling guidelines

- **Baseline:** Logistic Regression scorecard (WoE/IV style) — interpretable and familiar to banks.
- **Main model:** Gradient boosting (LightGBM or XGBoost).
- **Evaluation:** ROC-AUC, Gini, KS statistic, precision/recall at chosen cut-offs, calibration. Report class imbalance handling.
- **Explainability:** SHAP (global + per-applicant reason codes).
- **Fairness:** check outcomes across sensitive groups (e.g., gender, age band, region) and report disparities; avoid using protected attributes directly as decision drivers.
- **Business framing:** translate model results into bank terms — approval rate, expected default rate, expected loss, how many "credit-invisible" customers become bankable.

## 7. Regulatory context (Egypt) — to verify before presenting

- Central Bank of Egypt (CBE) regulates lending and fintech (including a fintech regulatory sandbox).
- I-Score is Egypt's credit bureau (the "credit history" these clients lack).
- Egypt's Personal Data Protection Law (Law No. 151 of 2020) — relevant for consent and use of alternative data.
- **Verify all regulatory claims from official sources before they go into slides.**
- Cited, dated research notes (what is verified, sources, open questions) live in the project skill `.claude/skills/egypt-lending/`. Read it before writing anything about Egyptian regulation. Note: the PDPL does not apply to personal data held by banks under CBE supervision (issuing law Art. 3(6)), so bank data falls under banking secrecy and CBE rules; see the skill before writing about consent.
- Open research questions for an external search: `docs/chatgpt-research-brief.md`.

## 8. Deliverables

- [ ] Clean, reproducible code repo (this repo)
- [ ] Data exploration + feature engineering notebooks
- [ ] Trained models + evaluation report
- [ ] Explainability and fairness report
- [ ] Demo app (Streamlit preferred — fast and easy to present)
- [ ] Architecture diagram (data → model → explainability → decision → audit log)
- [ ] Presentation deck for professor + bank committee (made outside Claude Code)

**[TODO]** Deadlines: internal presentation date ____ ; bank committee date ____
**[TODO]** Judging criteria from organizers (if published): ____

## 9. Suggested repo structure

```
finyology/
├── CLAUDE.md
├── README.md
├── requirements.txt
├── data/
│   ├── raw/          # original downloads (git-ignored)
│   ├── synthetic/    # generated alternative data
│   └── processed/
├── notebooks/        # 01_eda, 02_features, 03_modeling, 04_explainability
├── src/
│   ├── data/         # loading, cleaning, synthetic generation
│   ├── features/
│   ├── models/       # train, evaluate, predict
│   ├── explain/      # SHAP, reason codes, fairness
│   └── app/          # Streamlit demo
├── models/           # saved model artifacts (git-ignored if large)
└── reports/          # figures and metrics for the presentation
```

## 10. How to work with us

- Language: code, comments, and docs in **English**. The team may chat in Egyptian Arabic — reply in the language you are addressed in.
- Python 3.10+, pandas, scikit-learn, LightGBM/XGBoost, SHAP, Streamlit, matplotlib/plotly.
- Keep things **simple and explainable** — four students, limited time, demo must run reliably on a laptop.
- Set random seeds; everything should be reproducible.
- Before big decisions (changing the dataset, the model family, or the solution direction), **explain the options and ask first**.
- Do not invent competition rules, problem-statement text, deadlines, or regulatory facts. If unknown, mark as **[TODO]** and ask.
- After finishing a task, summarize briefly what changed and what is next.
