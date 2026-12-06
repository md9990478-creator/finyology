# Research brief: quality of KYC done by banking agents in Egypt (problem statement 7)

> **Status:** written on 3 Dec 2026, while the team considers switching from problem statement 1 to problem statement 7. The team has not decided yet. The answers will help us decide and plan. **Gemini's answer was received on 3 Dec 2026, and our check of it is in [`docs/research/2026-12-03-agent-kyc-answer-1-review.md`](research/2026-12-03-agent-kyc-answer-1-review.md). The text of the CBE circular itself is in [`docs/research/2026-11-03-cbe-banking-agents-circular-ar.txt`](research/2026-11-03-cbe-banking-agents-circular-ar.txt). The second answer, probably from ChatGPT, arrived on 5 Dec 2026. It is in [`docs/research/2026-12-03-agent-kyc-answer-2.md`](research/2026-12-03-agent-kyc-answer-2.md), and our check of it is in [`docs/research/2026-12-05-agent-kyc-answer-2-review.md`](research/2026-12-05-agent-kyc-answer-2-review.md).**
>
> **How to use this file:** copy everything below the line into **ChatGPT** (with web search or deep research turned on) and into **Gemini** (with Deep Research), and send it as one message. You may need to tell them to start. When they answer, bring both answers back to Claude Code. We will check the sources, compare the two answers, and add only the verified parts to the project.

---

You are helping a university team research Egyptian banking regulation and practice for a fintech competition project. Please do careful **web research with sources**. **Accuracy matters more than length.** A committee of bankers from an Egyptian bank will judge us, and one wrong regulatory claim would damage our credibility.

We need two things, and you must keep them **clearly separate**:
1. **Facts with sources** (sections 1-11 of your answer).
2. **Your own ideas and suggestions** (a separate section at the end, clearly labelled as ideas).

## 1. The project in brief

- **Competition:** FinYology, a fintech competition run through an Egyptian university in partnership with a bank in Egypt. Each team builds an AI and data science solution to one of the organisers' problem statements. We present to our professor and then to a committee from the bank.
- **Problem statement 7 (word for word):** "A bank trying to serve remote customers but cannot guarantee the quality of KYC done by other agents. So what can we do to ensure quality of KYC done by other agents?"
- **Our proposed solution (draft):** a platform for a bank's compliance team that:
  - scores the **quality and risk of each customer file** opened or updated by an agent (completeness, internal consistency, unusual patterns);
  - scores the **risk of each agent** (sudden volume spikes, unusual hours, many accounts sharing a phone number or device, later problems with accounts the agent opened);
  - links files that share a phone number, device, photo, or address, to reveal possible fraud rings or mule accounts;
  - plans **risk-based audits**, so that auditors with limited time review the riskiest files first, while keeping some random checks;
  - explains every score in plain language. An employee always makes the decision, and agents are not penalised just for serving rural or low-income customers.
- **Constraints:** a team of four data science students with limited time. The demo will use **synthetic data**, clearly labelled as synthetic. There will be **no real faces or biometrics**, and the system will be a web app.

## 2. What we already found (please confirm, correct, or update)

Our research snapshot is from 3 December 2026. Most of it comes from news reports and law-firm summaries, **not official texts**. For each line, say whether it is **confirmed, outdated, or wrong**, with an official source if possible.

1. In early November 2026, the Central Bank of Egypt (CBE) issued rules letting banks use contracted **banking agents** for selected services. These include opening accounts, updating customer records, and identifying and verifying customers. Agents may also deliver cards that are not yet activated, and market approved products and provide financial education. Banks need CBE approval to work with agents, and each agent must be accredited. Banks must set up internal control procedures and define the documents required from customers. Agents must display how customers can complain. Agency contracts may last at most three years. (Ahram Online, Zawya, Daily News Egypt, Arab Finance; reported 3-9 Nov 2026)
2. An official reportedly named possible agents: **post offices, telecommunications companies, electronic payment institutions, and government bodies**.
3. A news analysis (Launchbase Africa, 4 Nov 2026) says:
   - each bank must adopt a **board-approved agent policy** covering selection, risk assessment, monitoring, termination, and business continuity;
   - there is **no penalty regime** for banks or agents;
   - the **CBE's agent assessment model has not been published yet**.
4. A CBE circular dated **23 August 2026** set rules for the **Digital Financial Identity** system, which supports remote onboarding (eKYC) and updates to existing customers' data:
   - the system is operated by **Haweya** (حوية), and each customer has one unique digital financial identity;
   - it requires **liveness detection and national ID reading**;
   - according to a Baker McKenzie summary, **an agent's role in identification is limited to cases the approved system cannot process automatically**, under CBE oversight;
   - the rules apply without prejudice to the identification procedures of the Money Laundering and Terrorist Financing Combating Unit (EMLCU).
5. We could not confirm when Haweya went live, or which banks use it. A November 2025 report mentioned plans covering 37 banks.
6. The EMLCU has issued procedures for identifying bank customers and verifying their identities electronically. We do not know the date or the details.
7. In October 2026, the CBE issued **updated anti-money laundering rules** binding on banks and their foreign branches. (EnterpriseAM)
8. In August 2026, the National Telecom Regulatory Authority (NTRA) referred all four mobile operators to prosecutors:
   - many citizens found **mobile lines registered under their national IDs without their knowledge**;
   - NTRA suspended corporate-line sales, which it saw as the main source of unauthorised registrations;
   - no official finding has been published on the cause;
   - rights groups object to requiring biometric data from telecom users.
9. InstaPay fraud: arrests of fraud networks were reported in February and March 2026, and the CBE repeated warnings about sharing OTP codes on 26 August 2026.
10. Some banks allow **cardless ATM cash deposits**, limited to about EGP 30,000 a day (HSBC Egypt and ABK Egypt websites).
11. Data protection: the Personal Data Protection Law (No. 151 of 2020) reportedly does **not** apply to personal data held by the CBE and banks it supervises, except money-transfer and exchange companies (Article 3 of the law issuing the PDPL). It **does** apply to non-bank companies.
12. The Egyptian national ID number has 14 digits. It reportedly encodes:
    - the century and the date of birth;
    - the governorate code;
    - a sequence number whose last digit shows gender;
    - a check digit.

## 3. Research questions (in priority order)

For each question, search in **both Arabic and English**, because official Egyptian sources are often only in Arabic.

**Q1. The CBE banking agent rules (November 2026)**
Find the official Arabic title, circular number, and date. Then answer:
- Who can be an agent, and what are the accreditation conditions?
- Which services may agents provide, and what limits apply?
- What must banks do to select, monitor, audit, and report on agents? Are there key performance indicators, inspection frequencies, or required controls?
- Who is liable for an agent's mistakes, and what penalties apply?
- What records must agents and banks keep?
- Has the CBE published an **agent assessment model** or any template for evaluating agents?

*Arabic search terms:* البنك المركزي المصري قواعد تنظيم وكلاء البنوك ؛ الوكيل المصرفي فتح الحسابات التحقق من الهوية ؛ اعتماد الوكلاء المصرفيين

**Q2. The Digital Financial Identity system (Haweya)**
- What exactly does an agent do in this system, and which cases go to agents?
- Is the system live? Which banks have joined?
- How are identity errors and fraud handled?
- How are data shared with the Civil Status Organization (مصلحة الأحوال المدنية)?

*Arabic:* منظومة الهوية المالية الرقمية ؛ شركة حوية ؛ التعرف على عملاء البنوك والتحقق من هوياتهم إلكترونيا

**Q3. Anti-money laundering and KYC rules that apply to agent channels**
- What do the EMLCU procedures for electronic identification require?
- Are there due-diligence levels (simplified, standard, enhanced), and limits on accounts opened with simplified KYC, such as mobile wallets?
- Must agents report suspicious activity?
- Which red flags in the October 2026 AML rules matter for account opening?

*Arabic:* وحدة مكافحة غسل الأموال وتمويل الإرهاب إجراءات التعرف على العملاء ؛ العناية الواجبة المبسطة ؛ حدود الحسابات والمحافظ حسب مستوى التحقق

**Q4. Agent networks that already exist in Egypt**
- Mobile wallets: how many agents or points of service are there?
- What role do Egypt Post (البريد المصري) and payment networks play?
- Have any banks announced agent partnerships since November 2026?

Include only what you can source, with numbers and dates.

**Q5. Evidence of the problem in Egypt**
- Cases of bank accounts or mobile wallets opened with other people's IDs, or of agent fraud.
- Mule accounts used to receive stolen money.
- Details of the 2026 mobile-line scandal: how many people were affected, its causes, and any investigation results.
- Court cases, official statistics, and CBE or EMLCU warnings.

*Arabic:* حسابات بنكية أو محافظ مفتوحة ببطاقات رقم قومي دون علم أصحابها ؛ خطوط مسجلة بدون علم ؛ الحسابات الوسيطة النصب الإلكتروني ؛ إنستاباي نصب القبض على تشكيل

**Q6. International experience with agent KYC quality**
How do regulators and banks monitor the quality of KYC done by agents in:
- Kenya, India (business correspondents), Pakistan (branchless banking with biometric checks), Bangladesh, Brazil (correspondentes bancários), Nigeria (agent banking guidelines), the Philippines, and Indonesia?

For each country, tell us:
- the required controls, red flags, audit methods (for example mystery shopping), and measured results;
- the lessons learned.

Also include guidance from CGAP, the World Bank, AFI, and FATF on agents and mule accounts.

**Q7. Fraud patterns and red flags**
What are the known fraud patterns, at the agent level and at the level of a customer file? Examples include:
- identity reuse, synthetic identities, and collusion between agents and fraudsters;
- ghost accounts, and recruiting people to open mule accounts;
- tampered documents and shared devices;
- sudden volume spikes and after-hours activity.

Cite FATF, central banks, or other credible sources.

**Q8. Methods, tools, and data**
- Published uses of machine learning, anomaly detection, or graph analytics to monitor agents or detect mule accounts, with measured results if available.
- Methods to choose which files to audit when auditors have limited time.
- Commercial products: give names and features only, not endorsements.
- **Public datasets** we could use or adapt for the demo, with their licences. Examples include IBM's synthetic AML transactions, PaySim, SAML-D, and any KYC or agent datasets.
- The evaluation measures that practitioners use.

**Q9. Fairness and inclusion**
Monitoring could unfairly penalise agents in rural or low-income areas, whose customers may have older IDs or incomplete documents. What evidence or regulator guidance exists on balancing fraud control with financial inclusion?

**Q10. Facts we need to make the synthetic data realistic (sourced only)**
- The structure of the Egyptian national ID number and the governorate codes.
- Mobile number prefixes and their operators.
- Typical opening hours of post offices or agents.
- Typical customer profiles: age, and urban or rural share among the unbanked.
- Typical agent volumes, such as accounts opened per day.

**Q11. Business case**
- Penalties for KYC and AML failures in Egypt (Law No. 80 of 2002 and its amendments, and CBE sanctions).
- Any public figures on the cost of manual KYC review.
- The expected size of agent networks.
- Benefits reported in other countries.

## 4. How to answer

- **Cite every fact** with a link. Prefer official sources:
  - `cbe.org.eg`, `fra.gov.eg`, the EMLCU's official website, `tra.gov.eg` (NTRA), and the Official Gazette (الجريدة الرسمية);
  - then reputable law firms (Baker McKenzie, Chambers, Al Tamimi, Andersen Egypt);
  - then major news outlets (Ahram Online, Daily News Egypt, EnterpriseAM, Zawya, Arab Finance);
  - for international questions, CGAP, the World Bank, AFI, FATF, and central banks.
- Give each source's **publication date**, and say whether it is official, a law firm, news, a vendor, or academic. Mark anything older than 12 months as possibly outdated.
- Give the **official Arabic titles and numbers** of laws, decisions, and circulars.
- If sources disagree, show both and say which you trust more and why.
- If you cannot find something, write **"Not found"**. Do not guess numbers, article numbers, dates, or decision numbers.
- Treat vendor marketing pages and LinkedIn posts as weak sources, and say so.
- Keep quotations short and summarise in your own words.

## 5. Output format (Markdown)

1. **Summary:** the five findings that matter most for a bank platform that checks the quality of KYC done by agents.
2. **Q1 to Q11:** for each, a heading and a short answer, then this table:

| Claim | Source (link) | Source type | Date | Confidence (high / medium / low) |
|---|---|---|---|---|

3. **Corrections to section 2:** mark each of our 12 statements as confirmed, outdated, or wrong, with the source.
4. **Not found:** what you looked for but could not find.
5. **Ideas (yours, not facts):**
   - features a bank's compliance team would value, which our draft does not have;
   - what would make the solution stand out to bankers and regulators;
   - likely objections from bankers or the CBE, and how to answer them;
   - risks we may be missing: legal, privacy, fairness, and fraudsters adapting to the system.
