---
name: egypt-lending
description: Cited, dated knowledge about banking, lending, and credit regulation in Egypt for the FinYology project - who regulates what (Central Bank of Egypt vs Financial Regulatory Authority), I-Score and credit reporting, rules on alternative-data and behavioural credit scoring, model governance and rejection reasons, instalment-to-income caps, eKYC, the Personal Data Protection Law and its bank exemption, market and business-case numbers, competitors, and Arabic/English banking terms. Use this whenever work touches Egyptian banks, loans, credit risk rules, I-Score, compliance, consent, the bank-committee presentation, the business case, or the "how this works in Egypt" story, even if the user does not say "regulation" or "Egypt", and always before stating any Egyptian regulatory fact or number.
---

# Banking and lending in Egypt (FinYology knowledge base)

This skill holds what the team knows about Egypt's lending and regulatory landscape, with a source, a date, and a verification label for every fact. It exists because the bank committee will test whether our platform fits Egyptian reality, and because regulatory facts change. A confident but outdated claim in front of bankers costs more credibility than saying "we are verifying this".

Research snapshot: **2026-11-26** (our own research plus a ChatGPT research report, spot-checked). Facts older than about 12 months must be re-checked before they go on a slide.

## Verification labels

Every fact in the reference files carries one of these:

| Label | Meaning | How to use it |
|---|---|---|
| **Read: official** | We read the official text (Gazette, regulator page) | Safe to state, with the date |
| **Read: secondary** | We read a news, law-firm, or banking-association page | State with attribution ("reported by ...") |
| **ChatGPT-cited** | From the ChatGPT report in `docs/research/`, which cites a source we did not open | Open the cited link before it goes on a slide |
| **Search summary** | Seen only in search-result summaries | Background only; verify before use |

## How to use this skill

1. **Answer from the reference files, not from memory.** If something is not there, say it is unknown, mark it **[TODO]** (as CLAUDE.md requires), and suggest where to check. Never fill gaps with plausible numbers, decree numbers, or dates.
2. **Carry the label and date with every fact** you pass on, for example: "FRA Decision 2863 of 2026 (Gazette, 23 Sep 2026; Read: official)".
3. **Prefer official sources when checking:** `cbe.org.eg`, `fra.gov.eg`, the Official Gazette (الوقائع المصرية / الجريدة الرسمية). Law-firm English translations are unofficial. Some official sites block automated fetching, so ask the user to open the page if needed.
4. **When you verify or learn something new**, update the right reference file, upgrade its label, and add the source to `references/sources.md`.

## Reference files

| File | Read it when |
|---|---|
| `references/regulators-and-laws.md` | Who regulates what, main laws, sandboxes, eKYC, payments and open-banking infrastructure |
| `references/credit-scoring-and-bureau.md` | I-Score, credit reporting, alternative-data and behavioural scoring rules, model governance, rejection reasons, instalment caps |
| `references/data-protection.md` | Consent, the PDPL and its bank exemption, banking secrecy, outsourcing and cloud |
| `references/market-and-business.md` | Inclusion, wallet and InstaPay numbers, loan market, NPLs, interest rates, competitors |
| `references/glossary.md` | Slides or conversations with bankers in Arabic and English |
| `references/sources.md` | The URL behind a fact, and what is still unread |
| `docs/research/2026-11-26-chatgpt-egypt-bank-credit.md` (repo root) | The full ChatGPT report, including the parts not yet moved here |

## The facts that matter most for FinYology

| # | Fact | Label |
|---|---|---|
| 1 | **Two regulators.** The CBE supervises banks (Law 194/2020). The FRA supervises non-bank lenders: consumer finance (Law 18/2020), microfinance and MSME finance (Law 141/2014 as amended by Law 201/2020), and non-bank fintech (Law 5/2022). Our partner is a bank, so the CBE regime applies. | Search summary + ChatGPT-cited |
| 2 | **CBE mobile-wallet lending rules (board approval 18 Apr 2021).** Banks may use alternative data and digital scoring, especially for people with no loan or card history. Conditions: a strategy for expected risks, losses, and problem loans, plus procedures to test, evaluate, and periodically revise the model. Individuals: up to EGP 5,000 outstanding across wallets, maximum one year. The instalment cap does not apply. Grants and repayments must be reported to credit bureaus immediately. **Product-specific:** not a general permission for branch personal loans. No later repeal or amendment found. | Read: secondary (2021) + ChatGPT-cited |
| 3 | **CBE circular, 22 Feb 2021: alternative data via digital scoring models**, for micro and small enterprises (annual turnover or sales up to EGP 20m). Six controls: eligibility monitoring; local currency; a board-approved model policy reviewed periodically; model testing, periodic review against portfolio quality, and **independent validation** (waived if a specialist firm built the model); notifying the CBE before use; quarterly reporting of the portfolio and its NPL ratio. | Read: secondary (Federation of Egyptian Banks) |
| 4 | **FRA Decision 2863 of 2026** (signed 9 Sep, Gazette 23 Sep 2026). Before granting or renewing finance, licensed consumer finance companies must digitally verify applicant data and obtain a **behavioural score based on alternative data** from the credit bureau, and consider it in the credit decision. Digital verification applies from the day after publication. The behavioural score applies from **1 Apr 2027**, if the bureau's system is ready. | **Read: official** |
| 5 | **I-Score covers about 14.5 million citizens** (CEO, 22-23 Nov 2026), against about 70 million aged 18+ (one outlet's estimate). That implies **about 55.5 million (≈79%) outside the registered group**. This is our derived estimate, not an audited count of bureau "no-hits". I-Score is developing AI tools on alternative data, including government-obligation data, to reach people without credit history. | Read: secondary |
| 6 | **The PDPL does not apply to personal data held by the CBE and entities it supervises (banks)**, except money-transfer and exchange companies. The exemption is in Art. 3(6) of the law issuing the PDPL (Law 151/2020). Bank data is governed by banking secrecy (Law 194/2020, Art. 140 ff.) and CBE rules. The PDPL does apply to non-bank sources such as telecoms and utilities. | Read: secondary (exemption) + ChatGPT-cited (article number, Arabic text) |
| 7 | **PDPL executive regulations:** Ministerial Decision **816 of 2025**, published 1 Nov 2025 and effective 2 Nov. The one-year compliance window ended around 31 Oct to 1 Nov 2026. "81/2025" in one article is a secondary-source error. | ChatGPT-cited (Gazette copy) |
| 8 | **Instalment cap for bank consumer lending:** 50% of total monthly income in aggregate (personal loans, cards, car loans), with a 40% sublimit for personal housing (CBE circular, 19 Dec 2019). The CBE reportedly reconfirmed both in Nov 2025. | ChatGPT-cited (CBE) |
| 9 | **Customers have a qualified right to know why they were rejected** "where possible" (CBE bank customer protection instructions, Feb 2019). No CBE rule was found that prescribes SHAP, mandatory human sign-off, or a ban on automated decisions. | ChatGPT-cited |
| 10 | **Financial inclusion 79%** (56.4m of 71.4m aged 15+, end-June 2026; CBE). This measures accounts, not credit history: I-Score's CEO says inclusion is not access to credit. | Read: secondary (CBE via Ahram) |

## What this means for the project

- **Pitch a pilot under bank governance, not a new permission.** The CBE has opened alternative-data scoring twice, but only for specific products (wallet loans, small-business finance). Do not claim a general CBE permission for no-file personal loans. Propose that the bank test the model on its own customers, possibly through the CBE sandbox (with the bank as sponsor).
- **Copy the CBE's governance pattern** (facts 2 and 3) into our model governance: a board-approved model policy, independent validation, periodic review against portfolio quality, notifying the regulator, and quarterly NPL reporting. Put it on a slide and in the app's monitoring page.
- **Define the target precisely:** an applicant whose I-Score enquiry **succeeds and returns no file** (a verified no-hit). An identity mismatch, a failed enquiry, or a thin existing file is a different case. In Home Credit our proxy is "no record in bureau.csv".
- **Officer-reviewed recommendation, not an automated decision.** Show the score, reasons, affordability check, override, and model version. The reason codes also serve the customer's qualified right to a rejection reason (fact 9).
- **Consent does not create a data feed.** For stage 2 alternative data, name the provider, fields, purpose, retention, and interface. Wallet data sits with the issuing bank, not the telecom brand. Stage 1 (the bank's own data) needs no new feed.
- **Do not say "the first AI credit scoring platform in Egypt."** I-Score and Synapse, the Mastercard–I-Score study, MNT-Halan, valU, Contact with e& money, and Banque Misr's income estimation all exist. Our edge is the verified no-hit focus, explanations, fairness, and the audit trail inside a bank's workflow.
- **Credit limits respect the 50% cap.** Keep it a configurable parameter, labelled "per CBE 2019 circular".
- **Strong, honest headline stat:** "I-Score covers about 14.5 million citizens, out of roughly 70 million adults (I-Score CEO, Nov 2026)". Attribute it; do not call 55.5 million an official count.
- **Business case numbers are context, not PDs.** NPL ratios are portfolio stocks, not the default rate of first-time borrowers. Label every Kaggle or synthetic result as a demo estimate.

## Open items to verify

- Whether the April 2021 wallet-lending terms are unchanged (no repeal found, but the current text is not certified).
- The Nov 2025 CBE reconfirmation of the 50%/40% caps (the CBE site blocked our fetch).
- The Gazette text of PDPL issuing Art. 3(6) and Decision 816/2025 (only scanned or unreachable copies).
- I-Score's score range (300-850 per ChatGPT, citing I-Score FAQs we could not open) and official risk bands.
- A national count of genuine bureau no-hits (none exists publicly, per ChatGPT).
