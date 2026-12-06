# Who checks the agent? KYC quality assurance for an Egyptian bank

**FinYology · Problem statement 7 · Research cutoff 3 December 2026**

> “A bank trying to serve remote customers but cannot guarantee the quality of KYC done by other agents. So what can we do to ensure quality of KYC done by other agents?” — competition wording supplied by the team

## Five findings for the committee

1. **The bank owns the outcome.** An authorised agent can verify a customer and forward a completed account-opening application. The bank completes processing and retains ultimate responsibility. The relevant instrument is dated **3 November 2026**. [CBE, §§4 and 7][r01] · [Responsibility][r03]
2. **The bank already has concrete oversight work.** Agent inspections belong in its annual internal inspection plan. Quarterly reporting covers agent activity, complaints, outages and incidents. An audit queue can serve an identifiable bank function. [CBE, §7][r03] · [§9 reporting cadence][child0] · [reportable incidents][ag0]
3. **Egypt has two relevant workflows.** The November rules cover ordinary agent-assisted identification. Under the August digital identity rules, unsuccessful electronic verification or document reading can trigger referral to a branch or an authorised agent. A fallback is a documented workflow, so counting all referrals as failures would distort quality. [Agent activities][r01] · [CBE fallback rule][edate0]
4. **There is Egyptian evidence of identity misuse, with a clear limit on what it proves.** An August investigation described telecom and intermediary staff registering lines using identity copies without customers present. A February fraud investigation traced stolen money to electronic wallets. Neither investigation measures defects at agents accredited under the later November rules. [August investigation][rights1] · [February investigation][case20]
5. **A defensible comparison exists for inclusion.** FATF documents Egypt’s simplified identification measures for eligible low-risk customers. A file missing evidence required only for a different product should not count as a defective file. [FATF Egypt case][fat0] · [CBE product limits][limits0]

**Reading the evidence.** Each section has a claim table. High confidence indicates direct support for the narrow claim, medium indicates secondary or context-limited evidence, and low indicates a weak proxy. “Not found” means the reviewed Arabic and English sources did not establish the point. Dates are publication or instrument dates where available. “Period” identifies a reporting period only. **† means older than 12 months and possibly outdated**; “n.d.” means a reliable publication date was not visible. Older rules describe the cited version. The last section contains proposed design choices.

## Q1. What does the Egyptian banking-agent circular require?

**Official title:** كتاب دوري بتاريخ 3 نوفمبر 2026 بشأن القواعد المنظمة للوكلاء المصرفيين. A separate serial number was **Not found** in the CBE catalogue. The operative distinctions are legal entity versus outlet, eligibility versus written approval, and application intake versus bank decision. [CBE catalogue][r05] · [Definitions][r00] · [Activities][r01] · [Approval file][r02]

| Claim | Source (link) | Source type | Date | Confidence |
|---|---|---|---|---|
| The rule covers Egyptian banks, including foreign-bank branches, and contracted agents. An agent is a legal entity operating through its head office, branches or fixed/mobile outlets. | [CBE §2–3][r00] | Regulator | 3 Nov 2026 | High |
| Eligible categories include CBE-supervised financial institutions, FRA-supervised non-banks with FRA clearance, ministries/government entities and bodies under their supervision with permission, and Egyptian diplomatic posts with ministry approval. The first two categories have a two-year sanctions lookback. | [CBE §5][r01] | Regulator | 3 Nov 2026 | High |
| Other applicants need current commercial and tax registration and checks on owners and senior managers. Ordinary minimums include two years’ operating history, suitable staff/infrastructure, solvency and integrity, and no prior default classification or bankruptcy petition. Specified public and diplomatic bodies have exemptions. Agents cannot delegate their contractual duties onward. | [CBE §§5–6][r07] | Regulator | 3 Nov 2026 | High |
| Permitted work includes identification and updates, electronic identification through the approved system, collecting and forwarding banking applications, completing loan/card requests excluding contracts, cheques and notes, delivering inactive cards, education and marketing using bank-printed material. The contract limits the agent’s services and outlets. | [CBE §4][r01] · [§10][r04] | Regulator | 3 Nov 2026 | High |
| The board approves the bank’s agency policy. The bank needs internal controls, risk/compliance sign-off, geographic and continuity plans, checks on agent competence and prior written CBE approval for **each new agent contract**. The submission includes conflicts, ownership, criminal records and financial standing. Approval lapses if the agent does not commence within six months. | [CBE §7][ag1] · [§8][r02] · [§8.2.3][child0] | Regulator | 3 Nov 2026 | High |
| Bank duties include periodic verification, inclusion of agent inspections in the annual internal inspection plan, staff training before activity, and a public agent/service list promptly updated online and included in the annual report. A mandatory visit interval for each individual outlet or a numerical KYC score threshold was **Not found**. | [CBE §7.8–7.14][r03] | Regulator | 3 Nov 2026 | High |
| Quarterly return to CBE Financial Inclusion covers agents/geography, activity by agent/product and demographic breakdown, complaints, open/closed outlets, service interruption and fraud/theft/data breaches and action taken. These are reportable indicators. The sources give no automatic disciplinary score. | [CBE §9.1–3][child0] · [§9.4–7][ag0] | Regulator + news | 3 Nov 2026 | High |
| Bank retains ultimate responsibility. Contracts run up to three years and may renew for similar terms with at least three months’ advance notice to CBE. Contracts address penalties, compensation and disputes. Notices at outlets explain complaint routes to the bank. | [CBE §7.8][r03] · [§10][ag0] · [§10.12][r04] | Regulator | 3 Nov 2026 | High |
| Transaction documents belong to the bank. Agent secures them until transfer within **30 working days**; confidentiality continues after termination. This transfer deadline differs from the bank’s AML retention duty (Q3). CBE says it **will supply banks** an agent-assessment form. A public downloadable form or evidence of private distribution was **Not found**. | [CBE §10.11][r04] · [§8.1.6][r02] | Regulator | 3 Nov 2026 | High |

## Q2. When does Haweya send someone to an agent?

The August instrument is **القواعد المنظمة لخدمات منظومة الهوية المالية الرقمية للتعرف على عملاء البنوك والتحقق من هوياتهم إلكترونياً**. The digital exception route is narrower than the general agency authority in Q1. [CBE announcement][r17] · [CBE exception rule][edate0]

| Claim | Source (link) | Source type | Date | Confidence |
|---|---|---|---|---|
| Haweya operates the approved platform. One unique financial identity number is created per customer even when different supported documents are used. Functions include remote identification and updating records. | [CBE operator duties][dfi0] · [Baker McKenzie][r10] | Regulator + law firm | 23 Aug / 2 Sep 2026 | High |
| Supported document reading and a live image matched to the identity document form part of verification. Where verification or reading fails, route the person to a participating bank branch or authorised agent for additional checks. Bank identifies service locations with tablets. | [CBE reading/liveness][dfi1] · [referral rule][edate0] | Regulator | 23 Aug 2026 | High |
| The platform must securely connect to trusted sources, including Civil Status, after CBE approval. Operator periodically reviews identification accuracy with banks. Agent staff actions must be auditable; copying outside the approved platform is prohibited. Suspected data misuse or leaks require immediate notice to the bank and corrective action. Direct registry access for student software, a public API, matching thresholds or a public fraud-resolution SLA were **Not found**. | [CBE connection/accuracy][dfi0] · [agent audit trail][edate1] | Regulator | 23 Aug 2026 | High |
| November 2025 reporting described a project/website and prospective coverage of 37 banks. August 2026 sources announce rules. A dated retail production launch, bank-by-bank production roster or current adoption count was **Not found**. | [Trade report distinguishing website/app][idf2] · [Ahram][idf1] · [CBE][r17] | Trade/news + regulator | 13 Nov 2025† / 23 Aug 2026 | Medium |

## Q3. Which AML and due-diligence obligations follow the file?

The CBE lists **كتاب دوري بتاريخ 28 سبتمبر 2026 بشأن اجراءات العناية الواجبة بعملاء البنوك**. The electronic-identification procedures and general bank CDD are distinct documents. The widely circulated October story was dated **4 October**. [CBE register][ek0] · [first electronic issuance][ef0] · [October coverage][r11]

| Claim | Source (link) | Source type | Date | Confidence |
|---|---|---|---|---|
| EMLCU’s board approved the first electronic bank identification procedures in September. The CBE digital rules expressly refer to EMLCU procedures and supported IDs. The first-phase procedures cover natural persons acting for themselves as beneficial owners, require checking negative lists before dealing, and require risk assessment, ongoing training and contractual inspection access. The reviewed Unit-authored PDF is hosted by a banking publication. A separate decision serial was **Not found**. | [EMLCU first edition, §§1 and 4][unit0] · [Economy Plus][ef0] · [CBE][edate0] | Unit-issued text on press mirror + regulator | 28 Sep / 23 Aug 2026 | Medium |
| The supervisory controls cover banks in Egypt and their foreign branches. Overseas implementation is subject to host-law restrictions and additional measures where appropriate. Risk-based acceptance applies. One reported USD 15,000 threshold concerns occasional transactions; it is unsuitable as an account-opening threshold. | [CBE scope][r13] · [Enterprise][r11] | Regulator + news | Book 17, n.d. / 4 Oct 2026 | High on scope; medium on threshold |
| The September package has distinct general-bank, inclusion-product and mobile-payment procedures. Simplified CDD is available for eligible inclusion products. The CBE chapter specifies low risk and requires further measures when risk changes. Ordinary CDD and additional checks depend on customer/product risk. A single nationwide three-tier limit table covering every channel was **Not found**. | [General][general0] · [inclusion][finnew0] · [mobile][walnew0] · [CBE rules][limits0] · [FATF][fat0] | EMLCU texts on press mirror + CBE + FATF | Sep 2026 / Dec 2024 limits† / Jun 2025† | High |
| Published individual inclusion-account limits are EGP 90,000 daily and 300,000 monthly for the specified outgoing activity; the bank sets the balance cap. Vodafone Cash separately advertises EGP 60,000 daily, 200,000 monthly and 200,000 maximum held. These concern different products. | [CBE amounts][limits0] · [scope of debits][limits1] · [Vodafone Cash][wallet0] | Regulator + operator | Dec 2024† / operator n.d. | High for cited versions |
| Agents supply AML reports to the bank and notify it of defined incidents. Article 8 of the AML law requires obliged institutions to notify the Unit immediately of suspicious transactions or attempts regardless of value. A general requirement for every agent employee to file independently with EMLCU was **Not found**; a separately obliged entity’s own duties need individual analysis. | [CBE §6][r07] · [incident reporting][ag1] · [AML law][recs0] | Regulator + statute | Nov 2026 / 2002 as amended† | High |
| Article 9 generally requires transaction, customer and beneficial-owner records for at least five years from end of dealings or account closure as applicable; the Unit or investigating authorities can require longer. An authoritative October checklist naming after-hours openings or shared devices as per se violations was **Not found**. | [AML law, art. 9][aggen0] · [CBE circular catalogue][ek0] | Statute + regulator | 2002 as amended† / Sep 2026 | High |
| CBE's AML controls require banks to use its illustrative indicators as a minimum and update their own. Its separate beneficial-owner guide gives opening-relevant examples: refusal to provide normal supporting information, an unexplained authorised signatory, or an unverifiable corporate address. These warrant investigation in context; the last example concerns companies. | [CBE AML controls §10][septkey0] · [CBE beneficial-owner guide][flag20] | Regulator | Book 17, n.d. | High |

## Q4. Which networks already reach customers?

Egypt has several large distribution networks. Their published units differ. Adding these counts would double-count some locations and misstate the number authorised for bank KYC. [Vodafone][wallet0] · [Fawry][faw0] · [CBE authorisation][r02]

| Claim | Source (link) | Source type | Date | Confidence |
|---|---|---|---|---|
| Vodafone Cash advertises over **400,000 deposit/withdrawal locations**, including retailers, payment networks and ATMs. NTRA reports **2.22 billion telecom-wallet transactions** in H1 2026. Neither figure counts distinct people or approved KYC agents. | [Vodafone][wallet0] · [NTRA][net0] | Operator + regulator | n.d. / H1 2026 period | High for the stated units |
| Fawry reports **368,200 POS terminals** and **471 million mobile-wallet transactions** for 9M 2026. A terminal is a device; one merchant may have several devices. | [Fawry operating KPIs][faw0] | Issuer, self-reported | 9M 2026 period | High for reported KPIs |
| Egypt Post’s Ramadan announcement covered **over 4,600 offices**, plus kiosks and mobile units. The government describes postal, financial and government services delivered through that network. | [Postal notice][post0] · [Cabinet][official0] | Government | 18 Feb / 7 Nov 2026 | High |
| A deduplicated national wallet-agent count, November-regime bank/agent partnership with named bank and dated approval, and official projected size were **Not found**. The CBE requires each participating bank to publish its list. | [CBE publication duty][r03] · [CBE announcement][partners0] | Regulator | 3 Nov 2026 | High on publication duty |

## Q5. What evidence of harm exists in Egypt?

The clearest local evidence concerns the handling of identity documents at telecom outlets and the use of wallets to receive stolen funds. These are different stages of a fraud and the evidence should be presented separately. [Investigation][rights1] · [InstaPay case][case20]

| Claim | Source (link) | Source type | Date | Confidence |
|---|---|---|---|---|
| NTRA referred all four operators to prosecutors following complaints of lines registered without users’ knowledge. It suspended new corporate-channel sales/activations and ordered checks on existing corporate lines. A verified nationwide count of affected people was **Not found**. | [MCIT meeting][rights0] · [Ahram account of referral][r25] | Ministry + news | 10–11 Aug 2026 | High |
| On 25 August authorities announced **18 arrests**, including six customer-service employees. Investigators described misuse of ID copies and sales through intermediaries. Press reported seizure of **4,071 lines associated with wallets**. This is a seizure count in one case. Final judgments and the nationwide breakdown by cause were **Not found**. | [Ahram citing Interior Ministry][rights1] · [Al Shorouk seizure report][court1] | News reporting investigators | 25 Aug 2026 | Medium |
| Egyptian rights organisations objected to mandatory face or fingerprint collection for telecom service and reported complaints involving linked wallets. Their statement establishes their position; it does not determine liability. | [EIPR joint statement][bio0] | Civil society | 24 Aug 2026 | High on position |
| A February investigation linked InstaPay theft to a fake app, captured credentials and wallets activated by local handlers. This supports a receiving-wallet scenario; the onboarding histories of those wallets were not established. A general CBE warning about sharing OTPs was reported in August. A separate March arrest meeting the brief’s description was **Not found**. | [Ahram][case20] · [Masrawy on CBE warning][mp0] | News | 14 Feb / 26 Aug 2026 | Medium |
| A published court judgment or defect rate specifically for files opened via Egypt’s new banking-agent framework was **Not found**. The CBE subsequently specified that the bank must monitor the channel. | [CBE monitoring rule][ag1] | Regulator | 3 Nov 2026 | High on rule only |

## Q6. How do eight other markets supervise agents?

The source column pairs the control with observed practice or a measurable outcome where available. Network size measures reach. A causal estimate of how much a specific agent control reduced KYC defects was **Not found** for any of the eight markets. The final column of prose within each claim identifies what an auditor can observe.

| Claim | Source (link) | Source type | Date | Confidence |
|---|---|---|---|---|
| **Kenya.** Document agent due diligence, specify rechecks, early warnings and corrective actions, and provide ongoing monitoring staff. CBK reports 93,341 commercial-bank agents in 2025. Observable evidence includes the last recheck and disposition of a warning. | [CBK guideline §5.5][ken0] · [CBK sector report][kenout0] | Regulator | 2010† / 2025 period | High |
| **India.** Authorised business correspondents can receive certain periodic KYC declarations, authenticate submissions and acknowledge receipt. The bank updates the record and informs the customer. An industry survey documented regular/surprise field visits, form tracking and internal audits; 77% of surveyed network managers reported reputation/status as a selection criterion. | [RBI master direction][ind0] · [amendment][ind1] · [field practice][ires1] · [survey result][ires2] | Regulator + circular mirror + field research | 12 Jun 2025† / 2015† | High on rule; medium on survey |
| **Pakistan.** SBP required biometric verification for agent cash-in/out from 31 Jan 2024, prioritising equipment for higher terrorist-financing-risk areas. In Jul–Sep 2026 it reported 948,087 agents and 289,824 active agents. The activity denominator matters when interpreting exceptions. | [SBP directive][pak0] · [quarterly data][pakout2] | Regulator | 25 Oct 2023† / Q3 2026 period | High |
| **Bangladesh.** Banks and agents follow BFIU KYC forms. The framework links monitoring to suspicious-transaction reporting, regular returns and fraud/forgery reporting. June 2025 counts distinguish 15,373 agents from 20,557 outlets; 85.45% of outlets were rural. | [Bangladesh Bank guidance][ban0] · [prudential guidelines][ban1] · [coverage][market0] | Regulator | Guidance n.d. / Jun 2025 period† | High |
| **Brazil.** CMN Resolution 4,935 requires internal audit to evaluate quality controls annually; the supervisor can require corrective measures including suspension or termination. The public register identifies service points, institutions, municipalities and services. The central bank counted 241,014 correspondents in Dec 2024. | [Consolidated resolution][bra0] · [annual audit clause][braz20] · [register][brout0] · [count][brout1] | Regulator | 29 Jul 2021†, updated 1 Dec 2025† / 2024 period† | High |
| **Nigeria.** Guidelines distinguish principal, super-agent and agent and prescribe limits for agent cash operations. The circular scheduled agent location and exclusivity provisions for 1 Apr 2026. CBN reported 2,087,818 SANEF agents at end-2025. A transaction tied to the wrong outlet or principal can be investigated against an actual contract. | [CBN circular][nig0] · [roles and limits][nig2] · [stability report][nigout0] | Regulator | 6 Oct 2025† / Dec 2025 period | High |
| **Philippines.** BSP makes the bank accountable for its cash agents and requires mechanisms for the public to verify an agent and lodge complaints. Its historical report counted over 58,417 cash agents and over 84,299 e-money agents in 2020, two distinct categories. Complaints can identify a location needing inspection. | [BSP M-2021-031][ph0] · [BSP inclusion report][phout1] | Regulator | 2021† / 2022 report† | High |
| **Indonesia.** Laku Pandai rules require due diligence, written agreements, responsibility for covered services, routine and ad hoc supervision, coaching and/or sanctions. OJK reported 1,507,463 individual and business agents for Q2 2024. Supervision includes correcting an identified problem. | [POJK 1/POJK.03/2022, art. 20][indo0] · [OJK figures][indoout1] | Government regulation + regulator | 2022† / Q2 2024† | High |
| **Cross-market guidance.** CGAP describes mystery shopping as a way to observe actual service. The World Bank discusses supervising networks through providers and targeted agent checks. AFI’s toolkit covers off-site and on-site market-conduct supervision. FATF addresses mule networks, follow-up and proportionate inclusion controls. Mystery shopping is a supervisory method; an Egyptian requirement to use it was **Not found**. | [CGAP][cg0] · [World Bank][wb20] · [AFI][aid0] · [FATF fraud indicators][real2] · [FATF inclusion][fat0] | International policy/research | CGAP/WB n.d.; AFI older edition†; FATF 2023† / Jun 2025† | High on methods |

## Q7. Which red flags have evidence?

A KYC defect, an indication of identity misuse and subsequent suspicious transfers are three different findings. For each signal the reviewer needs the source event, its time and an alternative explanation. [FATF fraud indicators][real2] · [FCA file review][fca1] · [Egyptian investigation][rights1]

| Claim | Source (link) | Source type | Date | Confidence |
|---|---|---|---|---|
| **File/identity.** Stolen identity evidence can be reused. Synthetic identity fraud combines information to fabricate an identity. A genuine person's details may also be used without consent. The Egyptian case documents suspected misuse of copied IDs. A duplicated scan alone cannot distinguish these mechanisms. | [Federal Reserve][fed1] · [Egyptian case][rights1] | Central bank + news | Fed n.d. / 25 Aug 2026 | High on typologies |
| **Linked accounts.** FATF identifies one device or static IP used for multiple account holders as a potential indicator, and describes rapid incoming funds followed by onward transfers or cash-out. Distinguish a customer-controlled device from a legitimate agent terminal shared across every intake. | [FATF device indicators][real2] · [FATF cash-out guidance][real1] · [CBE agent tablets][edate0] | International standard setter + regulator | 2023† / 2026 / Aug 2026 | High |
| **Agent conduct.** The Egyptian investigation described suspected employee/intermediary collusion and absence of the named customer. CBE requires approved operating hours and physical customer presence for agent transactions under §10.20. A spike in volume or activity outside a schedule is a review hypothesis; a national predictive threshold was **Not found**. | [Ahram][rights1] · [CBE §10.16/10.20][r04] | News + regulator | Aug / Nov 2026 | High on control; medium on allegation |
| **Mule versus ghost file.** A mule may be a real person recruited, sometimes without understanding the scheme; onboarding may pass. A fabricated or unauthorised file raises a different question about who consented. FCA observed firms performing individual assessments of flagged applicants. | [UK FCA challenger banks][fca0] · [FCA detection review][fca1] | Regulator | 2022† / review n.d. | High |

## Q8. What can the team measure with public tools and data?

The strongest transferable evidence concerns **payment networks**. Published agent-file audit labels from an Egyptian bank were **Not found**. A transaction-fraud label cannot establish that the original KYC review was defective. [BIS Hertha][ml0] · [IBM data description][ibm2] · [SAML-D paper][sdc1]

| Claim | Source (link) | Source type | Date | Confidence |
|---|---|---|---|---|
| BIS and the Bank of England tested payment analytics on synthetic data. Additional system-level intelligence helped institutions identify **12% more illicit accounts** than their baseline. This was relative improvement in an experiment; the outcome was account detection. Aurora also compared collaborative analytics with siloed rules and measured false positives. | [BIS Hertha][ml0] · [report summary with result][cg20] · [BIS Aurora][ml1] | Central-bank research + report mirror | 5 Jun 2025† / Aurora phase 1 2023† | High on experiment |
| Targeted selection can concentrate inspection on problematic agents. Probability sampling serves a different purpose: estimating performance across the population. Selection method changes which conclusions a reviewer can draw. | [CGAP supervision table][cg2] · [PCAOB sampling guidance][sampling1] | Supervisory research + audit standard, analogy only | CGAP 2015† / PCAOB 2024 edition† | High on method |
| Practitioners report detected accounts and false positives; the UK FCA also measures suspected mule offboarding and cautions that growth can reflect improved detection or customer growth. These metrics have different denominators. | [BIS][ml0] · [Aurora][ml1] · [FCA survey][kpi0] | Central banks + regulator | 2023†–2025† / Sep 2026 | High |
| Commercial examples: NICE Actimize IFM Mule Detection describes transaction anomaly and account-link detection; Quantexa describes entity resolution, network generation and an investigator interface. Vendor-supported material is weak evidence of effectiveness. | [NICE product sheet][product0] · [Quantexa product analysis][v20] | Vendor / vendor-distributed analyst paper | n.d. / older edition† | Medium on features; low on efficacy |
| **IBM AML-Data.** Entirely synthetic transfers with laundering labels. Actual data are **CDLA-Sharing-1.0**; repository code is Apache-2.0. Suitable for testing downstream transaction links. | [IBM repository and licence notice][ibm2] | Dataset publisher | n.d. | High |
| **PaySim.** Simulated mobile-money transactions labelled for fraud. A licence inventory reports **CC BY-SA 4.0** for the ealaxi Kaggle release. Attribution/share-alike terms attach to that release. | [Dataset listing](https://www.kaggle.com/datasets/ealaxi/paysim1) · [licence inventory][paid1] | Dataset host + secondary metadata | Licence check 1 Aug 2026 | Medium |
| **SAML-D.** Synthetic transaction monitoring with AML typologies. Version 2 metadata report **CC BY-NC-SA 4.0**; the non-commercial restriction matters for a later bank pilot. The associated notebook and research paper have their own terms. | [Dataset listing](https://www.kaggle.com/datasets/berkanoztas/synthetic-transaction-monitoring-dataset-aml) · [v2 licence metadata][sd0] · [paper][sdc1] | Dataset host + catalogue + academic | 12 Jan 2024† / Nov 2023† | Medium on licence |
| Brazil publishes an outlet directory useful as an example of an agent registry. File-level KYC defects, human adjudications and Egyptian agent productivity are absent from the cited transaction datasets. | [BCB directory][brout0] · [IBM][ibm2] · [SAML-D][sdc1] | Regulator + dataset publisher + academic | Directory n.d. / paper 2023† | High on scope |

## Q9. How can quality monitoring preserve financial inclusion?

The same evidence can have different meanings under different product rules. FATF’s Egypt case gives an example: eligible low-risk freelancers or craftspeople may access certain products without conventional evidence of business activity. An audit has to identify which requirement applied on the application date. [FATF Egypt case][fat0] · [CBE inclusion limits][limits0]

| Claim | Source (link) | Source type | Date | Confidence |
|---|---|---|---|---|
| Egypt’s simplified measures include reduced documentation for eligible customers. CBE’s agency approval process explicitly prioritises underserved areas in geographic planning. Rural outreach is therefore part of the policy objective. | [FATF][fat0] · [CBE §8.1.4][r02] | International standard setter + regulator | Jun 2025† / 3 Nov 2026 | High |
| FATF recommends safeguards over adverse information, correction of errors, and avoiding indefinite adverse treatment of people deceived or exploited. FCA found examples of individual review when a database flagged an applicant. | [FATF][real1] · [FCA][fca1] | International standard setter + regulator | 2026 / FCA review n.d. | High |
| NTRA permits mobile number portability, and Egypt Post documented authorised evening operations. Prefix and time alone cannot establish misconduct. Egypt-specific measured disparity in a production agent-scoring system was **Not found**. | [NTRA][mnp0] · [Egypt Post][post0] | Regulators/government | n.d. / 18 Feb 2026 | High on examples |

## Q10. Which facts can anchor synthetic data?

Use the same unit, date and population as the source. Birth governorate is a different field from current residence or agent location. A share of rural residents who have accounts is a different quantity from the rural share **among unbanked people**. [Birth codes][nids0] · [World Bank Egypt table][age0]

| Claim | Source (link) | Source type | Date | Confidence |
|---|---|---|---|---|
| Egyptian national ID has 14 digits. Training and library material support a century digit, six birth-date digits, two birthplace digits and trailing serial information. The 13th digit is described as odd for male/even for female. A Civil Status specification verifying a checksum algorithm or proving that a number was issued was **Not found**. | [EgyptAir training manual][codes1] · [Bibliotheca Alexandrina][nids0] · [SAP country format][ids0] | Institutional training + library + vendor | 2022† / n.d. / n.d. | High on length/date; medium on remaining fields |
| Historic mobile allocations for 11-digit domestic numbers: **010 Vodafone; 011 Etisalat (e&); 012 Mobinil (Orange); 015 Telecom Egypt (WE)**. Portability means the current carrier may differ. | [NTRA via ITU, initial three][mobile0] · [fourth allocation][mobile1] · [NTRA portability][mnp0] · [current operator labels][net0] | Telecom regulators | 2014† / 2017† / H1 2026 period | High |
| Historical ordinary-hours example: 08:00–15:00 following Eid in one report. For Ramadan 2026, official morning hours were 09:00–14:00; 92 offices also operated 20:00–23:00. CBE requires contracted days/hours per agent. | [Historical press report][standard2] · [postal notice][post0] · [CBE §10.16][r04] | News + government + regulator | 2025† / 18 Feb / 3 Nov 2026 | Medium on ordinary example; high on schedules |
| CBE counted **56.4m of 71.4m aged 15+** with active financial accounts at end-Jun 2026 (79%); reported youth inclusion was 58% for ages 15–35. CBE includes postal accounts, wallets and prepaid cards. The 2024 World Bank survey estimated account ownership of **43.1% among all adults and 39.3% among rural adults**. Its survey definition, reference period and denominator differ. Neither figure supplies the rural share among unbanked people. | [CBE][inc1] · [government youth breakdown][inc2] · [Findex Egypt][age0] · [survey metadata][fit0] | Regulator + government + World Bank | Jun 2026 period / survey 2024†, released 2025† | High |
| Representative age distribution and urban/rural mix of **unbanked agent applicants**, and file openings per agent-day under the November framework: **Not found**. Findex covers adults in households; published agent reporting specifies what the bank should collect. | [World Bank survey][fit0] · [CBE quarterly return][child0] | World Bank + regulator | 2025† / Nov 2026 | High on denominator limits |

**Birthplace lookup for the demo.** This is a published educational mapping, cross-checked against CAPMAS governorate coding where applicable. Code 88 is a birthplace outside Egypt. Issuer-grade validation remains unverified. [Bibliotheca Alexandrina][nids0] · [CAPMAS dictionary][nids1]

| Code | Birthplace | Code | Birthplace | Code | Birthplace | Code | Birthplace |
|---|---|---|---|---|---|---|---|
| 01 | Cairo | 14 | Qalyubia | 23 | Fayoum | 31 | Red Sea |
| 02 | Alexandria | 15 | Kafr El Sheikh | 24 | Minya | 32 | New Valley |
| 03 | Port Said | 16 | Gharbia | 25 | Assiut | 33 | Matrouh |
| 04 | Suez | 17 | Menoufia | 26 | Sohag | 34 | North Sinai |
| 11 | Damietta | 18 | Beheira | 27 | Qena | 35 | South Sinai |
| 12 | Dakahlia | 19 | Ismailia | 28 | Aswan | 88 | Outside Egypt |
| 13 | Sharqia | 21 | Giza | 29 | Luxor | 22 | Beni Suef |

## Q11. What is the defensible business case?

The bank has duties to inspect, document, report and remediate. There is evidence of international agent reach and of the costs of onboarding abroad. Egyptian savings per file and the expected size of the newly accredited channel were **Not found**. [CBE][r03] · [quarterly return][child0] · [cost survey][cost2]

| Claim | Source (link) | Source type | Date | Confidence |
|---|---|---|---|---|
| **قانون مكافحة غسل الأموال الصادر بالقانون رقم 80 لسنة 2002** as amended: article 15 provides imprisonment and a fine of **EGP 100,000–500,000**, or either, for breaches of arts. 8, 9 or 11. Application depends on the conduct and legal findings. An incomplete file does not itself price a penalty. | [FRA consolidated text, art. 15][law0] · [reporting][recs0] · [records][aggen0] | Statute, regulator-hosted | 2002 as amended† | High |
| **قانون البنك المركزي والجهاز المصرفي الصادر بالقانون رقم 194 لسنة 2020**, art. 144, permits proportionate corrective action or sanctions for established violations, including requiring correction by a deadline. The agency contract also addresses sanctions and compensation. | [Official Gazette, art. 144][banklaw0] · [CBE contract][ag0] | Statute + regulator | 15 Sep 2020† / 3 Nov 2026 | High |
| Capgemini’s international retail banking report estimated about **USD 80 per customer for KYC**, within **USD 128 total onboarding cost**. This is a broad external estimate covering a different workflow. Egypt-specific reviewer labour cost per agent file was **Not found**. | [World Retail Banking Report][cost2] | Industry survey; external benchmark | 2024† | Medium for surveyed context; low for Egypt |
| Bangladesh’s **85.45% rural outlets** documents geographic reach. Kenya’s agent network and Egypt’s existing postal/payment channels show distribution potential. An official forecast of accredited Egyptian agent outlets or causal savings from this platform was **Not found**. | [Bangladesh Bank][market0] · [CBK][kenout0] · [Egypt Post][post0] · [Fawry][faw0] | Regulators + government + issuer | Jun 2025† / 2025 period / 2026 | High on observed figures |

## Corrections to the 12 starting statements

Mixed statements are assessed clause by clause. **Unverified** means the available evidence could not support an honest confirmed/outdated/wrong verdict for that clause.

| # | Verdict | What the committee can safely hear | Evidence |
|---|---|---|---|
| 1 | **Confirmed with a correction** | Circular dated 3 Nov. Bank approval and individual written agent-contract approval, controlled document intake, inactive cards, marketing, education and complaints notices are supported. Agent receives applications for bank completion. Three years is a maximum contract **term**, renewable with notice. | [Activities][r01] · [approval][r02] · [contract][ag0] · [complaints][r04] |
| 2 | **Confirmed for categories; attribution unverified** | Government entities are expressly eligible. Press discusses post offices and telecoms as examples. An attributed official naming all four examples in one statement and a blanket accreditation of such businesses were **Not found**. | [CBE eligibility][r01] · [press example][name20] |
| 3 | **Wrong on absence of penalties; remaining clauses qualified** | Board policy, monitoring, continuity planning and termination provisions are supported. Contractual sanctions and statutory powers exist. CBE says the assessment model will be supplied to banks. Its public release was **Not found**. | [Policy][ag1] · [model][r02] · [contract][ag0] · [law][banklaw0] |
| 4 | **Confirmed within digital-channel scope** | 23 Aug circular, unique identity, Haweya, liveness and document reading, fallback and EMLCU procedures are supported. Other supported identity documents may apply. Ordinary agent-assisted KYC is governed separately. | [CBE operator requirements][dfi0] · [liveness][dfi1] · [exception][edate0] · [operator][r10] |
| 5 | **Confirmed as a historical plan; rollout unverified** | The 37-bank claim referred to planned coverage in reporting. Project or website launch does not establish that 37 banks had customers live on the regulated workflow. | [Nov 2025 report][idf2] · [Aug framework][r17] |
| 6 | **Outdated** | The first electronic EMLCU procedures are reported approved in **September 2026**. The August rules and November circular reference them. The Unit-issued procedures are accessible in a press-hosted copy; separate decision serial **Not found**. | [Sept first edition][unit0] · [Sept reporting][ef0] · [CBE referral clause][edate0] · [Nov incorporation][r01] |
| 7 | **Wrong on issuance month for the cited update** | The CBE bank CDD circular is dated **28 Sep**; Enterprise reported it on **4 Oct**. Foreign-branch scope has host-law qualifications. | [CBE register][ek0] · [scope][r13] · [Enterprise][r11] |
| 8 | **Outdated on investigation; confirmed on referral** | Four operators referred; corporate sales restricted; complaints and rights-group objections documented. On 25 Aug investigators described a suspected mechanism in a particular case. Nationwide total, causal shares and final adjudication were **Not found**. | [Government][rights0] · [referral][r25] · [investigation][rights1] · [rights groups][bio0] |
| 9 | **Confirmed in part** | February arrest reporting and 26 Aug OTP warning verified. Separate March arrests matching the account were **Not found**. The warning is general banking advice. | [February][case20] · [August][mp0] |
| 10 | **Confirmed for named products** | HSBC Egypt and ABK Egypt both publish EGP 30,000 daily cardless-deposit limits at selected ATMs; ABK also lists EGP 150,000 monthly. These are product terms. | [HSBC][r20] · [ABK][r22] |
| 11 | **Wrong as a blanket non-bank rule; core exclusion confirmed** | **قانون رقم 151 لسنة 2020 بإصدار قانون حماية البيانات الشخصية**, promulgating art. 3(6), excludes data held by CBE and entities under its supervision, with an exception for money-transfer/exchange companies and reference to CBE data rules for them. Other exclusions, who holds/processes the data and banking confidentiality matter. The bank’s status alone does not settle an outside vendor’s position. | [Gazette, arts. 1–3][gaz0] · [art. 3(6)][gaz1] · [Chambers][priv2] · [banking secrecy][pd0] |
| 12 | **Confirmed in part** | 14 digits, century/date, birthplace and sex parity have supporting sources. Some technical descriptions call the last digit a check digit. An issuer specification and algorithm were **Not found**. | [Institutional training][codes1] · [library guide][nids0] · [secondary technical description][ids1] |

## Not found — questions to keep open

- **CBE and EMLCU:** separate serial numbers for the dated circulars above; a public assessment form or proof of private delivery; a universal per-outlet inspection frequency; an Egyptian score threshold; an EMLCU-hosted counterpart for the [first edition reviewed on a press mirror][unit0]; a compulsory direct STR filing duty for every agent employee. Start with the [CBE register][ek0] and [assessment clause][r02].
- **Haweya:** dated retail go-live and named production banks, public matching thresholds, dispute-resolution turnaround and technical Civil Status exchange schema. Public rules establish the trust and authorisation model. [CBE platform][dfi2]
- **Scale and harm:** deduplicated approved agent/outlet counts, a named post-November partnership evidenced by approval, forecast, daily volumes, national victim count, final court judgments attributable to new-regime agent KYC, and separate March InstaPay arrests. [CBE reporting rule][child0] · [case reporting][rights1]
- **Model validation:** public Egyptian KYC files paired with agent decisions and later independent audit findings, measured Egyptian subgroup errors, direct Egyptian cost per manual file, and causal country-by-country quality improvements. [BIS experiment scope][ml0] · [World Bank survey scope][fit0]
- **Demographics and identity:** representative profile of unbanked agent applicants, a Civil Status checksum specification and an always-current carrier inferred from a prefix. [Survey population][fit0] · [number portability][mnp0]

## Ideas — proposed by us, not regulatory findings

**Decision for the four-person team.** I would choose problem 7 if the team wants a compliance product it can demonstrate without live bank integrations. The strongest deliverable is a bank auditor deciding **which ten files to inspect today, what evidence to request and whether the defect was fixed**. Keep account approval, employee discipline, STR filing and real identity verification with authorised people and systems. The feasibility conclusion is about building a demo; the actual commercial value needs a bank pilot.

### What the reviewer would see

| In the web app | What the reviewer can do | Evidence retained |
|---|---|---|
| File review | See which product, channel and rule version applied on the submission date. Separate a missing required item, an authorised exception and a suspected identity link. | Requirement, reason, source event, timestamps and previous values |
| Agent review | Compare confirmed defects per **reviewed comparable file**, showing sample size, review-selection route, outlet schedule and uncertainty. Open individual files behind the number. | Denominator, peer definition, sample design and reviewer findings |
| Link investigation | Open a graph with separate node types for customer device, shared outlet terminal, household phone, address and synthetic document token. See first/last use and supporting or contradictory evidence. | Provenance, role of the shared identifier, reviewer disposition |
| Remediation | Assign coaching, correct a record or escalate a case. Reopen repeated defects and track recheck dates. Permit the agent to supply context; require a second reviewer for adverse action. | Owner, reason, due date, amendment, recheck and appeal outcome |
| Control evidence | Recreate the quarter-end counts as they stood on that date. Trace one total back to its files. Show the clock for secure document handoff without storing document contents. | Versioned register, incident/complaint log, handoff timestamps and export |

### Synthetic demo and evaluation

1. **Build a small event model.** Use tables for legal agents, outlets, staff, policies, applications, evidence events, complaints, reviews and later account outcomes. Use names such as `DEMO-PERSON-0042` and non-dialable phone tokens. A “reused photo” is a randomly assigned token. Label every screen and export **Synthetic demonstration**. No faces, biometrics, national-ID images or registry calls.
2. **Give the investigator two look-alike cases.** A rural mobile team submits files from one approved tablet during a scheduled evening campaign; all mandatory evidence is present. A second outlet uses one supposed *customer* device for unrelated applicants and repeatedly omits the required evidence after referral. Let the auditor clear the first with one recorded explanation and request correction or investigation in the second. Show a third genuine applicant later recruited as a mule so the team can demonstrate why downstream harm alone cannot prove poor onboarding.
3. **Rank for a fixed budget.** For a demo budget of ten files, choose six through risk ranking, two from rotating low-coverage outlets and two by recorded random draw. These numbers are illustrative. For estimating the overall defect rate, use a separately identified probability sample and its sampling probabilities; do not report the targeted queue’s hit rate as population prevalence.
4. **Test against a baseline.** Compare random selection, product-aware completeness rules, and rules plus graph evidence with the *same* review budget. Simulate delayed labels. Score at submission using only evidence available then, and separately at follow-up using later events. Hold out later weeks and previously unseen agents. Include legitimate link-sharing in the holdout. Freeze scenarios before comparing methods.
5. **Report the denominator beside every result.** Show confirmed actionable defects / reviewed files (precision at budget), confirmed defects found / all seeded defects (synthetic recall), median minutes per completed review, days to remediation, share of outlets covered and repeat defects. Report subgroup false-positive rates with counts and uncertainty on the adjudicated evaluation sample. Sampled production audits rarely reveal every defect; total recall is then unknown.
6. **Split four ways.** One member owns the rule matrix and sources, one the seeded dataset and evaluation, one the graph and ranking, and one the web interface and case history. The shared acceptance test is an auditor moving a case from selection through evidence, decision and recheck, then regenerating the same quarter-end number.

### Likely objections and answers

| Question from the bank | Answer or design change |
|---|---|
| “Are you replacing Haweya or reproducing the CBE assessment model?” | Accept a simulated verification outcome and referral reason. Label the team’s ranking as a prototype. In a pilot, map a bank-supplied assessment form with permission and version it separately. |
| “Does this punish the agent with the busiest rural outlet?” | Compare within product, channel, opening schedule and workload. Suppress unstable league tables for small samples. Audit a matched benign case, investigate disparity, and require a person to record an adverse decision. |
| “How can we trust your accuracy?” | Publish the synthetic scenario mix and baseline results. Separate seeded defects from suspicious links and later confirmed fraud. Ask the bank to blind-review a limited retrospective sample before claiming external validity. |
| “Do you need customer photos or direct access to Civil Status?” | The demo uses tokens and verification statuses. For a pilot, map the data holder, lawful access, vendor role, retention, deletion, access logging and permitted deployment with bank counsel. A shared token can still reveal relationships. |
| “What if fraudsters learn the rules, or employees enter data after the fact?” | Preserve event and submission times, log rule changes and overrides, sample low-scoring files, and measure performance on new patterns. Escalate ambiguous links for corroboration. |
| “What return do we get?” | Time the same reviewers on matched batches with and without the tool. Estimate labour value as **files reviewed × minutes saved per file ÷ 60 × loaded hourly cost**, deduct operating and extra follow-up costs, and report uncertainty. Count avoided loss only when attribution can be defended. |

**Suggested closing line for the pitch:** “Give the reviewer ten inspection slots. We show which files deserve a look, why each was selected, and what happened after the bank checked it.”

[r01]: <https://www.cbe.org.eg/-/media/project/cbe/listing/circulars/2026/november/circular-dated-3-november-2026-regarding-agent-banking-regulations.pdf#page=5>
[r03]: <https://www.cbe.org.eg/-/media/project/cbe/listing/circulars/2026/november/circular-dated-3-november-2026-regarding-agent-banking-regulations.pdf#page=8>
[child0]: <https://www.cbe.org.eg/-/media/project/cbe/listing/circulars/2026/november/circular-dated-3-november-2026-regarding-agent-banking-regulations.pdf#page=10>
[ag0]: <https://www.cbe.org.eg/-/media/project/cbe/listing/circulars/2026/november/circular-dated-3-november-2026-regarding-agent-banking-regulations.pdf#page=11>
[edate0]: <https://www.cbe.org.eg/-/media/project/cbe/file/long-context/laws-and-regulations/book-17/04-%D8%A7%D9%84%D8%A8%D8%A7%D8%A8-%D8%A7%D9%84%D8%B3%D8%A7%D8%A8%D8%B9-%D8%B9%D8%B4%D8%B1-%D8%A7%D9%84%D9%81%D8%B5%D9%84-%D8%A7%D9%84%D8%B1%D8%A7%D8%A8%D8%B9-%D8%A7%D9%84%D9%82%D9%88%D8%A7%D8%B9%D8%AF-%D8%A7%D9%84%D9%85%D9%86%D8%B8%D9%85%D8%A9-%D9%84%D8%AE%D8%AF%D9%85%D8%A7%D8%AA-%D9%85%D9%86%D8%B8%D9%88%D9%85%D8%A9-%D8%A7%D9%84%D9%87%D9%88%D9%8A%D8%A9-%D8%A7%D9%84%D9%85%D8%A7%D9%84%D9%8A%D8%A9-%D8%A7%D9%84%D8%B1%D9%82%D9%85%D9%8A%D8%A9.pdf#page=2>
[rights1]: <https://english.ahram.org.eg/newscontentp/1/575263/egypt/egypt-arrests--over-unauthorized-mobile-sim-regist.aspx>
[case20]: <https://english.ahram.org.eg/NewsContent/1/1233/562387/Egypt/Courts-amp%3B-Law/Egypt-arrests-network-linked-to-international-frau.aspx>
[fat0]: <https://www.fatf-gafi.org/content/dam/fatf-gafi/guidance/Guidance-Financial-Inclusion%20-Anti-Money-Laundering-Terrorist-Financing-Measures.pdf#page=75>
[limits0]: <https://www.cbe.org.eg/ar/laws-regulations/regulations/regulations-book/book-10/chapter-3#page=3>
[r05]: <https://www.cbe.org.eg/ar/laws-regulations/regulations/circulars>
[r00]: <https://www.cbe.org.eg/-/media/project/cbe/listing/circulars/2026/november/circular-dated-3-november-2026-regarding-agent-banking-regulations.pdf#page=4>
[r02]: <https://www.cbe.org.eg/-/media/project/cbe/listing/circulars/2026/november/circular-dated-3-november-2026-regarding-agent-banking-regulations.pdf#page=9>
[r07]: <https://www.cbe.org.eg/-/media/project/cbe/listing/circulars/2026/november/circular-dated-3-november-2026-regarding-agent-banking-regulations.pdf#page=6>
[r04]: <https://www.cbe.org.eg/-/media/project/cbe/listing/circulars/2026/november/circular-dated-3-november-2026-regarding-agent-banking-regulations.pdf#page=12>
[ag1]: <https://www.cbe.org.eg/-/media/project/cbe/listing/circulars/2026/november/circular-dated-3-november-2026-regarding-agent-banking-regulations.pdf#page=7>
[r17]: <https://www.cbe.org.eg/ar/news-publications/news/2026/08/24/09/40/ekyc-2026>
[dfi0]: <https://www.cbe.org.eg/-/media/project/cbe/file/long-context/laws-and-regulations/book-17/04-%D8%A7%D9%84%D8%A8%D8%A7%D8%A8-%D8%A7%D9%84%D8%B3%D8%A7%D8%A8%D8%B9-%D8%B9%D8%B4%D8%B1-%D8%A7%D9%84%D9%81%D8%B5%D9%84-%D8%A7%D9%84%D8%B1%D8%A7%D8%A8%D8%B9-%D8%A7%D9%84%D9%82%D9%88%D8%A7%D8%B9%D8%AF-%D8%A7%D9%84%D9%85%D9%86%D8%B8%D9%85%D8%A9-%D9%84%D8%AE%D8%AF%D9%85%D8%A7%D8%AA-%D9%85%D9%86%D8%B8%D9%88%D9%85%D8%A9-%D8%A7%D9%84%D9%87%D9%88%D9%8A%D8%A9-%D8%A7%D9%84%D9%85%D8%A7%D9%84%D9%8A%D8%A9-%D8%A7%D9%84%D8%B1%D9%82%D9%85%D9%8A%D8%A9.pdf#page=19>
[r10]: <https://www.bakermckenzie.com/en/insight/publications/2026/09/egypt-new-digital-financial-identity-system-rules-for-ekyc>
[dfi1]: <https://www.cbe.org.eg/-/media/project/cbe/file/long-context/laws-and-regulations/book-17/04-%D8%A7%D9%84%D8%A8%D8%A7%D8%A8-%D8%A7%D9%84%D8%B3%D8%A7%D8%A8%D8%B9-%D8%B9%D8%B4%D8%B1-%D8%A7%D9%84%D9%81%D8%B5%D9%84-%D8%A7%D9%84%D8%B1%D8%A7%D8%A8%D8%B9-%D8%A7%D9%84%D9%82%D9%88%D8%A7%D8%B9%D8%AF-%D8%A7%D9%84%D9%85%D9%86%D8%B8%D9%85%D8%A9-%D9%84%D8%AE%D8%AF%D9%85%D8%A7%D8%AA-%D9%85%D9%86%D8%B8%D9%88%D9%85%D8%A9-%D8%A7%D9%84%D9%87%D9%88%D9%8A%D8%A9-%D8%A7%D9%84%D9%85%D8%A7%D9%84%D9%8A%D8%A9-%D8%A7%D9%84%D8%B1%D9%82%D9%85%D9%8A%D8%A9.pdf#page=20>
[edate1]: <https://www.cbe.org.eg/-/media/project/cbe/file/long-context/laws-and-regulations/book-17/04-%D8%A7%D9%84%D8%A8%D8%A7%D8%A8-%D8%A7%D9%84%D8%B3%D8%A7%D8%A8%D8%B9-%D8%B9%D8%B4%D8%B1-%D8%A7%D9%84%D9%81%D8%B5%D9%84-%D8%A7%D9%84%D8%B1%D8%A7%D8%A8%D8%B9-%D8%A7%D9%84%D9%82%D9%88%D8%A7%D8%B9%D8%AF-%D8%A7%D9%84%D9%85%D9%86%D8%B8%D9%85%D8%A9-%D9%84%D8%AE%D8%AF%D9%85%D8%A7%D8%AA-%D9%85%D9%86%D8%B8%D9%88%D9%85%D8%A9-%D8%A7%D9%84%D9%87%D9%88%D9%8A%D8%A9-%D8%A7%D9%84%D9%85%D8%A7%D9%84%D9%8A%D8%A9-%D8%A7%D9%84%D8%B1%D9%82%D9%85%D9%8A%D8%A9.pdf#page=10>
[idf2]: <https://www.biometricupdate.com/202511/egypt-rolls-out-digital-id-platform-to-scale-up-financial-inclusion>
[idf1]: <https://english.ahram.org.eg/UI/Front/Inner.aspx?NewsContentID=556707>
[ek0]: <https://www.cbe.org.eg/ar/laws-regulations/regulations/circulars>
[ef0]: <https://legacy.economyplusme.com/185814/>
[r11]: <https://enterpriseam.com/egypt/2026/10/04/the-cbe-issued-updated-anti-money-laundering-rules-binding-on-banks-and-their-foreign-branches/>
[unit0]: <https://bankawy.net/wp-content/uploads/2026/09/e-kyc_%D8%A5%D8%AC%D8%B1%D8%A7%D8%A1%D8%A7%D8%AA-%D8%A7%D9%84%D8%AA%D8%B9%D8%B1%D9%81-%D8%B9%D9%84%D9%89-%D8%B9%D9%85%D9%84%D8%A7%D8%A1-%D8%A7%D9%84%D8%A8%D9%86%D9%88%D9%83-%D9%88%D8%A7%D9%84%D8%AA%D8%AD%D9%82%D9%82-%D9%85%D9%86-%D9%87%D9%88%D9%8A%D8%A7%D8%AA%D9%87%D9%85-%D8%A5%D9%84%D9%83%D8%AA%D8%B1%D9%88%D9%86%D9%8A%D8%A7%D9%8B-%D8%B3%D8%A8%D8%AA%D9%85%D8%A8%D8%B1-2026.pdf>
[r13]: <https://www.cbe.org.eg/-/media/project/cbe/file/long-context/laws-and-regulations/book-17/01-%D8%A7%D9%84%D8%A8%D8%A7%D8%A8-%D8%A7%D9%84%D8%B3%D8%A7%D8%A8%D8%B9-%D8%B9%D8%B4%D8%B1-%D8%A7%D9%84%D9%81%D8%B5%D9%84-%D8%A7%D9%84%D8%A7%D9%88%D9%84-%D8%A7%D9%84%D8%B6%D9%88%D8%A7%D8%A8%D8%B7-%D8%A7%D9%84%D8%B1%D9%82%D8%A7%D8%A8%D9%8A%D8%A9-%D9%84%D9%85%D9%83%D8%A7%D9%81%D8%AD%D8%A9-%D8%BA%D8%B3%D9%84-%D8%A7%D9%84%D8%A3%D9%85%D9%88%D8%A7%D9%84-%D9%88%D8%AA%D9%85%D9%88%D9%8A%D9%84-%D8%A7%D9%84%D8%A7%D8%B1%D9%87%D8%A7%D8%A8---copy.pdf#page=3>
[general0]: <https://bankawy.net/wp-content/uploads/2026/09/%D8%A5%D8%AC%D8%B1%D8%A7%D8%A1%D8%A7%D8%AA-%D8%A7%D9%84%D8%B9%D9%86%D8%A7%D9%8A%D8%A9-%D8%A7%D9%84%D9%88%D8%A7%D8%AC%D8%A8%D8%A9-%D8%A8%D8%B9%D9%85%D9%84%D8%A7%D8%A1-%D8%A7%D9%84%D8%A8%D9%86%D9%88%D9%83-%D8%B3%D8%A8%D8%AA%D9%85%D8%A8%D8%B1-2026.pdf>
[finnew0]: <https://bankawy.net/wp-content/uploads/2026/09/%D8%A5%D8%AC%D8%B1%D8%A7%D8%A1%D8%A7%D8%AA-%D8%A7%D9%84%D8%B9%D9%86%D8%A7%D9%8A%D8%A9-%D8%A7%D9%84%D9%88%D8%A7%D8%AC%D8%A8%D8%A9-%D8%A8%D8%B9%D9%85%D9%84%D8%A7%D8%A1-%D9%85%D9%86%D8%AA%D8%AC%D8%A7%D8%AA-%D9%88%D8%AE%D8%AF%D9%85%D8%A7%D8%AA-%D8%A7%D9%84%D8%B4%D9%85%D9%88%D9%84-%D8%A7%D9%84%D9%85%D8%A7%D9%84%D9%8A-%D8%B3%D8%A8%D8%AA%D9%85%D8%A8%D8%B1-2026.pdf>
[walnew0]: <https://bankawy.net/wp-content/uploads/2026/09/%D8%A5%D8%AC%D8%B1%D8%A7%D8%A1%D8%A7%D8%AA-%D8%A7%D9%84%D8%B9%D9%86%D8%A7%D9%8A%D8%A9-%D8%A7%D9%84%D9%88%D8%A7%D8%AC%D8%A8%D8%A9-%D8%A8%D8%B9%D9%85%D9%84%D8%A7%D8%A1-%D8%AE%D8%AF%D9%85%D8%A9-%D8%A7%D9%84%D8%AF%D9%81%D8%B9-%D8%A8%D8%A7%D8%B3%D8%AA%D8%AE%D8%AF%D8%A7%D9%85-%D8%A7%D9%84%D9%87%D8%A7%D8%AA%D9%81-%D8%A7%D9%84%D9%85%D8%AD%D9%85%D9%88%D9%84-%D8%B3%D8%A8%D8%AA%D9%85%D8%A8%D8%B1-2026.pdf>
[limits1]: <https://www.cbe.org.eg/-/media/project/cbe/file/long-context/laws-and-regulations/book-10/%D8%A7%D9%84%D8%A8%D8%A7%D8%A8-%D8%A7%D9%84%D8%B9%D8%A7%D8%B4%D8%B1-%D8%A7%D9%84%D9%81%D8%B5%D9%84-%D8%A7%D9%84%D8%AB%D8%A7%D9%84%D8%AB--%D8%A7%D9%84%D9%82%D9%88%D8%A7%D8%B9%D8%AF-%D8%A7%D9%84%D9%85%D9%86%D8%B8%D9%85%D8%A9-%D8%A7%D9%84%D8%AE%D8%A7%D8%B5%D8%A9-%D8%A8%D8%A7%D9%84%D8%B4%D9%85%D9%88%D9%84-%D8%A7%D9%84%D9%85%D8%A7%D9%84%D9%8A.pdf#page=4>
[wallet0]: <https://web.vodafone.com.eg/en/cash-deposit-withdraw-money>
[recs0]: <https://fra.gov.eg/wp-content/uploads/2024/05/%D9%82%D8%A7%D9%86%D9%88%D9%86-%D9%85%D9%83%D8%A7%D9%81%D8%AD%D8%A9-%D8%BA%D8%B3%D9%84-%D8%A7%D9%84%D8%A3%D9%85%D9%88%D8%A7%D9%84.pdf#page=8>
[aggen0]: <https://fra.gov.eg/wp-content/uploads/2024/05/%D9%82%D8%A7%D9%86%D9%88%D9%86-2.pdf#page=8>
[septkey0]: <https://www.cbe.org.eg/-/media/project/cbe/file/long-context/laws-and-regulations/book-17/01-%D8%A7%D9%84%D8%A8%D8%A7%D8%A8-%D8%A7%D9%84%D8%B3%D8%A7%D8%A8%D8%B9-%D8%B9%D8%B4%D8%B1-%D8%A7%D9%84%D9%81%D8%B5%D9%84-%D8%A7%D9%84%D8%A7%D9%88%D9%84-%D8%A7%D9%84%D8%B6%D9%88%D8%A7%D8%A8%D8%B7-%D8%A7%D9%84%D8%B1%D9%82%D8%A7%D8%A8%D9%8A%D8%A9-%D9%84%D9%85%D9%83%D8%A7%D9%81%D8%AD%D8%A9-%D8%BA%D8%B3%D9%84-%D8%A7%D9%84%D8%A3%D9%85%D9%88%D8%A7%D9%84-%D9%88%D8%AA%D9%85%D9%88%D9%8A%D9%84-%D8%A7%D9%84%D8%A7%D8%B1%D9%87%D8%A7%D8%A8---copy.pdf#page=14>
[flag20]: <https://www.cbe.org.eg/ar/laws-regulations/regulations/regulations-book/book-17/chapter-3#page=27>
[faw0]: <https://www.fawry.com/wp-content/uploads/2026/11/Fawry-Earnings-Release-3Q26-English-v3.pdf#page=4>
[net0]: <https://mcit.gov.eg/Upcont/Documents/Reports%20and%20Documents_1592026000_ar_Usage_Indicators_of_Mobile_Wallets_by_Telecom_Operators_H1_2026_15092026.pdf#page=3>
[post0]: <https://mediadr.sis.gov.eg/bitstream/handle/123456789/121351/MCIT20260218_0905.pdf?isAllowed=y&sequence=2#page=1>
[official0]: <https://cabinet.gov.eg/News/Details/86432>
[partners0]: <https://sis.gov.eg/ar/%D8%A7%D9%84%D9%85%D8%B1%D9%83%D8%B2-%D8%A7%D9%84%D8%A5%D8%B9%D9%84%D8%A7%D9%85%D9%8A/%D8%A7%D9%84%D8%A3%D8%AE%D8%A8%D8%A7%D8%B1/%D8%A7%D9%84%D8%A8%D9%86%D9%83-%D8%A7%D9%84%D9%85%D8%B1%D9%83%D8%B2%D9%8A-%D8%A7%D9%84%D9%85%D8%B5%D8%B1%D9%8A-%D9%8A%D8%B5%D8%AF%D8%B1-%D8%AA%D8%B9%D9%84%D9%8A%D9%85%D8%A7%D8%AA-%D9%84%D9%84%D9%88%D9%83%D9%84%D8%A7%D8%A1-%D8%A7%D9%84%D9%85%D8%B5%D8%B1%D9%81%D9%8A%D9%8A%D9%86-%D9%84%D8%AA%D9%82%D8%AF%D9%8A%D9%85-%D8%A8%D8%B9%D8%B6-%D8%A7%D9%84%D8%AE%D8%AF%D9%85%D8%A7%D8%AA-%D9%86%D9%8A%D8%A7%D8%A8%D8%A9-%D8%B9%D9%86-%D8%A7%D9%84%D8%A8%D9%86%D9%88%D9%83/>
[rights0]: <https://mcit.gov.eg/en/Media_Center/Press_Room/Press_Releases/116387>
[r25]: <https://ahram.org.eg/News/5886212.aspx>
[court1]: <https://www.shorouknews.com/news/view.aspx?cdate=25082026&id=6f2135d8-d57b-4068-8869-9221a8a82c78>
[bio0]: <https://eipr.org/press/2026/08/%D8%A8%D9%8A%D8%A7%D9%86-%D9%85%D8%B4%D8%AA%D8%B1%D9%83-%D9%85%D9%86%D8%B8%D9%85%D8%A7%D8%AA-%D8%AD%D9%82%D9%88%D9%82%D9%8A%D8%A9-%D8%AA%D8%B7%D8%A7%D9%84%D8%A8-%D8%A8%D9%88%D9%82%D9%81-%D8%A5%D9%84%D8%B2%D8%A7%D9%85-%D9%85%D8%B3%D8%AA%D8%AE%D8%AF%D9%85%D9%8A-%D8%AE%D8%AF%D9%85%D8%A7%D8%AA-%D8%A7%D9%84%D8%A7%D8%AA%D8%B5%D8%A7%D9%84%D8%A7%D8%AA-%D9%81%D9%8A-%D9%85%D8%B5%D8%B1-%D8%A8%D8%AA%D9%82%D8%AF%D9%8A%D9%85>
[mp0]: <https://www.masrawy.com/news/news-banking/details/2026/8/26/3038682/%D8%A7%D9%84%D8%A8%D9%86%D9%83-%D8%A7%D9%84%D9%85%D8%B1%D9%83%D8%B2%D9%8A-%D9%8A%D8%AD%D8%B0%D8%B1-%D8%A7%D9%84%D8%B9%D9%85%D9%84%D8%A7%D8%A1-%D9%85%D9%86-%D9%81%D8%AE-%D8%A7%D9%84%D9%87%D8%AF%D8%A7%D9%8A%D8%A7-%D9%84%D8%A7-%D8%AA%D8%B4%D8%A7%D8%B1%D9%83-%D8%A7%D9%84%D9%80otp>
[ken0]: <https://www.centralbank.go.ke/images/docs/legislation/GUIDELINE%20ON%20AGENT%20BANKING-CBK%20PG%2015.pdf#page=16>
[kenout0]: <https://www.centralbank.go.ke/uploads/banking_sector_annual_reports/1241268828_ANNUAL%20REPORT%202025.pdf#page=78>
[ind0]: <https://www.rbi.org.in/commonman/Upload/English/Notification/PDFs/MD18KYCF6E92C82E1E1419D87323E3869BC9F13.pdf#page=41>
[ind1]: <https://www.banklaw.in/manage/images/services/2096136159RBI-KYC%28Amendment%29Directions2025-12.6.2025.pdf#page=2>
[ires1]: <https://www.microsave.net/wp-content/uploads/2015/09/1442569222_State_of_Business_Correspondent_Industry_in_India_The_Supply_Side_Story-1.pdf#page=33>
[ires2]: <https://www.microsave.net/wp-content/uploads/2015/09/1442569222_State_of_Business_Correspondent_Industry_in_India_The_Supply_Side_Story-1.pdf#page=31>
[pak0]: <https://www.sbp.org.pk/circulars/bprd-circular-letter-no-20-of-2023>
[pakout2]: <https://www.sbp.org.pk/assets/document/publications/Branchless_Banking_Statistics_for_Jul_to_Sep_2026.pdf#page=1>
[ban0]: <https://www.bb.org.bd/aboutus/regulationguideline/prudregapr2024.pdf#page=67>
[ban1]: <https://www.bb.org.bd/aboutus/regulationguideline/brpd/sep182017agentbank.pdf#page=28>
[market0]: <https://www.bb.org.bd/pub/quaterly/agent_banking/june%202025.pdf#page=6>
[bra0]: <https://www.bcb.gov.br/estabilidadefinanceira/exibenormativo?numero=4935&tipo=RESOLU%C3%87%C3%83O+CMN>
[braz20]: <https://cms.santander.com.br/sites/WPS/documentos/arq-resolucao/23-09-26_204507_resolucao_4935.pdf#page=12>
[brout0]: <https://dadosabertos.bcb.gov.br/dataset/correspondentes>
[brout1]: <https://www.bcb.gov.br/content/cidadaniafinanceira/documentos_cidadania/RIF/relatorio_de_cidadania_financeira_2025.pdf#page=16>
[nig0]: <https://www.cbn.gov.ng/Out/2025/CCD/CIRCULAR%20AND%20GUIDELINES%20FOR%20THE%20OPERATIONS%20OF%20AGENT%20BANKING%20IN%20NIGERIA%20OCTOBER%206%202025.pdf#page=1>
[nig2]: <https://www.cbn.gov.ng/Out/2025/CCD/CIRCULAR%20AND%20GUIDELINES%20FOR%20THE%20OPERATIONS%20OF%20AGENT%20BANKING%20IN%20NIGERIA%20OCTOBER%206%202025.pdf#page=6>
[nigout0]: <https://www.cbn.gov.ng/Out/2026/FPRD/FSR%20DECEMBER%202025%20EDITION%20-%20FINAL%201.07.2026.pdf#page=54>
[ph0]: <https://www.bsp.gov.ph/Regulations/Issuances/2021/M-2021-031.pdf#page=1>
[phout1]: <https://www.bsp.gov.ph/Pages/InclusiveFinance/2022NSFIAnnualReport.pdf#page=18>
[indo0]: <https://peraturan.bpk.go.id/Download/222115/Peraturan%20OJK%20No.%201%20Tahun%202022.pdf#page=15>
[indoout1]: <https://www.ojk.go.id/en/data-dan-statistik/laporan-triwulanan/Documents/OJK%20Quarterly%20Report%20II%202024.pdf#page=62>
[cg0]: <https://www.cgap.org/research/publication/market-monitoring-tool-mystery-shopping>
[wb20]: <https://digitalfinance.worldbank.org/topics/agent-networks/agent-supervision>
[aid0]: <https://afi-global.org/wp-content/uploads/2024/10/Market-Conduct-Supervision_may2024.pdf#page=33>
[real2]: <https://www.fatf-gafi.org/content/dam/fatf-gafi/reports/Illicit-financial-flows-cyber-enabled-fraud.pdf#page=67>
[fca1]: <https://www.fca.org.uk/publications/multi-firm-reviews/firms-use-national-fraud-database-money-mule-account-detection-tools>
[fed1]: <https://fedpaymentsimprovement.org/resources/synthetic-identity-fraud-mitigation-toolkit/synthetic-identity-fraud-basics/>
[real1]: <https://www.fatf-gafi.org/content/dam/fatf-gafi/reports/combating-illicit-financial-flows-linked-to-scam-compounds-fatf-2026.pdf.coredownload.pdf#page=67>
[fca0]: <https://www.fca.org.uk/publications/multi-firm-reviews/financial-crime-controls-at-challenger-banks>
[ml0]: <https://www.bis.org/publications/project-hertha-identifying-financial-crime-patterns-real-time-retail-payment-systems>
[ibm2]: <https://github.com/IBM/AML-Data>
[sdc1]: <https://eprints.bournemouth.ac.uk/40982/>
[cg20]: <https://www.basel-iii-association.com/Basel_iii_News_June_2025.pdf#page=5>
[ml1]: <https://service.betterregulation.com/sites/default/files/2023-06/othp66.pdf#page=58>
[cg2]: <https://www.cgap.org/sites/default/files/publications/slidedeck/2015_08_Slidedeck_Experience_Supervising_Banks_Nonbanks_Operating_through_Agents.pdf#page=30>
[sampling1]: <https://pcaobus.org/standards/auditing/documents/auditing_standards_audits_fybeginning_on_or_after_december_15_2024.pdf#page=221>
[kpi0]: <https://www.fca.org.uk/publications/multi-firm-reviews/money-mules-activity-cashing-out-findings>
[product0]: <https://resources.niceactimize.com/wp-content/uploads/2025/01/fraud_ifm_mule_detection_datasheet.pdf#page=2>
[v20]: <https://a-us.storyblok.com/f/1012896/x/82758e0b98/celent_-quantexas-contextual-monitoring-solution.pdf#page=4>
[paid1]: <https://github.com/masenka31/fraud-benchmark/blob/master/docs/dataset-licenses.md>
[sd0]: <https://nichedb.dev/i/752396814>
[mnp0]: <https://www.tra.gov.eg/wp-content/uploads/2020/11/Number-Portability-User-Guide-Summary.pdf#page=2>
[nids0]: <https://www.bibalex.org/Attachments/UploadedFiles/files/%D9%83%D8%AA%D8%A7%D8%A8%20%D9%88%D8%B4%D8%A7%D8%B4%D8%A9%20-%20%D8%AA%D8%B9%D9%84%D9%8A%D9%85%20%D8%A7%D9%84%D9%82%D8%B1%D8%A7%D8%A1%D8%A9%20%D9%88%D8%A7%D9%84%D9%83%D8%AA%D8%A7%D8%A8%D8%A9%202%20-%20update%202.pdf#page=43>
[age0]: <https://thedocs.worldbank.org/en/doc/be6615202d1f08a25855c8ac2d615122-0050012025/related/Little-Data-Book-2025-Web.pdf?ck=1794485093#page=65>
[codes1]: <https://training.egyptair.com/Content/Development/DataProcessing-Manual2022.pdf#page=19>
[ids0]: <https://help.sap.com/doc/605a4170a5674cd6ba224052de3f50c3/2511/en-US/sf_ec_country_impl.pdf#page=188>
[mobile0]: <https://www.itu.int/dms_pub/itu-t/opb/sp/T-SP-OB.1058-2014-OAS-PDF-E.pdf#page=5>
[mobile1]: <https://www.itu.int/dms_pub/itu-t/opb/sp/T-SP-OB.1130-2017-OAS-PDF-E.pdf#page=15>
[standard2]: <https://codemasr.com/news/%D8%A8%D8%B9%D8%AF-%D8%A5%D8%AC%D8%A7%D8%B2%D8%A9-%D8%A7%D9%84%D8%B9%D9%8A%D8%AF-%D8%AA%D8%B9%D8%B1%D9%81-%D8%B9%D9%84%D9%89-%D9%85%D9%88%D8%A7%D8%B9%D9%8A%D8%AF-%D8%B9%D9%85%D9%84-%D9%85%D9%83%D8%A7%D8%AA%D8%A8-%D8%A7%D9%84%D8%A8%D8%B1%D9%8A%D8%AF-%D8%A7%D9%84%D9%85%D8%B5%D8%B1%D9%8A-%D8%A7%D9%84%D8%B1%D8%B3%D9%85%D9%8A%D8%A9>
[inc1]: <https://www.cbe.org.eg/ar/news-publications/news/2026/08/06/09/00/financial-inclusion-rates-6-aug-26>
[inc2]: <https://sis.gov.eg/ar/%D8%A7%D9%84%D9%85%D8%B1%D9%83%D8%B2-%D8%A7%D9%84%D8%A5%D8%B9%D9%84%D8%A7%D9%85%D9%8A/%D8%A7%D9%84%D8%A3%D8%AE%D8%A8%D8%A7%D8%B1/%D8%A7%D9%84%D8%B4%D9%85%D9%88%D9%84-%D8%A7%D9%84%D9%85%D8%A7%D9%84%D9%8A-%D9%81%D9%8A-%D9%85%D8%B5%D8%B1-%D9%8A%D8%B3%D8%AC%D9%84-%D9%86%D9%85%D9%88-%D8%A7-%D9%82%D9%8A%D8%A7%D8%B3%D9%8A-%D8%A7-%D9%88%D9%8A%D8%B9%D8%B2%D8%B2-%D8%A7%D9%84%D8%AA%D9%85%D9%83%D9%8A%D9%86-%D8%A7%D9%84%D8%A7%D9%82%D8%AA%D8%B5%D8%A7%D8%AF%D9%8A/>
[fit0]: <https://microdata.worldbank.org/catalog/7897>
[nids1]: <https://censusinfo.capmas.gov.eg/Metadata-Ar-v4.2/index.php/catalog/39/datafile/F4/V48>
[cost2]: <https://www.capgemini.com/wp-content/uploads/2024/03/WRBR_2024_web.pdf#page=26>
[law0]: <https://fra.gov.eg/wp-content/uploads/2024/05/%D9%82%D8%A7%D9%86%D9%88%D9%86-%D9%85%D9%83%D8%A7%D9%81%D8%AD%D8%A9-%D8%BA%D8%B3%D9%84-%D8%A7%D9%84%D8%A3%D9%85%D9%88%D8%A7%D9%84-1.pdf#page=12>
[banklaw0]: <https://media.mof.gov.eg/mof-prd/qanwnrqm_194_lsnt_2020_39c565fe1c.pdf#page=68>
[name20]: <https://www.banker.news/keyword/27336>
[r20]: <https://www.hsbc.com.eg/ways-to-bank/branch/>
[r22]: <https://www.abkinhouseapps.abkegypt.com/DigitalBanking/ATMs-services?r=2>
[gaz0]: <https://escc.gov.eg/assets/docs/law-151-2020.pdf#page=1>
[gaz1]: <https://escc.gov.eg/assets/docs/law-151-2020.pdf#page=2>
[priv2]: <https://practiceguides-1-0-prod.azurewebsites.net/practice-guides/fintech-2026/egypt>
[pd0]: <https://media.mof.gov.eg/mof-prd/qanwnrqm_194_lsnt_2020_39c565fe1c.pdf#page=65>
[ids1]: <https://docs.rs/misr-al-raqm-al-qawmi/latest/misr_al_raqm_al_qawmi/>
[dfi2]: <https://www.cbe.org.eg/ar/payment-systems-and-services/digital-financial-identity>
