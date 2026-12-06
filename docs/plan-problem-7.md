# Plan draft: problem statement 7 (quality of KYC done by banking agents)

> **Status:** draft of 3 Dec 2026. The team leader wants to try problem statement 7 with synthetic data, show the idea to the bank, and let the bank add its real data later. CLAUDE.md and PLAN.md still describe problem statement 1 until the team confirms the switch.
>
> Evidence behind this plan:
> - [review of answer 1 (Gemini)](research/2026-12-03-agent-kyc-answer-1-review.md);
> - [review of answer 2](research/2026-12-05-agent-kyc-answer-2-review.md), updated on 5 Dec 2026;
> - the official circular text in [`docs/research/2026-11-03-cbe-banking-agents-circular-ar.txt`](research/2026-11-03-cbe-banking-agents-circular-ar.txt).

## 1. The problem

**Problem statement 7, as recorded in our research brief** (check it against the organisers' list before it goes on a slide):

> A bank trying to serve remote customers but cannot guarantee the quality of KYC done by other agents. So what can we do to ensure quality of KYC done by other agents?

The CBE circular of 3 Nov 2026 lets banks use banking agents to identify and verify customers and to receive account applications. The bank bears full responsibility for its agents (clause 7-8). It must make sure agents apply its KYC procedures (7-3), monitor all agents (7-7, 7-11), inspect them every year (7-10), and report to the CBE every quarter (9). The CBE will send banks a model for assessing agents **before approval** (8-1-6). The circular gives banks no tool for monitoring the quality of agents' KYC files **after approval**.

## 2. What we build

**Working name:** رقيب الوكلاء (Agent Watch). It is a decision-support tool for the bank's compliance team. The main user is the bank's **auditor**, deciding which files to inspect today, what evidence to request, and whether the problem was fixed. The tool never blocks a customer or stops an agent by itself. It ranks, explains and recommends a review.

| Part | What it does |
|---|---|
| File checks | Rules for each customer file, each linked to a circular clause or an EMLCU duty. Each file is checked against the requirement for **its product and channel on its submission date**, because simplified due diligence applies to some inclusion products. The checks look for: a required item missing; an ID number that does not match the date of birth or gender in the file; a transaction outside the agent's contract hours or premises; a service the agent is not allowed to provide; documents not at the bank after 30 working days. A missing item, an allowed exception and a suspected identity link are shown separately. |
| File risk score | A model that gives each file a risk score with reasons. It is trained on a public account-opening fraud dataset (section 3). |
| Links between files | The same **customer** phone, customer device, address or ID across files of unrelated customers, at one agent or across nearby agents. The agent's own tablet is shared by every customer at that outlet, so it is **not** a red flag. Household sharing (same surname and address) is shown as its own link type. |
| Confirmed-fraud check | Idea from a team member's SaGuard proposal, kept inside one bank. When the bank confirms that an account was used to receive stolen money, it goes on a **confirmed-fraud list**. Every new file is checked against that list: a customer phone, address or ID linked to a listed account raises an alert for the auditor, never an automatic refusal. Each confirmed account also counts against the agent who opened it, unless the review shows a genuine customer who was tricked after a correct onboarding. |
| Agent risk score | Each agent compared with similar agents (same governorate, urban or rural, same agent type, similar workload): volume spikes, work outside contract hours, rule failures, linked files, complaints, later problems with accounts it opened. A referral from the digital identity system to an agent is a **documented route, not a failure**; what counts is what happened after the referral, such as evidence still missing. Each agent's figure shows its denominator (reviewed comparable files), sample size and uncertainty. Rankings are hidden for small samples. |
| Audit plan | This week's review list, sized to the number of auditors. Most slots come from the ranking. Some go to outlets with little recent coverage, and 10-20% are chosen at random. The random draw is recorded so that it can estimate the overall defect rate. |
| Follow-up | Coaching, record corrections and escalation, each with an owner and due date. Recheck dates, and repeated problems reopen the case. The agent can add context, and **a second reviewer must approve any adverse action**. |
| Reports | A draft of the quarterly report to the CBE's Financial Inclusion Sector (clause 9). It can be rebuilt as it stood on any date, and every total can be traced back to its files. Also an audit trail of every alert, review, decision and rule change. |

## 3. Data

Everything in the demo is synthetic or public, and is labelled as such. The bank adds its real data after the pitch.

| Layer | Source | Use |
|---|---|---|
| Customer files and agents in Egypt | **Our own synthetic generator**: agents in Egyptian governorates (post offices, payment outlets, telecom stores), contract hours and premises, customer files, verification results, document arrival dates and complaints, over about six months. | The whole demo, the agent scores and the audit plan. |
| Known problems | **Planted scenarios** in the synthetic data: after-hours bulk opening; one customer phone across unrelated customers; ID number that does not match the file; late documents; required evidence still missing after a referral; slow spread across nearby agents; a mule ring whose confirmed-fraud accounts share phones with new files at other agents. Also **harmless look-alikes**: families sharing a phone; rural customers with old IDs; market-day peaks; a rural mobile team working a scheduled evening campaign on one approved tablet with all evidence present; and a genuine customer who later becomes a mule, to show that later harm does not prove poor onboarding. | Testing whether the tool finds problems without flagging harmless cases, especially in rural areas. |
| File-level fraud patterns | **Bank Account Fraud (BAF)** dataset suite from Feedzai (NeurIPS 2022), generated from real online account-opening data, with fraud labels and age, income and employment status. **To check first:** licence, columns, file size. Downloading needs the team's approval. | Training and testing the file risk score, and a fairness check by age and income on data that started from real applications. |
| Later, optional | Synthetic transaction datasets such as IBM's AML data (licence CDLA-Sharing-1.0, per its GitHub page). SAML-D is CC BY-NC-SA 4.0 per answer 2, and the non-commercial term matters for a bank pilot. | Following accounts after they open, to spot mule behaviour. |
| The bank's real data | A **data template**: one CSV per table (agents, files, verification results, documents, complaints, audit outcomes) with fixed column names and types. | The bank fills the template and the same pipeline runs. Once auditors' decisions build up, the models are retrained on them. |

**Size of the synthetic data.** Make it large enough for agent patterns to show, for example 60-80 agents and about 15,000-20,000 files over six months (a few MB). A demo of about 700 files with 15-20 agents would give each agent only 35-50 files, which is too few to compare agents. A small set of about 700 files can still be cut out for the live demo screens.

**Identifiers in the demo:** names such as `DEMO-PERSON-0042`, non-dialable phone tokens and random photo tokens. Every screen and export is labelled "Synthetic demonstration". The demo uses no faces, biometrics, ID images or registry calls. Phone and ID numbers are stored as fingerprints made with a secret key (keyed hashing, such as HMAC). A plain hash is not enough: Egypt has only about 400 million possible mobile numbers (4 prefixes × 8 digits), so a plain hash can be reversed by trying them all. **[TODO] Decision:** whether the ID check uses structurally valid but synthetic national ID numbers, which could match a real person's number by chance, or a token with the same fields.

**Realism facts:** answer 2 gives sourced values for the governorate codes (Bibliotheca Alexandrina guide), mobile prefixes (NTRA via ITU) and post office hours. The urban and rural mix of unbanked agent applicants and daily openings per agent were not found, so they are assumptions and must be labelled as such.

## 4. How we will show that it works

All results are on synthetic data and will be called "results on planted scenarios", not real accuracy.

- **Same budget, three methods:** random review, product-aware rules, and rules plus links, each with the same number of review slots.
- **Problems found within the budget:** confirmed problems among the files reviewed (precision at the budget). This is **not** the overall defect rate, which needs the separate random sample.
- **Each scenario:** the share of each planted scenario that the tool finds (recall on synthetic data).
- **Harmless look-alikes:** how often they are flagged, by urban or rural area and by governorate, with counts and uncertainty.
- **Fair test:** freeze the scenarios before comparing methods. Hold out later weeks and agents the model has not seen. Score each file using only what was known when it was submitted.
- **BAF file score:** PR-AUC, recall at a fixed review rate, and fairness by age and income.
- **Explanations:** every alert shows its reasons and the circular clause behind it.
- **Business value:** time saved per review, measured on the demo and labelled as an estimate. Labour value = files reviewed × minutes saved per file ÷ 60 × hourly cost, minus running costs. Count avoided losses only where they can be attributed. Possible penalties are context, not savings: AML Law 80 of 2002, Art. 15 (EGP 100,000-500,000 and/or prison for breaching Arts. 8, 9, 11), Art. 16 (companies EGP 100,000-5,000,000), and Art. 16 bis (supervisory measures).

## 5. Phases

The task-by-task checklist for each phase is in [PLAN.md](../PLAN.md). The four items marked ★ make the project complete for the competition.

| Phase | Work | Result |
|---|---|---|
| 0 | Switch confirmed on 6 Dec 2026. Update CLAUDE.md and PLAN.md. Assign roles. ★ Get the judging criteria and check the plan against them. | Agreed scope |
| 1 | Design the data template with ★ a data dictionary, then build the synthetic generator with planted scenarios and look-alikes. Check BAF and download it if approved. | Data and data dictionary |
| 2 | File checks (rules), links between files, and the BAF file score. | File-level results |
| 3 | Agent score with peer groups, and the audit plan with random reviews. | Agent-level results |
| 4 | Evaluation, fairness and explanations (reusing the Phase 4 methods from problem 1), and ★ an estimate of the business value. | Evaluation report |
| 5 | Web demo in Arabic (reusing the current server and pages): agent map and list, agent page with reasons, file page, weekly audit list, quarterly report draft, audit trail. ★ A README that explains how to install, generate the data, run the demo and reproduce the results. | Demo and README |
| 6 | Architecture diagram, deck update with real results, and ★ a rehearsal with Q&A practice. | Presentation |

**Later, for one slide only (not in the demo):** banks could share keyed fingerprints of confirmed-fraud accounts and of agent problems, so that "caught once" at one bank is "flagged everywhere". The circular already points this way: a bank must give the reasons when a new agent previously worked for another bank (8-2-2-17), and the CBE keeps a register of approved agents (7-5). Cross-bank sharing needs a legal review under banking secrecy (Law 194 of 2020, Art. 140 onwards) and a trusted party to hold the secret key.

## 6. What we reuse from problem 1

The standard-library web server, SQLite and Arabic pages; the reason-code approach; the fairness review method (rules fixed before results); the disk guard and resumable steps; the audit trail; the notebook layout. The problem 1 work stays in git history and can be shown as earlier work.

## 7. Open questions

- **[TODO]** Deadlines for the professor and the bank committee.
- **[TODO]** Judging criteria, and whether fully synthetic data is acceptable to the professor and the organisers.
- **[TODO]** Team roles. Answer 2 suggests one person for each of: rules and sources; synthetic data and evaluation; links and ranking; web app and case history. The shared test would be an auditor taking one case from selection through evidence, decision and recheck, then rebuilding the same quarterly figure.
- BAF licence, columns and size.
- The CBE digital identity rules (Book 17, chapter 4) and inclusion limits (Book 10, chapter 3): `cbe.org.eg` blocks automated reading, so a team member should download them.
- What the CBE's agent assessment model (8-1-6) contains, once it is published.
- Legal review of collecting agent device and location data, and of sharing fraud signals between banks.
