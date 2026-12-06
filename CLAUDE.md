# FinYology – Project Context for Claude Code

> Read this file first. It explains what this project is, who is on the team, what we are building, and how to work with us.
> Sections marked **[TODO]** must be filled in by the team — never invent their content.

---

## 1. What FinYology is

- **FinYology** is a fintech competition run in partnership with a bank in Egypt, organized through our university (**ECU – Egyptian Chinese University, Faculty of Computer Science**).
- Organizers published a set of **FinTech problem statements**. Each team picks **one** and builds an **AI & Data Science** solution for it.
- Presentation flow:
  1. Present to our professor (internal review).
  2. Present to a **committee from the bank**.
- The judges are **bankers and regulators-minded people, not only engineers**. Business value, risk logic, regulatory fit, and a clear demo matter as much as model accuracy.

## 2. Team

The first four members are **Data Science majors** (comfortable with Python, pandas, scikit-learn, ML basics).

| Name | Role |
|---|---|
| Mohamed Soliman | Team leader |
| Loay Ayman | Member |
| Ahmed Mamdouh | Member |
| Abdelrahman Hossam | Member |
| Shady Wael | Member (joined December 2026) |

**[TODO]** Assign the four roles in [PLAN.md](PLAN.md) (rules and sources / data and evaluation / links and ranking / website and case history).

## 3. Chosen problem statement

**Since 6 December 2026: problem statement 7, the quality of KYC done by banking agents.** The working name of our solution is **Agent Watch** (رقيب الوكلاء).

**Problem statement 7, word for word as recorded by the team** (**[TODO]** check it against the organisers' list):

> A bank trying to serve remote customers but cannot guarantee the quality of KYC done by other agents. So what can we do to ensure quality of KYC done by other agents?

Treat that text as the source of truth over this summary.

### The problem in plain words
Banks reach remote customers through **banking agents** (post offices, payment outlets, mobile shops) that identify customers and take their applications. The bank only receives the finished file, so it cannot see whether the KYC was done properly. Under the CBE circular of 3 November 2026 the bank is fully responsible for everything its agents do (clause 7-8), must make sure they apply its identification procedures (7-3), monitor them (7-7, 7-11), inspect them yearly (7-10) and report quarterly (9). The CBE's own model assesses an agent before approval (8-1-6); nothing checks the quality of its files day to day after that.

### Earlier work
From November to 5 December 2026 the team worked on **problem statement 1** (loans for clients with no credit history), using Home Credit data. That plan is archived in `docs/archive/PLAN-problem-1.md`; its code, notebooks and reports stay in the repository and can be reused (web server, reason codes, fairness method).

## 4. Solution direction (current plan — can change)

**A decision-support platform for the bank's compliance team that checks agents' customer files, ranks files and agents for review, and explains why.** The main user is the bank's auditor. Full design: [docs/plan-problem-7.md](docs/plan-problem-7.md).

1. **File checks:** rules tied to circular clauses, applied by each file's product and date.
2. **Links between files:** shared customer phones, addresses or IDs, and links to accounts confirmed as fraud. The agent's own tablet is not a red flag.
3. **Risk scores:** a file score with reasons, and an agent score compared only with similar agents.
4. **Weekly audit plan:** ranked slots, coverage slots and a random share.
5. **Follow-up and reports:** coaching, corrections, escalation with a second reviewer; a draft of the quarterly CBE report; an audit trail.
6. **People decide:** the platform never blocks a customer or stops an agent.

## 5. Data strategy

- We do **not** have real bank or agent data. Use:
  - **Our own synthetic data generator:** agents in Egyptian governorates, customer files, verification results, document dates, complaints and a confirmed-fraud list, with **planted scenarios** and **harmless look-alikes**, all labelled.
  - **Bank Account Fraud (BAF)** by Feedzai (NeurIPS 2022), generated from real account-opening data, for the file risk score, if its licence allows.
  - A **data template** the bank can fill with its real data later.
- Every screen and export says "Synthetic demonstration". Always document where every dataset and feature comes from. Never present synthetic data as real.

## 6. Modeling guidelines

- **Rules first:** every check is tied to a circular clause or an AML duty.
- **File score:** gradient boosting (LightGBM or XGBoost) on BAF, with SHAP reason codes.
- **Agent score:** comparison with peer groups (region type, agent type, workload), showing the number of files behind it and its uncertainty.
- **Evaluation:** with the same review budget, compare random review, rules only, and rules plus links. Report precision at the budget, recall of planted scenarios, false flags on harmless look-alikes by area, and PR-AUC for the BAF score. Call results "results on planted scenarios", never real accuracy.
- **Fairness:** report false flags by urban or rural area and governorate; check the BAF score by age and income.
- **Business framing:** reviewer time saved per file, labelled as an estimate.

## 7. Regulatory context (Egypt) — to verify before presenting

- **CBE circular of 3 November 2026 on banking agents:** the official text, checked byte for byte against the CBE's own PDF, is in `docs/research/2026-11-03-cbe-banking-agents-circular-ar.txt`. Clause numbers are section first (7-8 = section 7, item 8).
- **AML Law 80 of 2002** (FRA's updated text): Art. 15 (EGP 100,000-500,000 and/or prison for breaching Arts. 8, 9, 11), Art. 16 (companies EGP 100,000-5,000,000), Art. 16 bis (supervisory measures).
- The research checks and their sources are in `docs/research/` (reviews of two research answers, dated). Use only facts marked confirmed there.
- Central Bank of Egypt (CBE) regulates lending and fintech (including a fintech regulatory sandbox).
- I-Score is Egypt's credit bureau.
- Egypt's Personal Data Protection Law (Law No. 151 of 2020) — relevant for consent and use of alternative data.
- **Verify all regulatory claims from official sources before they go into slides.**
- Cited, dated research notes (what is verified, sources, open questions) live in the project skill `.claude/skills/egypt-lending/`. Read it before writing anything about Egyptian regulation. Note: the PDPL does not apply to personal data held by banks under CBE supervision (issuing law Art. 3(6)), so bank data falls under banking secrecy and CBE rules; see the skill before writing about consent.
- Open research questions for an external search: `docs/chatgpt-research-brief.md`.

## 8. Deliverables

The tasks behind each deliverable are in [PLAN.md](PLAN.md).

- [ ] Clean, reproducible code repo (this repo), with a README on how to install, generate the data, run the demo and reproduce the results
- [ ] Data template with a data dictionary, and the synthetic data generator
- [ ] Data exploration notebooks
- [ ] Rules, link checks, trained models and an evaluation report
- [ ] Explainability and fairness report
- [ ] Business value estimate (labelled as an estimate)
- [ ] Demo app (an Arabic website, reusing the existing web server)
- [ ] Architecture diagram (agent file → checks → scores → audit list → reviewer → follow-up → report and audit log)
- [x] Presentation deck for the professor (Claude Design, with a PowerPoint backup in `docs/presentation/`)
- [ ] Final deck for the bank committee, and a rehearsal with Q&A practice

**[TODO]** Deadlines: internal presentation date ____ ; bank committee date ____
**[TODO]** Judging criteria from organizers (if published): ____

## 9. Suggested repo structure

Problem 1 code stays where it is. Problem 7 (Agent Watch) code goes in its own package and folders, so the two never mix.

```
finyology/
├── CLAUDE.md
├── PLAN.md                  # phases and tasks (problem 7)
├── README.md
├── requirements.txt
├── data/
│   ├── raw/                 # original downloads (git-ignored)
│   ├── synthetic/           # problem 1 synthetic data
│   └── agent_watch/         # problem 7 synthetic data and BAF (git-ignored if large)
├── docs/                    # plan, research, archive, presentation
├── notebooks/               # 01-05: problem 1
│   └── agent_watch/         # 01_data, 02_files, 03_agents, 04_evaluation
├── src/
│   ├── data/ features/ models/ explain/   # problem 1
│   ├── agentwatch/          # problem 7: generator, rules, links, scores, audit plan
│   └── app/                 # web demo (server reused; new Agent Watch pages)
├── models/                  # saved model artifacts (git-ignored if large)
└── reports/                 # figures and metrics (problem 7 under reports/agent_watch/)
```

## 10. How to work with us

- Language: code, comments, and docs in **English**. The team may chat in Egyptian Arabic — reply in the language you are addressed in.
- Python 3.10+, pandas, scikit-learn, LightGBM/XGBoost, SHAP, Streamlit, matplotlib/plotly.
- Keep things **simple and explainable** — four students, limited time, demo must run reliably on a laptop.
- Set random seeds; everything should be reproducible.
- Before big decisions (changing the dataset, the model family, or the solution direction), **explain the options and ask first**.
- Do not invent competition rules, problem-statement text, deadlines, or regulatory facts. If unknown, mark as **[TODO]** and ask.
- After finishing a task, summarize briefly what changed and what is next.
