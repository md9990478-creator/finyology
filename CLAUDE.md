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

**Since 6 December 2026: problem statement 7, the quality of KYC done by banking agents.** The name of our solution is **Agent Watch** (رقيب الوكلاء), confirmed by the team on 7 Dec 2026.

**Problem statement 7, word for word as recorded by the team** (**[TODO]** check it against the organisers' list):

> A bank trying to serve remote customers but cannot guarantee the quality of KYC done by other agents. So what can we do to ensure quality of KYC done by other agents?

Treat that text as the source of truth over this summary.

### The problem in plain words
Banks reach remote customers through **banking agents** (post offices, payment outlets, mobile shops) that identify customers and take their applications. The bank only receives the finished file, so it cannot see whether the KYC was done properly. Under the CBE circular of 3 November 2026 the bank is fully responsible for everything its agents do (clause 7-8), must make sure they apply its identification procedures (7-3), monitor them (7-7, 7-11), inspect them yearly (7-10) and report quarterly (9). The CBE's own model assesses an agent before approval (8-1-6); nothing checks the quality of its files day to day after that.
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
  - **Simulated auditor decisions** in the demo, so the platform can show what the reviews say about each check; the bank's real reviews replace them later.
  - A **data template** the bank can fill with its real data later.
- We decided on 7 Dec 2026 **not to use the BAF dataset**: its columns describe online applications (email, device, session), not agents' customer files, and its licence is non-commercial.
- Every screen and export says "Synthetic demonstration". Always document where every dataset and feature comes from. Never present synthetic data as real.

## 6. Modeling guidelines

- **Rules first:** every check is tied to a circular clause or an AML duty.
- **File score:** points for each failed check and risky link, each with its reason and clause.
- **Learning from reviews:** a logistic regression learns from auditors' decisions how well each check is confirmed, and advises the compliance team on the points; a person decides. It does not rank files: in the phase 4 test that pushed rare serious problems down (decision 8 in PLAN.md, 7 Dec 2026). In the demo the decisions are simulated and labelled as such.
- **Agent score:** comparison with peer groups (region type, agent type, workload), showing the number of files behind it and its uncertainty.
- **Link analysis:** a graph of files joined by shared customer phones, addresses or IDs, to find rings across agents.
- **Evaluation:** with the same review budget, compare random review, rules only, and rules plus links. Report precision at the budget, recall of planted scenarios, false flags on harmless look-alikes by area, and whether learning from reviews improves the ranking on later weeks (PR-AUC). Call results "results on planted scenarios", never real accuracy.
- **Fairness:** report false flags by urban or rural area, governorate, age band and gender.
- **Business framing:** reviewer time saved per file, labelled as an estimate.

## 7. Regulatory context (Egypt) — to verify before presenting

- **CBE circular of 3 November 2026 on banking agents:** the official text, checked byte for byte against the CBE's own PDF, is in `docs/research/2026-11-03-cbe-banking-agents-circular-ar.txt`. Clause numbers are section first (7-8 = section 7, item 8).
- **AML Law 80 of 2002** (FRA's updated text): Art. 15 (EGP 100,000-500,000 and/or prison for breaching Arts. 8, 9, 11), Art. 16 (companies EGP 100,000-5,000,000), Art. 16 bis (supervisory measures).
- The research checks and their sources are in `docs/research/` (reviews of two research answers, dated). Use only facts marked confirmed there.
- The Central Bank of Egypt (CBE) regulates banks and their agents.
- Egypt's Personal Data Protection Law (Law No. 151 of 2020) excludes personal data held by the CBE and the banks it supervises (issuing law Art. 3(6)); bank data falls under banking secrecy (Law 194 of 2020) and CBE rules. The law can still apply to outside companies such as agents or software vendors.
- **Verify all regulatory claims from official sources before they go into slides.**
- Research brief for external searches: `docs/research-brief-agent-kyc.md`.

## 8. Deliverables

The tasks behind each deliverable are in [PLAN.md](PLAN.md).

- [ ] Clean, reproducible code repo (this repo), with a README on how to install, generate the data, run the demo and reproduce the results
- [ ] Data template with a data dictionary, and the synthetic data generator
- [ ] Data exploration notebooks
- [ ] Rules, link checks, trained models and an evaluation report
- [ ] Explainability and fairness report
- [ ] Business value estimate (labelled as an estimate)
- [ ] Demo app (an Arabic website)
- [ ] Architecture diagram (agent file → checks → scores → audit list → reviewer → follow-up → report and audit log)
- [x] Presentation deck for the professor (Claude Design, with a PowerPoint backup in `docs/presentation/`)
- [ ] Final deck for the bank committee, and a rehearsal with Q&A practice

Deadlines: **bank committee on Monday 14 December 2026**, with a working demo and the final deck (told by the team leader on 7 Dec 2026); internal presentation date **[TODO]** ____
**[TODO]** Judging criteria from organizers (if published): ____

## 9. Suggested repo structure

```
finyology/
├── CLAUDE.md
├── PLAN.md                  # phases and tasks
├── README.md
├── requirements.txt
├── data/
│   ├── raw/                 # downloads (git-ignored)
│   ├── synthetic/           # generated agents and customer files (committed, synthetic)
│   └── processed/
├── docs/                    # design, research, presentation
├── notebooks/               # 01_data, 02_files, 03_agents, 04_evaluation
├── src/
│   ├── agentwatch/          # generator, rules, links, scores, audit plan
│   └── app/                 # Arabic web demo
├── models/                  # saved model artifacts (git-ignored if large)
└── reports/                 # figures and metrics for the presentation
```

## 10. How to work with us

- Language: code, comments, and docs in **English**. The team may chat in Egyptian Arabic — reply in the language you are addressed in.
- Python 3.10+, pandas, scikit-learn, LightGBM/XGBoost, SHAP, matplotlib/plotly. The demo is a static Arabic website in `src/app/web` (HTML, CSS, JavaScript, no build step), fed by `python -m src.app.export` (decision 9 in PLAN.md).
- Keep things **simple and explainable** — four students, limited time, demo must run reliably on a laptop.
- Set random seeds; everything should be reproducible.
- Before big decisions (changing the dataset, the model family, or the solution direction), **explain the options and ask first**.
- Do not invent competition rules, problem-statement text, deadlines, or regulatory facts. If unknown, mark as **[TODO]** and ask.
- After finishing a task, summarize briefly what changed and what is next.
