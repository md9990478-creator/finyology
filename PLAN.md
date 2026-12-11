# FinYology – Project Plan: Agent Watch (problem statement 7)

This file tracks the work: the phases, the tasks in each, the decisions made and the open questions. Start here. The design (what the platform does, the data, how we test it) is in [docs/plan-problem-7.md](docs/plan-problem-7.md), and the working rules are in [CLAUDE.md](CLAUDE.md).

**Shared material:**

- Project explainer for new members: [Agent Watch: the full project explained](https://claude.ai/artifact/KcSanHGeAbB6miwwYjVXx6)
- Presentation for the professor: [Agent Watch: Problem 7 presentation](https://claude.ai/artifact/UwP3iWGpoqLFq5McJUTD2x), with a PowerPoint backup in [docs/presentation/](docs/presentation/)
- Research and source checks: [docs/research/](docs/research/)

## Status

| Phase | What | Status |
|---|---|---|
| 0 | Scope | In progress: roles, problem wording, the professor's date and judging criteria still open |
| 1 | Data | Done: template, data dictionary, generator, checks and `notebooks/01_data.ipynb` |
| 2 | File level | Done: file checks, links, file score and `notebooks/02_files.ipynb` |
| 3 | Agent level | Done: agent score, weekly audit plan, simulated reviews, advice on each check, and `notebooks/03_agents.ipynb` |
| 4 | Evaluation | Done: methods compared, fairness, the model-ranking test, business value and `notebooks/04_evaluation.ipynb` |
| 5 | Demo and README | Done: the Arabic website (eight screens, batch upload, recheck after action) and the README; team review open |
| 6 | Presentation | Deck for the professor done; final deck not started |

Deadlines: **bank committee on Monday 14 Dec 2026**, with a working demo and the final deck; professor **[TODO]** ____

### The week to 14 December (proposed)

With one week we build the minimum version (see below): four demo screens, and only the evaluation the deck needs.

| Day | Work |
|---|---|
| Mon 7 – Tue 8 Dec | The team: the judging criteria, the problem wording and the roles **[TODO]** |
| Tue 8 – Wed 9 Dec | Done on Mon 7 Dec. Phase 4: random review against rules only and rules plus links, with the same review budget; false flags by area, governorate, age band and gender; ★ business value estimate |
| Wed 9 – Fri 11 Dec | Phase 5: the Arabic website with four screens (agents, file page, weekly audit list, follow-up), "Synthetic demonstration" on every screen; ★ README |
| Sat 12 Dec | Phase 6: architecture diagram; the final deck with the results; screenshots and a screen recording of the demo as a backup |
| Sun 13 Dec | ★ Rehearsal with Q&A practice; run the demo on the laptop that will be used on the day |
| Mon 14 Dec | Bank committee |

The four tasks marked ★ are the ones that make the project complete for the competition, beyond the core build.

## Phase 0: Scope

- [x] Choose problem statement 7 (6 Dec 2026)
- [x] Research the rules and check the sources ([docs/research/](docs/research/))
- [x] Write the project explainer and the presentation for the professor
- [x] Update CLAUDE.md and PLAN.md
- [ ] Assign the four roles (see Roles) **[TODO]**
- [ ] Check the problem 7 wording against the organisers' list **[TODO]**
- [ ] Get the deadlines: bank committee on Mon 14 Dec 2026, with a working demo and the final deck; professor **[TODO]**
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

- [x] File checks (`src/agentwatch/checks.py`): contract hours, allowed products, proxies, ID digits, files whose identity check failed or is missing (added 11 Dec 2026), and required documents by product against the 30-working-day deadline, each tied to a circular clause. One rule version for now; rules that change by date come later if needed
- [x] Links between files (`src/agentwatch/links.py`): customer phones shared by unrelated families, duplicate national IDs, and links to the confirmed-fraud list (recent links weigh more; old ones may be reassigned numbers). Family links are left out
- [x] File score (`python -m src.agentwatch.score`): points for each failed check and risky link, each with its reason, clause and Arabic title; points are demo weights to agree with the bank
- [x] Link graph: groups of files joined across families (8 groups, 52 files in the synthetic data)
- [x] Notebook `notebooks/02_files.ipynb`. On planted scenarios: every problem whose evidence exists on the data date is found, 99.2% of flagged files are problems, and only 6 of 16,051 harmless files are flagged (recycled numbers, 1 point each). Naive rules would flag thousands of harmless files

## Phase 3: Agent level

- [x] Agent score compared with similar agents (`src/agentwatch/agents.py`): peers are the same agent type in the same kind of area; an agent's rate is pulled towards its peers' when it has few files, with the number of files, a 90% interval and how sure we are that it is above its peers. Needs review when 95% sure, or when the same violation repeats 3+ times (clause 7-11); slips that also happen at sound agents, such as ID digits that do not match, count in the rate only (decision 11). Thresholds are demo settings
- [x] Weekly audit plan (`python -m src.agentwatch.audit plan --week YYYY-MM-DD`): 25 slots a week, 15 ranked by the agreed points from the last eight weeks, 5 for outlets not reviewed for four weeks, 5 random drawn first from the week's files; spare slots (first weeks) go to more of the week's files at random; each plan uses only what the bank knew that week
- [x] Learning from reviews (`python -m src.agentwatch.audit simulate`): simulated auditors (find 95% of problems, wrongly flag 2% of sound files) review every week's plan. A logistic regression learns from their decisions, and the platform shows the compliance team, for each check, the reviewed files, the share the auditors confirmed and the model's weight; a person decides whether its points change (decision 8). Labelled as simulated
- [x] Notebook `notebooks/03_agents.ipynb` (figures in `reports/figures/03_*`). On planted scenarios: 15 agents need review, 14 of them with planted problems (the other, AG-067, has 7 files whose identity check failed); look-alikes alone flag no agent; the only planted agents not flagged have a single fraud-linked file. Six months of plans review 625 of 16,886 files (3.7%) and find 377 of 835 problem files (45%); every ranked slot holds a problem. Random slots estimate 6.4% (95% range 2.1–10.7%) against a true 4.9%: five a week give only a rough estimate

## Phase 4: Evaluation

- [x] Same review budget (625 reviews, 25 a week), four methods (`src/agentwatch/evaluate.py`). On planted scenarios: random review finds 34 problem files, rules only 542, rules + links 560, and the Agent Watch plan 377, because it gives 10 of its 25 weekly slots to coverage and random review. Only the plan reviews every outlet (all 102 by week 11)
- [x] Share of each planted scenario found: the shared-phone ring, the spread across agents and the fraud links are found only with the links (0% with rules only). False flags by area, governorate, age band and gender: the careful checks flag 6 of 16,051 harmless files (too few to compare groups), naive rules about 94% in every group. The synthetic data has no group differences, so these tables must be rerun on real data
- [x] Should a model rank the files? Tested: the same number of problems (377 each), but it pushed rare serious ones down (the ring across agents 100% → 0%, fraud-linked files 88% → 0%, proxies 80% → 40%), and its PR-AUC is lower than the points in the first weeks and no better after. Hence decision 8
- [x] Check that every alert shows its reasons and clause: all 780 alerts have a reason, a clause and an Arabic title
- [x] ★ Business value estimate, at an assumed 20 minutes a review: random review needs about 18 reviews per problem found, the plan about 2. Finding the plan's 377 problems would take random review about 2,300 reviewer hours against about 200 (about 1,100 to 3,200 hours saved at 10 to 30 minutes)
- [x] Messy data (11 Dec 2026): `src/agentwatch/clean.py` reads dates, digits and phones written in different ways before any check runs, and a new check flags empty or unreadable customer details. `python -m src.agentwatch.mess` adds everyday slips and gaps to a copy of the data (our assumed rates). On it (17,046 files, 1,199 with a problem, tables in `reports/tables/messy/`): 93.7% of flagged files are problems, 70 harmless files are flagged, random review finds 46 problems and the plan 386 (32%), and 15 agents need review, 14 of them with planted problems
- [x] What does it miss? (11 Dec 2026, `python -m src.agentwatch.unseen --repeat 10`): six problems no check looks for, 30 files each at 12 agents: one address for unrelated customers, files sent minutes apart, invented IDs, an impossible governorate code, identity checks recorded days later, and accounts opened without consent. Chosen before seeing any result. **Almost all are missed:** on average over ten seeds under 1 of the 180 files is flagged (by chance), no agent is marked, and the weekly plan reviews about 2, against about 7 for random review of the same size, because 15 of its 25 slots follow the checks. Hence the random and coverage slots are a weak safety net at this size, and new checks must come from what auditors and fraud cases show
- [ ] Decide which of the six deserve a check **[TODO]**. Four need only data we already have (address, time between files, governorate code, time of the identity check). Invented IDs need the civil registry or Haweya, and missing consent needs a call to the customer or complaints
- [x] Evaluation and fairness report: `notebooks/04_evaluation.ipynb`, figures in `reports/figures/04_*`, tables in `reports/tables/04_*`

## Phase 5: Demo and README

- [x] Arabic website (`src/app/`, `python -m src.app.export` then `python -m src.app.serve`): six screens (overview, agents and agent page, file page with the link graph and the clause texts, weekly audit plan, cases with a second reviewer, the clause 9 quarterly report and the audit trail), labelled as synthetic on every screen. Runs offline
- [x] Recheck after action (8 Dec 2026): each case shows whether the same violation came back in the agent's later files, against similar agents' level (document checks count only files past their deadline); the agent page compares before and after the first action. Recurring violations suggest escalation (clause 7-11). On planted scenarios: 179 of 371 cases recurred, 175 of them at agents with planted problems; 123 went back to normal and closed
- [x] Checks and weights page (8 Dec 2026): what the auditors' decisions say about each check, the model's weight and advice, and a propose-then-approve flow for the points (decision 8 made visible)
- [x] Upload a batch (8 Dec 2026): a CSV or Excel batch in the [batch template](docs/data-template/upload_batch.md) is checked by the platform's own engine (`src/app/analyze.py`) with the bank's files and fraud list; four sample batches (`python -m src.app.samples`). On all four the platform flags every planted problem and no sound or look-alike file
- [x] Redesign (8 Dec 2026): Midnight & Gold, drawn first on a Claude Design canvas
- [x] Redesign (11 Dec 2026): "the audit dossier", a light editorial look (paper and ink, folder tabs, ledger tables, a rubber stamp for risk), with a new front page (the week's finding as a headline, every agent against its peers as one chart) and the front end rewritten (`core.js`, `charts.js`, `screen-*.js`, `app.js`). Same data and features
- [x] Redesign (11 Dec 2026): "Graphite & Gold", replacing the audit dossier after feedback that it looked too basic: a dark graphite theme with gold (and a light theme), a side menu, live search suggestions, an engraved rosette, gauges, sparklines and hover notes on every chart, the top three agents on the agents page and a side column on the link group page. GSAP 3 (motion) and the fonts are kept in `src/app/web/vendor/` and `src/app/web/fonts/` so the demo still runs offline. Same data and features
- [ ] The team goes through every screen, rehearses the demo path and lists fixes **[TODO]**
- [x] ★ README: how to install, generate the data, run the demo and reproduce the results

## Phase 6: Presentation

- [ ] Architecture diagram
- [ ] Update the deck with the real results
- [ ] ★ Rehearsal, with Q&A practice on the expected questions
- [ ] Final check against the judging criteria

## Minimum version if time is short

Rules and links only (no advice from reviews on screen); agent ranking; a comparison with random review; four demo screens (agents, file page, weekly audit list, follow-up). The README and the rehearsal stay in.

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
8. **7 Dec 2026: learning from reviews advises people; it does not rank files.** In the phase 4 test, a model ranking files on its own found no more problems than the agreed points and pushed rare, serious problems down the list, because it had seen few of them. The ranking uses the agreed points; the platform shows the compliance team what the auditors' decisions say about each check, and a person changes the points.
9. **7 Dec 2026: the demo is a custom website, not Streamlit.** A static site (HTML, CSS, JavaScript) with its own design, right-to-left Arabic, Western digits and hand-drawn charts; Python exports the platform's results to it, and it runs offline. Its look (paper and ink, editorial type, a tile map) was chosen from three directions on a Claude Design canvas.
10. **7 Dec 2026: no agent screen.** We built and tried a screen where the agent fills the customer's application with live checks and a code to the customer's phone. The team decided to keep Agent Watch on the bank's side only.
11. **11 Dec 2026: a shared phone weighs 4 points, and ID mismatches count in the agent's rate only.** Messy data showed two weaknesses. With 2 points for a phone shared by unrelated customers, ordinary 3-point slips filled the ranked slots and the plan reviewed 1 of the 32 files of the single-agent rings; with 4 points it reviews all 32, and all 12 of the ring across agents. And three ID typing slips marked a busy agent as "repeated violation": 22 agents needed review, 7 of them without a planted problem; now 15, and 1. The cost on the clean data: files with a service the agent may not offer reviewed 80% → 60%, after-hours files 98% → 94%, and 377 problems found instead of 379. The points stay demo weights to agree with the bank.

## Open questions

- **[TODO]** The professor's date, the judging criteria, and whether fully synthetic data is acceptable. The bank committee is on Mon 14 Dec 2026.
- **[TODO]** Roles.
- The CBE digital identity rules (Book 17, chapter 4) and inclusion limits (Book 10, chapter 3): `cbe.org.eg` blocks automated reading, so a team member should download them.
- What the CBE's agent assessment model (clause 8-1-6) contains, once it is published.
- Legal review of collecting agents' device and location data, and of sharing fraud signals between banks.
