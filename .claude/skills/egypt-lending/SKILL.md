---
name: egypt-lending
description: Cited, dated knowledge about banking, lending, and credit regulation in Egypt for the FinYology project - who regulates what (Central Bank of Egypt vs Financial Regulatory Authority), I-Score and credit reporting, rules on alternative-data and behavioural credit scoring, instalment-to-income caps, eKYC, the Personal Data Protection Law and its bank exemption, financial inclusion figures, and Arabic/English banking terms. Use this whenever work touches Egyptian banks, loans, credit risk rules, I-Score, compliance, consent, the bank-committee presentation, the business case, or the "how this works in Egypt" story, even if the user does not say "regulation" or "Egypt", and always before stating any Egyptian regulatory fact or number.
---

# Banking and lending in Egypt (FinYology knowledge base)

This skill holds what the team has verified about Egypt's lending and regulatory landscape, with a source and an "as of" date for every fact. It exists because the bank committee will test whether our platform fits Egyptian reality, and because regulatory facts change: a confident but outdated claim in front of bankers costs more credibility than saying "we are verifying this".

Research snapshot: **2026-11-26**. Facts older than about 12 months, or marked *verify*, must be re-checked before they go on a slide.

## How to use this skill

1. **Answer from the reference files, not from memory.** If something is not in them, say it is unknown, mark it **[TODO]** (as CLAUDE.md requires), and suggest where to check. Do not fill gaps with plausible-sounding numbers, decree numbers, or dates.
2. **Always carry the source type and date with a fact.** Most entries come from news reports or law-firm summaries, not the official Arabic text. Say so when it matters, for example: "per a September 2026 news report of FRA Decision 2863".
3. **Prefer official sources when checking:** `cbe.org.eg`, `fra.gov.eg`, the Official Gazette (الجريدة الرسمية). English translations by law firms are unofficial.
4. **When you learn something new and verified, add it** to the right reference file with source URL, source type, and date, and list the source in `references/sources.md`.

## Reference files

| File | Read it when |
|---|---|
| `references/regulators-and-laws.md` | You need who regulates what, the main laws, sandboxes, eKYC, digital banks |
| `references/credit-scoring-and-bureau.md` | The question is about I-Score, credit reporting, alternative-data or behavioural scoring rules, instalment caps, mobile-wallet loans |
| `references/data-protection.md` | Consent, personal data, the PDPL, what applies to banks vs. other data holders |
| `references/glossary.md` | Writing slides or talking to bankers in Arabic and English |
| `references/sources.md` | You need the URL behind a fact, or want to know what has not been read yet |

## The ten facts that matter most for FinYology

| # | Fact | Status |
|---|---|---|
| 1 | Two regulators: the **CBE** supervises banks (Law 194/2020); the **FRA** supervises non-bank lenders such as consumer finance (Law 18/2020), microfinance (Law 141/2014), and non-bank fintech (Law 5/2022). Our competition partner is a bank, so the CBE regime is ours. | Law-firm summaries |
| 2 | The CBE's 2021 mobile-wallet lending rules let banks use **alternative credit evaluation data through digital models**, especially for customers **with no credit history**, if the bank has a strategy for expected risks and losses and procedures to **test, evaluate, and periodically amend** the model. | News, April 2021. *Verify still in force* |
| 3 | FRA **Decision 2863 of 2026** (15 Sep 2026): licensed consumer finance companies must digitally verify applicant data and obtain an **I-Score behavioural score based on alternative data**, and take it into account in approving or rejecting. Starts **1 April 2027**, once I-Score's system is ready. | News, Sep 2026 |
| 4 | FRA Decisions **174 and 175 of 2026**: consumer finance and MSME lenders must report to I-Score **in real time** (approval, disbursement, repayments, termination, legal action). | News, Sep 2026 |
| 5 | I-Score and Synapse Analytics launched (Aug 2025) a platform for banks and non-bank lenders to build and deploy scoring models on **traditional and alternative data**. This is market context and a likely competitor or partner, not a regulation. | News, Aug 2025 |
| 6 | The Personal Data Protection Law (151/2020) **does not apply to personal data held by the CBE and entities it supervises** (banks), except money-transfer and currency-exchange companies; CBE data rules apply to banks instead. It is the general law for non-bank data holders such as telecom or utility companies, unless another exemption applies. | Consultancy article. *Verify against Art. 3 text* |
| 7 | PDPL executive regulations: Ministerial Decision **816/2025**, issued late 2025; the one-year compliance period ended around **1 November 2026**, so the law is now enforceable. Supervisor: the Personal Data Protection Center. | Law-firm summaries; one source says decision 81/2025 |
| 8 | Bank consumer loans: instalments capped at **50% of monthly income** since Dec 2019 (housing 40%); mobile-wallet loans were excluded from this cap in 2021. | News 2019-2021. *Verify current* |
| 9 | Financial inclusion reached **79%** by end-June 2026: 56.4M of 71.4M people aged 15+ hold active accounts (banks, post, mobile wallets, prepaid cards). Women 72.5%, youth (15-35) 58%. | CBE via news, Aug 2026 |
| 10 | The CBE approved rules for a **Digital Financial Identity** platform (Aug 2026): one digital identity per retail customer for eKYC, enabling account opening without visiting a branch. | News and law firm, Aug-Sep 2026 |

## What this means for the project

- **Regulators are already moving toward alternative data** (facts 2, 3, 5). Our pitch is not "a new idea the bank must convince the CBE about"; it is "a bank-grade, explainable implementation of a direction regulators already opened". Say that.
- **The CBE's conditions read like our deliverables** (fact 2): a risk and expected-loss strategy is Phase 5 (business case); testing, evaluating, and periodically amending the model is Phases 3-4 plus monitoring in the app. Map them explicitly in the slides.
- **Complement I-Score, and plan to consume its new scores** (facts 3, 4, 5): treat an I-Score behavioural score as a future input feature, not a rival. Our edge is the thin-file focus, explanations, fairness, and audit trail.
- **Consent story for a bank** (facts 6, 7): for data the bank already holds, CBE rules and banking confidentiality govern, not the PDPL. For data from telecoms, utilities, or other non-bank sources, the PDPL applies to the source: explicit consent, and financial data counts as sensitive. Explicit, recorded consent in our app satisfies both.
- **Credit limits must respect the instalment cap** (fact 8): use a configurable instalment-to-income cap, default 50%, labelled *verify*.
- **Inclusion is about accounts, not credit** (fact 9): 79% hold accounts, but holding an account is not a credit history. That gap is our target segment (PLAN.md section 6, stage 1). Do not invent a number for "credit-invisible Egyptians"; none was found.

## Open items to verify

- Whether the 2021 CBE mobile-wallet lending rules (alternative-data clause, EGP 5,000 cap) are still current.
- The exact Article 3 wording of Law 151/2020 and the CBE's own personal-data rules for banks.
- Current instalment-to-income caps (CBE regulation book section 4.1.4 was cited in 2022).
- I-Score's score range, founding date, and member count from its official site (`iscore.com.eg` could not be fetched).
- The CBE-hosted report "Alternative Data for Credit Scoring" (Egyptian Banking Institute site) could not be read, so its author and content are unknown. See `references/sources.md`.
