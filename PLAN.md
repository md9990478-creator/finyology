# FinYology – Project Plan: Agent Watch (problem statement 7)

This file tracks the work: the phases, the tasks in each, the decisions made and the open questions. Start here. The design (what the platform does, the data, how we test it) is in [docs/plan-problem-7.md](docs/plan-problem-7.md), and the working rules are in [CLAUDE.md](CLAUDE.md).

**Shared material:**

- Project explainer for new members: [Agent Watch: the full project explained](https://claude.ai/artifact/KcSanHGeAbB6miwwYjVXx6)
- Presentation for the professor: [Agent Watch: Problem 7 presentation](https://claude.ai/artifact/UwP3iWGpoqLFq5McJUTD2x), with a PowerPoint backup in [docs/presentation/](docs/presentation/)
- Research and source checks: [docs/research/](docs/research/)

## Status

| Phase | What | Status |
|---|---|---|
| 0 | Scope | In progress: roles, problem wording, deadlines and judging criteria still open |
| 1 | Data | Done: template, data dictionary, generator, checks and `notebooks/01_data.ipynb` |
| 2 | File level | Done: file checks, links, file score and `notebooks/02_files.ipynb` |
| 3 | Agent level | Done: agent score, weekly audit plan, simulated reviews with learning, and `notebooks/03_agents.ipynb` |
| 4 | Evaluation | Not started |
| 5 | Demo and README | Not started |
| 6 | Presentation | Deck for the professor done; final deck not started |

Deadlines: **[TODO]** professor ____ ; bank committee ____

The four tasks marked ★ are the ones that make the project complete for the competition, beyond the core build.

## Phase 0: Scope

- [x] Choose problem statement 7 (6 Dec 2026)
- [x] Research the rules and check the sources ([docs/research/](docs/research/))
- [x] Write the project explainer and the presentation for the professor
- [x] Update CLAUDE.md and PLAN.md
- [ ] Assign the four roles (see Roles) **[TODO]**
- [ ] Check the problem 7 wording against the organisers' list **[TODO]**
- [ ] Get the deadlines **[TODO]**
- [ ] ★ Get the judging criteria, check this plan against them, and ask the professor whether fully synthetic data is acceptable **[TODO]**

## Phase 1: Data

- [x] Decide the synthetic national ID format: realistic 14-digit numbers, never shown in full (7 Dec 2026)
- [x] Design the data template the bank would fill: eight tables in `src/agentwatch/schema.py`, empty CSVs in [docs/data-template/](docs/data-template/)
- [x] ★ Write the data dictionary: [docs/data-dictionary.md](docs/data-dictionary.md), generated from the schema
- [x] Build the synthetic data generator (`python -m src.agentwatch.generate`, seed 42): 72 agents, 102 outlets and 16,886 files from January to June 2027, with 9 planted problems and 6 harmless look-alikes recorded in `truth/files.csv`
- [x] Data checks (`python -m src.agentwatch.check_data`): the template, and that every planted scenario is where it should be
- [x] Check the BAF dataset: licence CC BY-NC-ND 4.0 per its datasheet (non-commercial use; no sharing of modified copies); 6 datasets of 1 million rows each
- [x] Decide whether to use BAF: not used (7 Dec 2026), because its columns describe online applications (email, device, session, velocity) and few match an agent's customer file
- [x] Notebook `notebooks/01_data.ipynb`: explore the synthetic data (figures in `reports/figures/01_*`)

## Phase 2: File level

- [x] File checks (`src/agentwatch/checks.py`): contract hours, allowed products, proxies, ID digits, and required documents by product against the 30-working-day deadline, each tied to a circular clause. One rule version for now; rules that change by date come later if needed
- [x] Links between files (`src/agentwatch/links.py`): customer phones shared by unrelated families, duplicate national IDs, and links to the confirmed-fraud list (recent links weigh more; old ones may be reassigned numbers). Family links are left out
- [x] File score (`python -m src.agentwatch.score`): points for each failed check and risky link, each with its reason, clause and Arabic title; points are demo weights to agree with the bank
- [x] Link graph: groups of files joined across families (8 groups, 52 files in the synthetic data)
- [x] Notebook `notebooks/02_files.ipynb`. On planted scenarios: every problem whose evidence exists on the data date is found, 98.9% of flagged files are problems, and only 6 of 16,205 harmless files are flagged (recycled numbers, 1 point each). Naive rules would flag thousands of harmless files

## Phase 3: Agent level

- [x] Agent score compared with similar agents (`src/agentwatch/agents.py`): peers are the same agent type in the same kind of area; an agent's rate is pulled towards its peers' when it has few files, with the number of files, a 90% interval and how sure we are that it is above its peers. Needs review when 95% sure, or when the same violation repeats 3+ times (clause 7-11). Thresholds are demo settings
- [x] Weekly audit plan (`python -m src.agentwatch.audit plan --week YYYY-MM-DD`): 25 slots a week, 15 ranked from the last eight weeks, 5 for outlets not reviewed for four weeks, 5 random drawn first from the week's files; each plan uses only what the bank knew that week
- [x] Learning from reviews (`python -m src.agentwatch.audit simulate`): simulated auditors (find 95% of problems, wrongly flag 2% of sound files) review every week's plan; from week 6 a logistic regression learns from their decisions and ranks the candidates. Labelled as simulated
- [x] Notebook `notebooks/03_agents.ipynb` (figures in `reports/figures/03_*`). On planted scenarios: 14 agents need review, all with planted problems; look-alikes alone flag no agent; the only planted agents not flagged have a single fraud-linked file. Six months of plans review 580 of 16,886 files (3.4%) and find 341 of 681 problem files (50%); every ranked slot holds a problem. Learning gives the same ranking as the points on this clean data, so its value must be shown on real decisions. Random slots estimate 8.8% (95% range 3.8–13.8%) against a true 4.0%, because they include the auditors' mistakes

## Phase 4: Evaluation

- [ ] Same review budget, three methods: random review, rules only, rules plus links
- [ ] Share of each planted scenario found, and false flags on harmless look-alikes by urban or rural area and governorate
- [ ] Learning from reviews: does the ranking improve on later weeks (PR-AUC, problems found per review slot); false flags by age band and gender
- [ ] Check that every alert shows its reasons and clause
- [ ] ★ Business value estimate: reviewer time saved per file, labelled as an estimate
- [ ] Evaluation and fairness report (notebook `notebooks/04_evaluation` and `reports/`)

## Phase 5: Demo and README

- [ ] Arabic website with the eight screens (four if time is short), "Synthetic demonstration" on every screen
- [ ] ★ README: how to install, generate the data, run the demo and reproduce the results

## Phase 6: Presentation

- [ ] Architecture diagram
- [ ] Update the deck with the real results
- [ ] ★ Rehearsal, with Q&A practice on the expected questions
- [ ] Final check against the judging criteria

## Minimum version if time is short

Rules and links only (no learning from reviews); agent ranking; a comparison with random review; four demo screens (agents, file page, weekly audit list, follow-up). The README and the rehearsal stay in.

## Roles

| Role | Owns | Person |
|---|---|---|
| Rules and sources | File checks, each tied to a circular clause; keeping every fact sourced | **[TODO]** |
| Data and evaluation | Data template and dictionary, synthetic data, planted scenarios, tests | **[TODO]** |
| Links and ranking | Links between files, risk scores, weekly audit plan | **[TODO]** |
| Website and case history | Demo screens, follow-up, quarterly report draft, audit trail, README | **[TODO]** |

Team: Mohamed Soliman (team leader), Loay Ayman, Ahmed Mamdouh, Abdelrahman Hossam, Shady Wael.

## Decisions

1. **6 Dec 2026: problem statement 7.** It has a direct regulatory basis: the CBE circular of 3 Nov 2026 makes banks fully responsible for their agents (clause 7-8), and nothing yet checks the quality of agents' files day to day.
2. **Data:** synthetic data built by us. The bank adds its real data later through the data template.
3. **People decide:** the platform ranks, explains and recommends a review. It never blocks a customer or stops an agent, and any action against an agent needs a second reviewer.
4. **Compare like with like:** agents are compared only with similar agents, so rural and busy outlets are not flagged unfairly.
5. **SaGuard (a team member's idea):** the confirmed-fraud check is part of the platform; sharing signals across banks is a future slide only, not in the demo.
6. **7 Dec 2026: no BAF dataset.** Its online-application columns do not match agents' files, and its licence (CC BY-NC-ND 4.0) is non-commercial. The AI parts are peer comparison of agents, a link graph, and a model that learns from auditors' decisions (simulated in the demo).
7. **7 Dec 2026: the project name stays Agent Watch (رقيب الوكلاء).** The team weighed Bayyina, BankEye, Khatm and Amana. A web search found no banking or KYC product with the same name; no Egyptian trademark search was done.

## Open questions

- **[TODO]** Deadlines, judging criteria, and whether fully synthetic data is acceptable.
- **[TODO]** Roles.
- The CBE digital identity rules (Book 17, chapter 4) and inclusion limits (Book 10, chapter 3): `cbe.org.eg` blocks automated reading, so a team member should download them.
- What the CBE's agent assessment model (clause 8-1-6) contains, once it is published.
- Legal review of collecting agents' device and location data, and of sharing fraud signals between banks.
