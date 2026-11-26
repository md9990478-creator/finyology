# Credit bureau, credit scoring, and lending limits

Snapshot 2026-11-26. Source keys refer to `sources.md`.

## I-Score (Egyptian Credit Bureau)

- Egypt's credit bureau ("credit information company"). Credit bureaus fall under Law 194/2020, so under the CBE. (S1, search summary)
- **Lenders decide, not I-Score.** I-Score supplies data and scores; it does not approve or reject credit. (S15, search summary)
- Scoring method: one consumer-education source says it follows the FICO approach and is updated three times a week from member data. **Not official.** The score range could not be confirmed; do not quote one. (S15, search summary)
- Member count: a news article reported 913 banks, companies, and microfinance institutions, but it is undated. Do not use without checking. (S15, search summary)
- **iScore x Synapse Analytics platform** (announced 12 Aug 2025): lets banks and non-bank lenders build, test, and deploy scoring models using traditional and alternative data, with fully automated decisions and real-time monitoring alerts. (S16, read)
- I-Score's marketing director said its models for "new-to-credit" segments now integrate alternative scoring. (S15, search summary)
- Official site `iscore.com.eg` could not be fetched (TLS error), so nothing here comes from I-Score directly.

## FRA decisions in 2026 (non-bank lenders)

| Decision | Applies to | Requirement | Timing | Source |
|---|---|---|---|---|
| FRA Board Decision 174 of 2026 | Consumer finance companies | Notify I-Score in real time at approval and disbursement, full or partial repayment, termination, and legal action on a financing. Send detailed financing information within 5 days after each month end. | Electronic integration with I-Score within 3 months of the decision taking effect (effective date not stated). | S17 (read; news dated 12 Sep 2026) |
| Decision 175 of 2026 | MSME finance companies, associations, NGOs | Same real-time notifications. | Same. | S17 (read) |
| Decision 2863 of 2026 (issued 15 Sep 2026) | Licensed consumer finance companies (not banks, not microfinance) | Digitally verify applicant data; obtain each applicant's **behavioural analysis score based on alternative data** from the credit information company (I-Score); take it into account in approving or rejecting. Supplements Decisions 140/2023 and 186/2024 and enquiries under Law 18/2020. | Behavioural-score enquiries start **1 April 2027**, once I-Score's dedicated system is ready. | S18 (read), S19 (read) |

The FRA also created a register for tech-based risk-assessment firms in non-bank finance. (S20, search summary; date not confirmed)

## CBE rules for bank lending through mobile wallets (2021)

Reported by Daily News Egypt on 24 Apr 2021; approved by the CBE about a week earlier. (S21, read) **Status in 2026 not confirmed.**

- Individuals: short-term loans up to about **EGP 5,000**, maximum **one year**.
- Businesses: EGP 15,000 (Category A: documented or verified activity) and EGP 10,000 (Category B). The CBE Governor may change limits.
- Fixed instalments on fixed dates; amount and return set in advance.
- **Banks may use alternative credit evaluation data through digital evaluation models**, especially for customers with no credit history (no loans or cards). Conditions:
  1. a strategy for expected risks and losses, and the expected loan rate;
  2. procedures and standards to test, evaluate, and periodically amend the model.
- Banks must enquire at licensed credit bureaus about the customer's existing digital facilities; products are offered in cooperation with I-Score.
- Instalment-to-income limits do not apply to these loans.

## Instalment-to-income caps for bank consumer lending

| Date | Rule | Source |
|---|---|---|
| Jan 2016 | Consumer-loan instalments capped at 35% of monthly income after taxes and social insurance; 40% for personal housing loans. | S22 (search summary) |
| Dec 2019 | Cap raised to 50% for consumer loans (personal loans, credit cards, personal car loans); housing kept at 40%. | S22 (search summary) |
| 2022 | A summary of CBE regulation book section 4.1.4 describes a 50% cap that includes mortgages, which conflicts with the 40% housing figure. | S22 (search summary) |

Current rule **not confirmed**. In the app, make the cap a configurable parameter (default 50%, labelled *verify*).

## Non-bank nano lending

The FRA allowed microlenders to offer mobile nano loans capped at EGP 3,000 per transaction, 90 days maximum (reported around 2019). Current limits not confirmed. (S23, search summary)

## Market context (not regulation)

- Fintech lenders, for example MNT-Halan, report AI scoring engines built on behavioural and transactional data for users who never used a bank. (S15, search summary) Mention only as market context; we have no verified detail on their models.
- Chambers (2026) describes Egyptian fintech underwriting as shaped by FRA, CBE, and industry standards. It uses credit history (including I-Score), income verification, spending habits, and other signals, and mentions AI-based risk models. No single rulebook for AI underwriting was identified. (S7, read)
