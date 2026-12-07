# Review of research answer 2: KYC done by banking agents (problem statement 7)

- **What this is:** our check of the second answer to [`docs/research-brief-agent-kyc.md`](../research-brief-agent-kyc.md). A team member shared it over WhatsApp on 5 Dec 2026 as `README.md`. It is saved unchanged in [`2026-12-03-agent-kyc-answer-2.md`](2026-12-03-agent-kyc-answer-2.md). It is probably ChatGPT's answer; **[TODO]** confirm which tool wrote it.
- **Compared with Gemini's answer** ([review of answer 1](2026-12-03-agent-kyc-answer-1-review.md)): this answer **links every claim**, mostly to official sources (CBE, FRA, NTRA, MCIT, FATF, other central banks). It says "Not found" more often instead of guessing. It also separates claims that Gemini mixed together.
- **What we checked ourselves on 5 Dec 2026:** the official circular and the AML law (section 1). Most other links point to `cbe.org.eg`, which blocks automated reading, so they were **not opened**. Treat those claims as cited but unchecked by us.

## 1. What we checked

| Claim in answer 2 | What we found | Status |
|---|---|---|
| The CBE circular of 3 Nov 2026 is on `cbe.org.eg` ([PDF](https://www.cbe.org.eg/-/media/project/cbe/listing/circulars/2026/november/circular-dated-3-november-2026-regarding-agent-banking-regulations.pdf)). | We opened it in a browser on `cbe.org.eg`. It is **byte-for-byte the same file** as the Amwal Al Ghad copy we saved (SHA-256 `5513f3c5…f197c3`, 317,948 bytes, 12 PDF pages). Our text copy is therefore the official text. | Confirmed |
| Circular clauses cited in Q1 (eligibility, two-year history, activities, approval file, annual inspection plan, quarterly report, 30 working days, the CBE will supply an assessment form, three-year contracts). | All match the circular text we read on 3 Dec. | Confirmed |
| AML Law 80 of 2002, Art. 15: imprisonment and a fine of **EGP 100,000-500,000**, or either, for breaching Arts. 8, 9 or 11. | The FRA's consolidated text says this. The amounts come from Law 36 of 2014; before that they were EGP 5,000-20,000. | Confirmed |
| (Not in answer 2.) Gemini's "corporate fines of EGP 100,000-5,000,000". | The same FRA text, **Art. 16**: when an employee commits the offence in a company's name and for its benefit, the **company** is fined EGP 100,000-5,000,000. The court may also ban its activity for a set period or cancel its licence, and must order the judgment published in two daily newspapers. | Confirmed (for Gemini) |
| (Not in answer 2.) Supervisory measures. | **Art. 16 bis**: the supervisor may issue a warning, require correction within a deadline, or ban, suspend or restrict activity for up to one year. | Confirmed |
| Art. 14: up to 7 years in prison and a fine of twice the laundered funds. | Confirmed in the FRA text. | Confirmed |

Source for the law rows: [FRA consolidated text of Law 80 of 2002](https://fra.gov.eg/wp-content/uploads/2024/05/%D9%82%D8%A7%D9%86%D9%88%D9%86-%D9%85%D9%83%D8%A7%D9%81%D8%AD%D8%A9-%D8%BA%D8%B3%D9%84-%D8%A7%D9%84%D8%A3%D9%85%D9%88%D8%A7%D9%84-1.pdf) (Arts. 14-16 bis, pages 11-12).

## 2. Where answer 2 corrects Gemini or our brief

These are answer 2's claims with official links. We have **not** opened the links unless section 1 says so.

| Topic | Gemini or our brief said | Answer 2 says |
|---|---|---|
| Wallet limits | EGP 20,000 per transaction, 60,000 a day, 200,000 a month, 3 wallets per ID, as general rules. | Financial-inclusion accounts: EGP 90,000 a day and 300,000 a month for specified outgoing activity (CBE Book 10, Dec 2024). Vodafone Cash advertises 60,000 a day and 200,000 a month. These are **different products**, and no single national limit table was found. |
| The "October 2026" AML rules | Issued in October. | The CBE bank CDD circular is dated **28 Sep 2026**. EnterpriseAM reported it on 4 Oct. |
| Agent role in digital identity | The agent's role is limited to cases the system cannot process. | Under the August digital identity rules, failed electronic verification or document reading can send the customer to a branch or an authorised agent. This is a **documented route**, so counting every referral as a failure would be wrong. |
| Shared devices | Many customers on one device is a red flag. | At an agent, **every customer uses the agent's tablet**. A shared agent terminal is normal. The red flag is a customer-controlled device or phone shared by unrelated applicants. |
| Missing documents | A missing document is a defect. | Simplified due diligence applies to eligible inclusion products. A file that lacks evidence required only for **another product** is not defective. Checks must use the product and the rule version in force on the submission date. |
| PDPL | Does not apply to banks; does apply to non-banks. | The exclusion (Art. 3(6) of the issuing law) covers data **held by the CBE and entities it supervises**. Who holds and processes the data matters, so a bank's status alone does not settle an outside vendor's position. |
| Mobile-line scandal | 4,000+ complaints (Aug 2026). | NTRA referred all four operators and restricted corporate-line sales. On 25 Aug the Interior Ministry announced **18 arrests**, including six customer-service employees, and press reported **4,071 lines linked to wallets** seized in that case. A nationwide count of people affected was not found. This does not contradict the 4,000+ complaints. |
| Network size | About 48,000 possible outlets. | No such figure. Published units differ: Vodafone Cash says over 400,000 deposit and withdrawal locations; Fawry reports 368,200 POS terminals; Egypt Post has over 4,600 offices. These cannot be added together, and none counts approved banking agents. |
| Dataset licences | PaySim CC BY-SA 4.0, SAML-D CC BY 4.0. | PaySim CC BY-SA 4.0 (secondary inventory). SAML-D version 2 is **CC BY-NC-SA 4.0**. The non-commercial term matters for a later bank pilot. |
| National ID check digit | Formula unpublished. | Same: no issuer specification was found. Answer 2 gives a governorate code table from a Bibliotheca Alexandrina guide, checked against CAPMAS coding. |
| Mobile prefixes | 010, 011, 012, 015. | Same, from NTRA allocations published by the ITU. Because of number portability, the prefix may not show the current carrier. |

## 3. Ideas from answer 2 worth using (ideas, not facts)

1. **Make the bank's auditor the main user:** "which ten files to inspect today, what evidence to ask for, and whether the problem was fixed."
2. **Make checks depend on the product and the date:** each file is checked against the requirement that applied to its product and channel on its submission date. A missing item, an allowed exception and a suspected identity link are shown separately.
3. **Agent pages show the denominator:** confirmed problems per reviewed comparable file, the sample size, how files were chosen for review, and the uncertainty. Hide league tables for small samples.
4. **Separate link types:** customer device, shared agent terminal, household phone, address and document token are different kinds of links.
5. **Fixing problems is part of the product:** coaching, corrected records, escalation, recheck dates, the agent's chance to explain, and a **second reviewer before any adverse action**.
6. **Evidence for the quarter:** rebuild the clause 9 counts as they stood on a date, trace any total back to its files, and track the 30-working-day document handover.
7. **Synthetic data with tokens:** names such as `DEMO-PERSON-0042`, non-dialable phone tokens, random photo tokens, and a "Synthetic demonstration" label on every screen and export.
8. **Planted look-alike cases:** a rural evening campaign on one approved tablet with all evidence present, against an outlet where one customer phone is used for unrelated applicants. Also a real customer who later becomes a mule, to show that later harm does not prove poor onboarding.
9. **A fair evaluation:**
   - compare random review, product-aware rules, and rules plus links with the **same review budget**;
   - hold out later weeks and agents the model has not seen;
   - freeze the scenarios before comparing methods;
   - never report the targeted queue's hit rate as the overall defect rate, because that needs a separate random sample.
10. **Return on investment:** time the same reviewers with and without the tool. Labour value = files reviewed × minutes saved per file ÷ 60 × hourly cost, minus running costs. Count avoided losses only when they can be attributed.
11. **A split for four people:** rules and sources; synthetic data and evaluation; links and ranking; web app and case history.

## 4. Still to do

- **[TODO]** Confirm which tool wrote answer 2.
- Open the main CBE links that cite the digital identity rules (Book 17, chapter 4) and the inclusion limits (Book 10, chapter 3). `cbe.org.eg` blocks automated reading, and opening these PDFs in the browser starts a download, so a team member should download them.
- Check the 18 arrests and the 4,071 lines in the two linked news reports.
- Check the BAF dataset (not mentioned in either answer): licence, columns and size.
