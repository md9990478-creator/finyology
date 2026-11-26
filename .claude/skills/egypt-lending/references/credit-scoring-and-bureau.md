# Credit bureau, credit scoring, model governance, and lending limits

Snapshot 2026-11-26. Source keys refer to `sources.md`. Labels are defined in `SKILL.md`.

## I-Score (الشركة المصرية للاستعلام الائتماني)

| Fact | Label / source |
|---|---|
| Established 2005. CBE approved formation Aug 2005, licensed operations 22 Jan 2008, operations began Mar 2008. Falls under Law 194/2020 (credit bureaus). | ChatGPT-cited, I-Score (C6); Search summary (S1) |
| **Lenders decide, not I-Score.** I-Score supplies data and scores. | Search summary (S15) |
| Member banks and non-bank lenders report facilities, balances, delinquency, and repayment. Standard score range **300-850** (higher means lower risk). Factors include payment history, debt relative to limits, history length, and credit types. No official current risk-band cut-offs found, so label our bands as the bank model's own. | ChatGPT-cited, I-Score FAQs (C6); I-Score's site refused our fetch |
| **Coverage: about 14.5 million citizens** (CEO Mohamed Korayem, ESLSCA summit, 22-23 Nov 2026). Bankygate adds an estimated 70 million citizens aged 18+. "25 million" is reported as active credit facilities (Ahram) or as individuals (Bankygate); facilities and people are different units. | **Read: secondary** (S26, S27) |
| Derived: about 55.5m (≈79%) of adults are outside the registered group. Earlier (Nov 2025) the CEO cited ~57m, from ~72m eligible and ~15m financed. Neither separates never-borrowers, former borrowers, and inactive files. | Derived from S26/S27; ChatGPT-cited (C6) |
| I-Score is developing **AI credit-assessment tools on alternative data**, including government-obligation data. Its models receive indicators rather than citizens' personal data. CEO: a missing credit history does not mean an inability to repay. | **Read: secondary** (S26) |
| **iScore x Synapse Analytics** (12 Aug 2025): a platform for banks and non-bank lenders to build, test, and deploy scoring models on bureau and alternative data. **Mastercard and I-Score** announced a *study* of a new scoring model (21 Jan 2026). I-Score also sells a digital verification service. | Read: secondary (S16); ChatGPT-cited (C6) |

## CBE: alternative data in bank lending

### Mobile-wallet lending rules (April 2021)

The CBE board approved the third edition of قواعد خدمة الدفع باستخدام محفظة الهاتف المحمول and the companion **قواعد تقديم خدمتي الإقراض والادخار الرقمي من خلال محفظة الهاتف المحمول** on **18 Apr 2021**. (Read: secondary, S21; ChatGPT-cited, C7)

- Individuals: up to **EGP 5,000 outstanding across wallet accounts at banks**, maximum **one year** from disbursement. Fixed, scheduled instalments. The CBE Governor may change the ceilings.
- Businesses: EGP 15,000 (Category A) or EGP 10,000 (Category B). (Read: secondary, S21)
- **Banks may use alternative data and digital scoring**, especially for people with no loan or card history. Conditions:
  1. a strategy for expected risks, losses, and problem loans;
  2. procedures to test, evaluate, and periodically revise the model.
- The general instalment-to-income cap is **disapplied** for this product.
- Grants and repayments are **reported to licensed credit bureaus immediately**, and banks check existing digital facilities at the bureau.
- **Status:** the instrument is still indexed by the CBE. No repeal or amendment of loan size or tenor found, but the current operative text is not certified. Product-specific: it does not cover branch-originated personal loans. (ChatGPT-cited, C7)

### Circular of 22 Feb 2021: alternative data for small businesses

كتاب دوري بتاريخ 22 فبراير 2021 بشأن استخدام البيانات البديلة للتقييم الائتماني من خلال نماذج التقييم الرقمي (board approval 21 Feb). (Read: secondary, S28; ChatGPT-cited, C7)

- **Scope:** direct, local-currency finance to **micro and small enterprises, including start-ups**, with annual turnover or sales up to **EGP 20m**, monitored periodically. Individuals are not mentioned.
- **Alternative data:** customer behaviour, social data, and financial and non-financial transactions, where audited accounts are not available.
- **Six controls:**
  1. eligibility, monitored periodically;
  2. local-currency direct finance only;
  3. board-approved policies and procedures for the models, reviewed periodically;
  4. model build and oversight: build per product and available data; test, evaluate, and adjust periodically; review performance and inputs against portfolio quality; **independent validation** with a report to the CBE at first use (waived if a specialist firm built the model); staff capability;
  5. **notify the CBE** when the bank starts using the models;
  6. report to the CBE the approved policies, including the expected-loss strategy and expected NPL ratio, plus a **quarterly portfolio statement with its NPL ratio**.

**Use for FinYology:** the closest official template for governing an alternative-data model in a bank. Mirror these controls in our governance slide and monitoring page.

## Model governance and rejection reasons

- **Rejection reasons:** under تعليمات حماية حقوق عملاء البنوك (CBE, circular of 19 Feb 2019), a customer refused a product has a right to know the reason, **where possible** and consistent with the law. No automatic written notice, feature-weight explanation, or specific algorithm is prescribed. (ChatGPT-cited, C8)
- The CBE's creditworthiness rules (regulation book 4.5, from 2005) cover a board-approved credit policy and internal risk ratings. (ChatGPT-cited, C8)
- **Egypt's National AI Governance Framework guide** (national AI authority, Mar 2026) describes risk tiers and oversight. (ChatGPT-cited, C8)
- **Not found:** a CBE-wide AI or credit-model validation standard, a mandatory explanation method such as SHAP, or a rule on when retail decisions may be fully automated. (ChatGPT, C8)

## FRA decisions in 2026 (non-bank lenders)

| Decision | Applies to | Requirement | Timing | Label / source |
|---|---|---|---|---|
| Board Decision **174 of 2026**, بشأن إلزام الشركات المرخص لها بمزاولة نشاط التمويل الاستهلاكي بإبلاغ شركة الاستعلام الائتماني عن التمويلات الممنوحة لعملائها | Consumer finance companies | Real-time reporting to I-Score at approval, disbursement, partial or full repayment, closure, and legal events. Monthly detailed data within 5 days of month end. | Gazetted 10 Sep 2026; three months to connect (still running at the snapshot). | Read: secondary (S17); ChatGPT-cited, FRA (C9) |
| Board Decision **175 of 2026** (amends 173/2014 and 31/2015) | MSME finance companies; category A/B associations and foundations | Same real-time reporting | Same | Read: secondary (S17); ChatGPT-cited (C9) |
| Chairman's Decision **2863 of 2026**, بإلزام الشركات المرخص لها بمزاولة نشاط التمويل الاستهلاكي بالتحقق الرقمي من بيانات عملائها والتعرف على تقييمهم القائم على التحليل السلوكي باستخدام البيانات البديلة لأغراض منح التمويل | Licensed consumer finance companies (not banks) | Art. 1: before granting or renewing finance, digitally verify applicant data and obtain a behavioural score based on alternative data **through the credit bureau**, and consider the results in the credit decision. Art. 2: existing data-verification, digital-identity, and credit-enquiry controls continue. | Signed 9 Sep 2026; Gazette 23 Sep 2026. Art. 3: in force from the day after publication, **except the behavioural score, from 1 Apr 2027 if the bureau's system is ready**. | **Read: official** (S25); Read: secondary (S18) |

## Instalment-to-income caps (bank consumer lending)

| Date | Rule | Label / source |
|---|---|---|
| Jan 2016 | 35% of income after taxes and social insurance; 40% for personal housing | Search summary (S22) |
| **19 Dec 2019** | كتاب دوري بشأن تعديل نسبة القروض الاستهلاكية إلى مجموع الدخل الشهري: personal loans, credit cards, and private-car loans under an **aggregate 50% of total monthly income**; personal housing instalments a **40% sublimit within** it. | ChatGPT-cited, CBE (C10); Search summary (S22) |
| 4 Nov 2025 | CBE stability-report release reportedly reconfirmed both percentages. | ChatGPT-cited (C10); our fetch was blocked |
| 2026 | "4.1.4" is a regulation-book locator: Book 4, Ch. 1, Sec. 4 (consumer loans and finance of instalment-sale companies), still listed in Oct 2026. CIB's personal-loan page quotes up to 50%. | ChatGPT-cited (C10) |

Notes: the 2021 wallet-loan exception is product-specific. A Federation of Egyptian Banks article repeats an old 35% figure; use the CBE's 50%. Collateral treatment and card-payment conversion rules were not found. In the app, keep the cap configurable (default 50%).

## Non-bank nano lending

Around 2019, the FRA allowed microlenders to offer mobile nano loans up to EGP 3,000, 90 days maximum. Current limits not confirmed. (Search summary, S23)
