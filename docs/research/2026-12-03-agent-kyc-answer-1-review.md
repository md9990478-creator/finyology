# Review of research answer 1 (Gemini): KYC done by banking agents (problem statement 7)

- **What this is:** our check of Gemini's answer to [`docs/research-brief-agent-kyc.md`](../research-brief-agent-kyc.md). The answer was pasted into Claude Code on 3 Dec 2026, then sent as a Word document (`Research_Brief_Agent_KYC_Egypt_PS7.docx`).
- **Problem with the answer:** neither the pasted text nor the Word document contains links. Gemini names its sources (for example "CBE Circular PDF", "ComplyArc Analysis", "Elcopttan 2026 Wallet Guide") but does not link them. We therefore checked its claims with our own searches on 3 Dec 2026.
- **Main source found:** the text of the CBE circular itself, dated 3 Nov 2026, as published by Amwal Al Ghad. We saved the Arabic text in [`2026-11-03-cbe-banking-agents-circular-ar.txt`](2026-11-03-cbe-banking-agents-circular-ar.txt). It is signed by Tarek El-Kholy and says the CBE board approved the rules on 28 Oct 2026. **Update, 5 Dec 2026:** the file on `cbe.org.eg` is byte-for-byte the same, so our copy is the official text ([PDF on cbe.org.eg](https://www.cbe.org.eg/-/media/project/cbe/listing/circulars/2026/november/circular-dated-3-november-2026-regarding-agent-banking-regulations.pdf); see [the review of answer 2](2026-12-05-agent-kyc-answer-2-review.md)).
- **Rule for the project:** use only the claims marked **Confirmed**. Everything else must be checked against the official text before it goes on a slide.

Clause numbers below are section first: 7-8 means section 7, item 8. The extracted Arabic text shows the same clause as "8-7".

## 1. What the circular says that matters for problem 7

These come from the circular text. They are our summaries, not translations.

| Clause | What it says |
|---|---|
| 3 | The term "service provider" in the financial inclusion rules (circular of 17 Jul 2019) and in the explanatory memo of 24 Mar 2021 is replaced by "banking agent". The circular does **not** say it replaces those rules. |
| 4-1 to 4-7 | Seven permitted activities: (1) identify and verify customers and update their data and documents under EMLCU due-diligence procedures; (2) the same electronically, through the Digital Financial Identity system; (3) receive and complete requests for banking transactions, such as opening accounts, updating data, issuing cards, transfers and cheque books, and send them to the bank; (4) complete loan and credit card application forms, not contracts, cheques or bonds; (5) deliver bank cards that are not activated; (6) host financial education campaigns; (7) market the bank's products with material printed by the bank. |
| 5-1 to 5-5 | Five eligible types of entity. CBE-supervised institutions and FRA-supervised non-bank institutions must have had no sanctions in the past two years. FRA entities also need an FRA letter. Government bodies need their ministry's approval, and embassies and consulates need the Foreign Ministry's. Any other entity needs a valid commercial register and tax card, and its owners and senior managers must pass the bank's due diligence and have no criminal or dishonesty convictions. |
| 6-1-1 to 6-1-5 | An agent must be a legal person, must never have been classified as defaulting or faced bankruptcy proceedings, must have **at least two years of track record in its field**, must have adequate infrastructure and staff, and its managers and owners must have integrity, good reputation and financial solvency. Government bodies, embassies and consulates are exempt. |
| 6-2-1 to 6-2-3 | No subcontracting. The agent may not work only as a banking agent, and may not use the word "bank" in its logo or advertising. |
| 6-2-4 | Agents deal only with the account holder, **not through a proxy or authorised person**. Education and marketing are open to everyone. |
| 6-2-5 | The agent must give the bank all reports required for AML/CFT. |
| 6-2-6 | The agent must tell the bank as soon as it decides to close an outlet. The bank must make sure its signs are removed and that it has received all documents for transactions done up to the closure. |
| 6-2-7 | The agent must report cyber, information security, operational and fraud incidents to the bank, within a set time frame. The circular does not state the time. |
| 7-1 | The bank needs a board-approved agency policy. It must cover selection criteria, **a periodic assessment of the risk of using each agent**, continuous monitoring, due diligence on agents, technical support, termination, contingency plans and conflicts of interest. |
| 7-2 | Agent risk is part of the bank's money laundering and terrorist financing risk assessment. |
| 7-3 | **The bank must make sure the agent applies the bank's customer identification, verification and update procedures.** |
| 7-4 | The bank decides which services each agent may provide, based on a risk study. |
| 7-5 | Prior CBE approval before contracting with an agent, and before renewing or changing the contract. The CBE keeps a register of approved agents. |
| 7-7 | **The bank must monitor all agents to assess and deal with systemic risks, such as services applied incorrectly or breaches of the contract.** |
| 7-8 | **The bank bears full and final responsibility for using agents, for applying these rules and the AML/CFT rules, and for everything its agents do.** |
| 7-10 | Inspections of agents must be part of the bank's **annual internal inspection plan**. |
| 7-11 | The bank needs procedures to check regularly that each agent meets its contract duties, **to avoid material or repeated violations**. |
| 7-12 | The bank must publish a list of its agents and their services on its website and in its annual report, and give customers a way to check that an agent really works for the bank. |
| 7-14 | Agents' staff must be trained before they start, at least in AML/CFT, the bank's products, and conduct and complaints. |
| 8-1-4 | The bank's first expansion plan should favour governorates with low financial inclusion, in coordination with the CBE's Financial Inclusion Sector. |
| 8-1-6 | Banks must submit an **agent assessment model that the CBE will send to banks**. It must check that agents are competent and have suitable management structures and funding. |
| 8-2 | Each new agent contract needs written CBE approval. The bank must send many documents, including the agent's I-Score report, the area it will cover **with its working hours**, and, for a former agent of another bank, why that contract ended. |
| 8-2-3, 8-2-4 | Approval lapses if the agent does not start within six months. Any change needs prior approval. The CBE must be told at least one month before a contract is ended, with the reasons. |
| 9 | Every bank must send a **quarterly report to the CBE's Financial Inclusion Sector**. At a minimum it covers: number of agents and where they are; transactions per agent by product or service, region, gender and age band; complaints; open outlets with addresses and phone numbers; closed outlets; days without service and average system downtime; and **the number and size of fraud, theft or data-breach incidents at each agent's outlets, with the action taken**. |
| 10 | Contracts last at most three years. They can be renewed for the same period if the CBE is told at least three months before they end. |
| 10-7, 10-9 | The bank, and the CBE, may inspect the agent's systems, documents, records and premises. |
| 10-10 | Services may be provided only from the premises named in the contract. |
| 10-11 | Transaction data and documents belong to the bank. The agent must keep the documents safe **until they are transferred to the bank, within at most 30 working days**. |
| 10-16 | The contract sets the days and hours when agency services are provided. |
| 10-20 | **The agent may not carry out a transaction for a customer unless the customer is physically present, and the agent has checked their identity and seen a valid ID document.** |
| - | The circular contains **no penalty schedule**. Under 10-5, the contract between bank and agent must include penalty clauses, compensation and dispute resolution. |

## 2. Gemini's claims, checked

Status meanings:

| Status | Meaning |
|---|---|
| **Confirmed** | The circular text or at least one other source we found says the same thing. |
| **Partly** | Some details match, but others were not found or differ. |
| **Not found** | We found no support. We cannot use it yet. |
| **Wrong** | Our sources say something different. |

| # | What Gemini says | What we found | Status | Our sources |
|---|---|---|---|---|
| 1 | The CBE board approved the agent rules on 28 Oct 2026, and they were issued by a circular dated 3 Nov 2026. | Both dates are in the circular text. | Confirmed | Circular text (section 1 above) |
| 2 | "Codified in Book 10, Chapter 9 of CBE regulations." | The CBE's Book 10 page shows a last update on 3 Nov 2026. The chapter number was not confirmed. | Partly | [CBE Book 10](https://www.cbe.org.eg/en/laws-regulations/regulations/regulations-book/book-10) |
| 3 | **The bank is fully responsible for what its agents do (clause 7-8).** | Clause 7-8 says so. | Confirmed | Circular 7-8 |
| 4 | Six permitted activities. | The circular lists **seven** (4-1 to 4-7). Gemini merged "receive transaction requests" (4-3) with "complete loan and credit card forms" (4-4). | Partly | Circular 4 |
| 5 | Eligible entities, and agents must be legal persons that may not subcontract or work only as agents, and may not use the word "bank". | All in the circular. The two-year no-sanctions condition applies to **both** CBE-supervised and FRA-supervised institutions (5-1 and 5-2). | Confirmed | Circular 5, 6-1, 6-2 |
| 6 | Private agents need at least two years of track record. | Clause 6-1-3. **Our first review said this was probably a mix-up. That was wrong.** | Confirmed | Circular 6-1-3 |
| 7 | Banks must report quarterly to the CBE Financial Inclusion Sector, covering locations, transactions by product, region, gender and age, complaints, outages and fraud incidents. | Clause 9, with seven required items. Hapi Journal reported the same on 3 Nov 2026. | Confirmed | Circular 9, [Hapi Journal](https://hapijournal.com/2026/11/03/%D8%A7%D9%84%D8%A8%D9%86%D9%83-%D8%A7%D9%84%D9%85%D8%B1%D9%83%D8%B2%D9%8A-%D8%A5%D9%84%D8%B2%D8%A7%D9%85-%D8%A7%D9%84%D8%A8%D9%86%D9%88%D9%83-%D8%A8%D8%AA%D9%82%D8%AF%D9%8A%D9%85-%D8%AA%D9%82%D8%A7/) |
| 8 | Agent inspections must be in the bank's annual internal audit plan. | Clause 7-10. | Confirmed | Circular 7-10 |
| 9 | Customer data must be handed back within 30 working days **when the contract ends**. | Clause 10-11 sets a limit of 30 working days for the agent to transfer transaction documents to the bank. It is **not** limited to the end of a contract. Closures and endings are covered separately in 6-2-6 and 10-18. | Partly | Circular 10-11 |
| 10 | **The CBE did not publish an agent scoring template, so banks must build their own.** | Clause 8-1-6 says the **CBE will send banks an agent assessment model**, which checks competence, management structure and funding. Launchbase Africa (4 Nov 2026) says it has not been published yet. So "banks must build their own" is **wrong**. | Wrong | Circular 8-1-6, [Launchbase Africa](https://launchbaseafrica.com/2026/11/04/from-disruptors-to-form-fillers-egypt-s-fintechs-face-a-new-agent-banking-reality/) |
| 11 | Customers must appear in person with a valid ID, and no proxies are allowed. | Clauses 6-2-4 and 10-20. | Confirmed | Circular 6-2-4, 10-20 |
| 12 | Agents must give the bank all AML/CFT reports (clause 6-2-5). | Clause 6-2-5. | Confirmed | Circular 6-2-5 |
| 13 | The circular has no fine schedule. Breaches lead to sanctions under Law 194 of 2020 and Law 80 of 2002. | No penalty schedule in the circular is confirmed. The link to the two laws was not checked. | Partly | Circular 10-5 |
| 14 | The rules replace the March 2021 financial inclusion rules. *(This came from a news source in our first review, not from Gemini.)* | The circular replaces the **term** "service provider" with "banking agent" in the 2019 rules and the 2021 explanatory memo. It does not say it replaces them. | Wrong | Circular 3 |
| 15 | In Sep 2026 the EMLCU updated its due-diligence procedures for banks and for financial inclusion products, and issued e-KYC procedures. | Confirmed. A search summary of the bank procedures (Sep 2026, on cbe.org.eg) says agents must check their own duties regularly, and that the bank may not hand to an agent the duty of telling customers when their data must be updated. We have not read these parts ourselves. | Confirmed | [Bankygate](https://www.bankygate.com/77517), [EMLCU bank CDD procedures (PDF)](https://www.cbe.org.eg/-/media/project/cbe/page-content/rich-text/aml-and-cft/regulations/update-2026/cdd-procedures-for-banks--ar.pdf) |
| 16 | NTRA received more than 4,000 complaints about mobile lines registered under people's IDs without their knowledge (Aug 2026). | Confirmed by the NTRA spokesperson in the press, 11 Aug 2026. | Confirmed | [Hapi Journal](https://hapijournal.com/2026/08/11/%d8%aa%d9%86%d8%b8%d9%8a%d9%85-%d8%a7%d9%84%d8%a7%d8%aa%d8%b5%d8%a7%d9%84%d8%a7%d8%aa-%d8%a3%d9%83%d8%ab%d8%b1-%d9%85%d9%86-4-%d8%a2%d9%84%d8%a7%d9%81-%d8%b4%d9%83%d9%88%d9%89-%d8%a8%d8%b4%d8%a3/), [Masrawy](https://www.masrawy.com/news/news_economy/details/2026/8/11/3031233/) |
| 17 | 63.3 million mobile wallets at end-March 2026 (CBE Financial Stability Report). | Not found. Search summaries give **60.3 million** at end-March 2026 (Bankygate, citing the Financial Stability Report), 61.5 million at end-Dec 2025 (Al Mal News), and 64.5 million (Amwal Al Ghad, citing the deputy governor). 63.3 may be a misreading of 60.3. Safest wording: "more than 60 million wallets", with the source. | Wrong | [Bankygate](https://www.bankygate.com/202313), [Al Mal News](https://almalnews.com/2131720/تقرير-«المركزي»-61-5-مليون-محفظة-إلكترونية/), [CBE Financial Stability Report, Mar 2026 (PDF)](https://www.cbe.org.eg/-/media/project/cbe/page-content/rich-text/financial-stability/%D8%AA%D9%82%D8%B1%D9%8A%D8%B1-%D8%A7%D9%84%D8%A7%D8%B3%D8%AA%D9%82%D8%B1%D8%A7%D8%B1-%D8%A7%D9%84%D9%85%D8%A7%D9%84%D9%8A---%D9%85%D8%A7%D8%B1%D8%B3-2026-.pdf) |
| 18 | About 48,000 possible agent outlets. | Not in the circular, and not found in three searches. | Not found | - |
| 19 | Mobile wallet limits: EGP 20,000 per transaction, 60,000 a day, 200,000 a month, and at most 3 wallets per ID. | News reports say the CBE raised individuals' limits to 60,000 a day and 200,000 a month in Nov 2023. The 20,000 per transaction and 3 wallets per ID were not found. None of this is in the agent circular. Answer 2 cites different limits for different products: EGP 90,000 a day and 300,000 a month for inclusion accounts (CBE Book 10), and 60,000 and 200,000 for Vodafone Cash. | Partly | [CNBC Arabia, 15 Nov 2023](https://www.cnbcarabia.com/116171/2023/11/15/%D8%A7%D9%84%D9%85%D8%B1%D9%83%D8%B2%D9%8A-%D8%A7%D9%84%D9%85%D8%B5%D8%B1%D9%8A-%D9%8A%D8%B6%D8%A7%D8%B9%D9%81-%D8%A7%D9%84%D8%AD%D8%AF%D9%88%D8%AF-%D8%A7%D9%84%D9%82%D8%B5%D9%88%D9%89-%D9%84%D9%84%D8%AA%D8%B9%D8%A7%D9%85%D9%84%D8%A7%D8%AA-%D8%A8%D8%A7%D9%84%D8%A8%D8%B7%D8%A7%D9%82%D8%A7%D8%AA-%D9%88%D8%A7%D9%84%D9%87%D8%A7%D8%AA%D9%81-%D8%A7%D9%84%D9%85%D8%AD%D9%85%D9%88%D9%84) |
| 20 | AML Law 80 of 2002: up to 7 years in prison and a fine of twice the laundered funds (Art. 14); corporate fines of EGP 100,000 to 5,000,000 for due-diligence breaches. | **Update, 5 Dec 2026, from the FRA consolidated text:** Art. 14 is confirmed. The EGP 100,000-5,000,000 fine is in **Art. 16** and applies to a **company** when an employee commits the offence in its name and for its benefit. Breaching Arts. 8, 9 or 11 (reporting, records, cooperation with the Unit) carries EGP 100,000-500,000 and/or imprisonment under **Art. 15**. Gemini's article list was loose, but its amounts are right. | Confirmed | [Youm7, 2022](https://www.youm7.com/story/2022/10/13/اعرف-مصير-متهم-فى-قضية-غسيل-أموال-بقيمة-5-ملايين/5938233), [FRA copy of the amended law](https://fra.gov.eg/wp-content/uploads/2024/05/%d9%82%d8%a7%d9%86%d9%88%d9%86-%d9%85%d9%83%d8%a7%d9%81%d8%ad%d8%a9-%d8%ba%d8%b3%d9%84-%d8%a7%d9%84%d8%a3%d9%85%d9%88%d8%a7%d9%84.pdf) |
| 21 | India: MuleHunter.ai; business correspondents as a main source of mule accounts; a link to I4C's suspect registry; 60-day debit holds in a Sep 2026 draft. | MuleHunter.ai is confirmed (Dec 2024, no published results). The RBI's **draft** KYC Amendment Directions 2026 (Sep 2026) propose temporary debit holds of at most 60 days, from 1 Apr 2027. The business correspondent and I4C claims were not confirmed. | Partly | [Business Standard](https://www.business-standard.com/finance/news/rbi-innovation-hub-develops-mulehunter-ai-to-combat-mule-account-frauds-124120601042_1.html), [RBI draft](https://www.rbi.org.in/scripts/BS_ViewContent.aspx?Id=5170), [Outlook Money](https://www.outlookmoney.com/banking/rbi-proposes-60-day-cap-on-temporary-debit-holds-for-suspected-mule-accounts) |
| 22 | Nigeria: agent banking guidelines (6 Oct 2025) with know-your-agent checks using BVN and NIN, location limits for terminals, and monitoring of agents' own accounts. | Confirmed. Real-time reporting to NIBSS was not confirmed. | Confirmed | [CBN circular (PDF)](https://www.cbn.gov.ng/Out/2025/CCD/CIRCULAR%20AND%20GUIDELINES%20FOR%20THE%20OPERATIONS%20OF%20AGENT%20BANKING%20IN%20NIGERIA%20OCTOBER%206%202025.pdf), [Mondaq](https://www.mondaq.com/nigeria/financial-services/1756086/the-central-bank-of-nigerias-guidelines-on-the-operations-of-agent-banking-2025-analysis-and-practical-implications) |
| 23 | National ID structure and governorate codes. | Matches what we already believed, but Gemini's only source is a vendor page. The code list has not been checked. | Partly | - |
| 24 | Dataset licences: PaySim CC BY-SA 4.0, IBM AML data CDLA-Sharing-1.0, SAML-D CC BY 4.0. | IBM's GitHub page says the AML data is CDLA-Sharing-1.0 and the code is Apache-2.0 (search summary). PaySim and SAML-D were not confirmed; check their Kaggle pages. | Partly | [IBM AML-Data](https://github.com/IBM/AML-Data) |

**Not checked:** the Kenya, Pakistan, Bangladesh, Brazil, Philippines and Indonesia examples; the CGAP report (May 2026); FATF guidance; the commercial products; mobile number prefixes and opening hours; and the international cost figures, such as 90% false positives and 30-50% reductions. Do not use these until they are checked.

## 3. What this means for problem statement 7

- **The circular puts the problem squarely on the bank.** The bank is fully responsible for its agents (7-8). It must make sure agents apply its identification and verification procedures (7-3), monitor all agents for services applied incorrectly (7-7), check regularly for material or repeated violations (7-11), inspect agents every year (7-10), and report fraud incidents per outlet every quarter (9).
- **Correct framing of the "gap":** the CBE will give banks an **assessment model for approving agents** (8-1-6), but it checks whether an agent is competent, well managed and funded. The circular does not give banks a tool to monitor **the quality of the KYC files** agents produce day to day. Our platform would fill that gap and help prepare the clause 9 report.
- **Do not say:** "the CBE requires every bank to build its own agent scoring model". The circular says the opposite about the approval model.
- **Red flags with a basis in the circular:**
  - work outside the contract's hours (10-16, 8-2-2-16) or outside the named premises (10-10);
  - documents reaching the bank late (more than 30 working days, 10-11);
  - signs that a transaction was done for an absent customer or through a proxy (6-2-4, 10-20);
  - services outside what the bank allowed that agent (7-4).

## 4. Ideas from Gemini worth considering (ideas, not facts)

1. **Compare each agent with similar agents:** for example, rural post offices against other rural post offices in the same governorate, not against city branches.
2. **Tell family sharing apart from fraud:** 2-3 accounts with the same surname and address sharing one phone are different from 5+ unrelated people on one device.
3. **Start without fraud labels:** use rules, anomaly detection and links between files first. Learn from auditors' decisions later, as labels build up.
4. **Follow accounts after they open:** raise an agent's risk if accounts they opened 30, 60 or 90 days ago start to show signs of being mule accounts.
5. **Catch fraud spread across agents:** fraudsters can avoid volume alerts by opening a few accounts a day at several nearby agents. Links across agents, such as shared phones, photos or receiving accounts, can still catch this.
6. **Check the national ID number:** compare its birth date, governorate and gender digit with the file, and flag numbers that cannot exist. The code list must be checked first.
7. **Draft the quarterly report (clause 9):** now confirmed. The platform could fill in the seven required items from its data.
8. **Track outlet closures and contract endings:** check that signs are removed and all documents have arrived (6-2-6, 10-18).
9. **Measure success in bankers' terms:** problems found within a fixed audit budget (precision at K), PR-AUC, false positives by customer group, and the share of alerts that lead to a suspicious transaction report.
10. **Keep some random audits:** keep 10-20% of audits random, to measure what the model misses.

## 5. Still to do

- ~~Find the circular on `cbe.org.eg`~~ Done on 5 Dec 2026: identical file.
- Read the parts of the EMLCU procedures of Sep 2026 that mention agents, especially the e-KYC procedures.
- ~~Read Articles 14-16 of Law 80 of 2002~~ Done on 5 Dec 2026 (row 20).
- Check rows 18, 19, 21, 23 and 24 before using them.
- ~~Compare with the second answer~~ Done: see [the review of answer 2](2026-12-05-agent-kyc-answer-2-review.md).
