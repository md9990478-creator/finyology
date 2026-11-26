# Research brief: credit for people with no credit history in Egypt

> **Status:** answered on 26 Nov 2026. The answer is in [`docs/research/2026-11-26-chatgpt-egypt-bank-credit.md`](research/2026-11-26-chatgpt-egypt-bank-credit.md), and the verified parts are in the `egypt-lending` skill. Reuse this brief for a later round of research.
>
> **How to use this file:** copy everything below the line into ChatGPT (Pro, with web search or deep research turned on) and send it as one message. When it answers, bring the answer back to Claude Code so the verified facts can be added to the project knowledge base (`.claude/skills/egypt-lending/`).

---

You are helping a university team research the Egyptian banking and regulatory landscape for a fintech competition project. Please do careful **web research with sources**. Accuracy matters more than length: our audience is a committee of bankers from an Egyptian bank, and one wrong regulatory claim would damage our credibility.

## 1. The project in brief

- **Competition:** FinYology, a fintech competition organised through the Egyptian Chinese University (Faculty of Computer Science) in partnership with a bank in Egypt. Teams build an AI and data science solution to one problem statement. We present to our professor and then to a committee from the bank.
- **Our problem statement (word for word):** "A financial institutions trying to provide loan to clients with no credit history but unable to do so because he cannot get proper risk assessment. So how can we help banks have a proper risk assessment platform to extend loans to clients with no credit history?"
- **Our solution:** a credit risk assessment platform for a **bank**, used only when the applicant has no record at the credit bureau (I-Score). It estimates the probability of default from application data, the bank's own account data, and (with explicit customer consent) alternative data such as mobile-wallet activity and telecom/utility bill payments. It outputs a score, a risk band, a suggested decision and credit limit, plain-language reasons for the decision, and an audit log, and it monitors fairness across customer groups. It is a web app for loan officers.
- **Planned rollout story:** (1) pilot on the bank's own customers who have an account but never had a loan; (2) expand to new customers with consented alternative data, possibly via the Central Bank of Egypt regulatory sandbox; (3) retrain on repayment outcomes.
- **Data we use for the demo:** the public Kaggle "Home Credit Default Risk" dataset (not Egyptian) plus synthetic Egyptian-style alternative data, clearly labelled as synthetic.

## 2. What we already found (please confirm, correct, or update)

Our research snapshot is from 26 November 2026. Most of it comes from news reports and law-firm summaries, not official texts. For each line, tell us whether it is **confirmed, outdated, or wrong**, with an official source if possible.

1. Banks are supervised by the Central Bank of Egypt (CBE) under Law No. 194 of 2020. Non-bank lenders are supervised by the Financial Regulatory Authority (FRA): consumer finance under Law No. 18 of 2020, microfinance under Law No. 141 of 2014 (amended by Law No. 201 of 2020), and non-bank fintech under Law No. 5 of 2022.
2. In April 2021 the CBE issued rules for bank lending through mobile wallets. Reported details: loans to individuals up to about EGP 5,000 for at most one year. Banks may use **alternative credit evaluation data through digital evaluation models**, especially for customers with no credit history, if they have a strategy for expected risks and losses and procedures to test, evaluate, and periodically amend the model. Instalment-to-income caps do not apply to these loans.
3. FRA Decision No. 2863 of 2026 (15 September 2026): licensed consumer finance companies must digitally verify applicant data and obtain an I-Score **behavioural analysis score based on alternative data**, starting 1 April 2027 once I-Score's system is ready.
4. FRA Decisions No. 174 and 175 of 2026: consumer finance and MSME finance lenders must report to I-Score in real time.
5. In August 2025, I-Score and Synapse Analytics announced a platform for banks and non-bank lenders to build and deploy credit scoring models using traditional and alternative data.
6. The Personal Data Protection Law (No. 151 of 2020), Article 3, does not apply to personal data held by the CBE and entities it supervises (banks), except money-transfer and currency-exchange companies; CBE rules apply instead. Executive regulations: Ministerial Decision No. 816 of 2025 (one source says No. 81 of 2025), issued around 1 November 2025, with a one-year compliance period ending around 1 November 2026.
7. CBE cap on consumer-loan instalments: 50% of monthly income since December 2019 (housing loans 40%). We could not confirm the current rule.
8. Financial inclusion: 79% of people aged 15+ (56.4 million of 71.4 million) held active accounts by end-June 2026, per the CBE.
9. In August 2026 the CBE approved rules for a Digital Financial Identity platform for eKYC and remote account opening.

## 3. Research questions (in priority order)

For each question, search in **both Arabic and English**. Official Egyptian sources are often only in Arabic.

**Q1. CBE rules on alternative data and digital credit scoring for banks**
Are the April 2021 mobile-wallet lending rules still in force, and have they been amended (caps, tenor, conditions)? Has the CBE issued any newer circular or regulation letting banks use alternative data, digital or AI credit-scoring models, or "nano loans" for customers without a credit history? Give circular numbers, dates, and official Arabic titles.
*Arabic search terms:* البنك المركزي المصري البيانات البديلة تقييم الجدارة الائتمانية ؛ ضوابط الإقراض عبر الهاتف المحمول ؛ نماذج التقييم الرقمية ؛ القروض متناهية الصغر للأفراد البنوك

**Q2. CBE expectations on credit models, AI, and automated decisions**
Does the CBE have rules or guidance on credit-risk model validation, model risk management, AI governance, explainability, or fully automated credit decisions in banks? Is a bank required to give a customer the reason for a loan rejection?
*Arabic:* البنك المركزي المصري حوكمة الذكاء الاصطناعي البنوك ؛ إدارة مخاطر النماذج ؛ أسباب رفض طلب القرض حماية العملاء

**Q3. Current instalment-to-income (debt-burden) cap**
What is the current CBE cap on instalments as a share of income for personal loans, credit cards, car loans, and housing loans? Which section of the CBE regulations sets it (we saw "4.1.4" cited)? Any exceptions?
*Arabic:* نسبة عبء الدين القروض الاستهلاكية البنك المركزي ؛ الحد الأقصى للقسط من الدخل الشهري

**Q4. I-Score facts and the "credit-invisible" population**
From I-Score or CBE sources: when I-Score was founded and who licenses it; what data it holds (banks, non-bank lenders, telecoms, utilities?); how many individuals have a credit file; the credit score range and bands; its products for new-to-credit or thin-file customers; and details of the behavioural score planned for April 2027. Most important: **any official or credible estimate of how many Egyptian adults have no credit history** (number or percentage).
*Arabic:* الشركة المصرية للاستعلام الائتماني آي سكور عدد العملاء ؛ درجة التحليل السلوكي البيانات البديلة ؛ نطاق الدرجة الائتمانية آي سكور ؛ نسبة المصريين بدون تاريخ ائتماني

**Q5. Personal data rules for banks**
The exact wording of Article 3 of Law No. 151 of 2020 (the CBE exemption). Which CBE rules govern how banks handle customer personal data, consent, sharing data with third parties, and outsourcing or cloud? What is the correct number and date of the PDPL executive regulations, and is the Personal Data Protection Center now operating and enforcing?
*Arabic:* المادة 3 قانون حماية البيانات الشخصية 151 لسنة 2020 ؛ اللائحة التنفيذية لقانون حماية البيانات الشخصية قرار رقم ؛ البنك المركزي ضوابط حماية بيانات العملاء

**Q6. Can alternative data actually reach a bank?**
Do Egyptian telecom operators, utility companies, or mobile-wallet providers share customer payment data with banks or with I-Score today? Is there a CBE open banking or open finance framework? Latest official numbers on mobile wallets and InstaPay (accounts, transaction volume), and who issues mobile wallets in Egypt (banks only?).
*Arabic:* الخدمات المصرفية المفتوحة البنك المركزي المصري ؛ عدد المحافظ الإلكترونية ؛ مشاركة بيانات شركات الاتصالات مع البنوك

**Q7. Regulatory sandbox route**
The CBE regulatory sandbox: current or recent cohorts and themes, whether any credit-scoring or alternative-data projects were admitted, and how a bank or fintech applies. Same for the FRA sandbox, briefly.
*Arabic:* المختبر التنظيمي للتكنولوجيا المالية البنك المركزي المصري المجموعة

**Q8. Who already does this in Egypt?**
Egyptian banks and fintechs that offer loans to customers without a credit history using alternative data or AI scoring (for example digital lending products of large banks, and fintechs such as MNT-Halan, valU, Sympl, Khazna, and others). For each: what data they use, which regulator covers them, and any published results (approval rates, default rates). Only include what you can source.

**Q9. Business-case numbers**
Latest CBE figures on: consumer or retail loan portfolio size; non-performing loan ratio for retail or consumer loans (for example from the CBE Financial Stability Report); and the current CBE policy rate and typical personal-loan interest rates.
*Arabic:* تقرير الاستقرار المالي البنك المركزي نسبة القروض غير المنتظمة القروض الاستهلاكية

**Q10. Financial inclusion strategy 2026-2030**
What the CBE's new financial inclusion strategy (2026-2030) says about access to credit, credit for the unbanked or underbanked, and alternative data, if it has been published.

## 4. How to answer

- **Cite every fact** with a link. Prefer official sources: `cbe.org.eg`, `fra.gov.eg`, `iscore.com.eg`, the Official Gazette (الجريدة الرسمية), the Ministry of Communications and IT, and the Personal Data Protection Center. Then reputable law firms (Chambers, Baker McKenzie, Al Tamimi, Andersen Egypt) and major news (Ahram Online, Daily News Egypt, Enterprise, Zawya).
- For each source, give the **publication date**, and say whether it is official, a law firm, or news. Mark facts older than 12 months as possibly outdated.
- Give **official Arabic titles and numbers** of laws, decisions, and circulars.
- If sources disagree, show both and say which you trust more and why.
- If you cannot find something, write **"Not found"**. Do not guess numbers, article numbers, dates, or decree numbers.
- Keep quotations short and summarise in your own words.
- Stay specific to Egypt.

**Output format** (Markdown, so we can paste it straight into our knowledge base):

1. A short summary: the five findings that matter most for a bank-side alternative-data credit scoring platform.
2. For each question Q1-Q10, a heading, a short answer, then a table:

| Claim | Source (link) | Source type | Date | Confidence (high / medium / low) |
|---|---|---|---|---|

3. A section "Corrections to section 2": each of our nine statements marked confirmed, outdated, or wrong, with the source.
4. A section "Not found": what you looked for and could not find.
