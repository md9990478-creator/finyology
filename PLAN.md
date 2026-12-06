# FinYology – Project Plan: Agent Watch (problem statement 7)

This file tracks the work: the phases, the tasks in each, the decisions made and the open questions. Start here. The design (what the platform does, the data, how we test it) is in [docs/plan-problem-7.md](docs/plan-problem-7.md), and the working rules are in [CLAUDE.md](CLAUDE.md).

> **Switch of problem statement.** Until 6 December 2026 the team worked on problem statement 1 (loans for clients with no credit history). On 6 December 2026 the team leader chose problem statement 7. The old plan is archived in [docs/archive/PLAN-problem-1.md](docs/archive/PLAN-problem-1.md); its code and notebooks stay in the repository.

**Shared material:**

- Project explainer for new members: [Agent Watch: the full project explained](https://claude.ai/artifact/KcSanHGeAbB6miwwYjVXx6)
- Presentation for the professor: [Agent Watch: Problem 7 presentation](https://claude.ai/artifact/UwP3iWGpoqLFq5McJUTD2x), with a PowerPoint backup in [docs/presentation/](docs/presentation/)
- Research and source checks: [docs/research/](docs/research/)

## Status

| Phase | What | Status |
|---|---|---|
| 0 | Scope | In progress: roles, problem wording, deadlines and judging criteria still open |
| 1 | Data | Not started |
| 2 | File level | Not started |
| 3 | Agent level | Not started |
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

- [ ] Decide the synthetic national ID format: realistic 14-digit numbers never shown in full, or tokens with the same fields
- [ ] Design the data template the bank would fill: one table each for agents, outlets, customer files, verification results, documents, complaints, confirmed-fraud accounts and audit decisions
- [ ] ★ Write the data dictionary: every column's name, type, meaning and allowed values
- [ ] Build the synthetic data generator (fixed seed): 60-80 agents, 15,000-20,000 files over six months, planted scenarios and harmless look-alikes, each labelled
- [ ] Check the BAF dataset's licence, columns and size, then download it if approved
- [ ] Notebook `notebooks/agent_watch/01_data`: explore the synthetic data and BAF

## Phase 2: File level

- [ ] File checks: rules tied to circular clauses, using the rules for each file's product and date
- [ ] Links between files: customer phone, address and ID, plus the confirmed-fraud list; household links shown separately
- [ ] File risk score trained on BAF, with reasons
- [ ] Notebook `notebooks/agent_watch/02_files`

## Phase 3: Agent level

- [ ] Agent score compared with similar agents, showing the number of files behind it and its uncertainty
- [ ] Weekly audit plan: ranked slots, coverage slots and a random share
- [ ] Notebook `notebooks/agent_watch/03_agents`

## Phase 4: Evaluation

- [ ] Same review budget, three methods: random review, rules only, rules plus links
- [ ] Share of each planted scenario found, and false flags on harmless look-alikes by urban or rural area and governorate
- [ ] BAF file score: PR-AUC, recall at a fixed review rate, fairness by age and income
- [ ] Check that every alert shows its reasons and clause
- [ ] ★ Business value estimate: reviewer time saved per file, labelled as an estimate
- [ ] Evaluation and fairness report (notebook `notebooks/agent_watch/04_evaluation` and `reports/agent_watch/`)

## Phase 5: Demo and README

- [ ] Arabic website with the eight screens (four if time is short), "Synthetic demonstration" on every screen
- [ ] ★ README: how to install, generate the data, run the demo and reproduce the results

## Phase 6: Presentation

- [ ] Architecture diagram
- [ ] Update the deck with the real results
- [ ] ★ Rehearsal, with Q&A practice on the expected questions
- [ ] Final check against the judging criteria

## Minimum version if time is short

Synthetic data only (no BAF); rules and links only (no file model); agent ranking; a comparison with random review; four demo screens (agents, file page, weekly audit list, follow-up). The README and the rehearsal stay in.

## Roles

| Role | Owns | Person |
|---|---|---|
| Rules and sources | File checks, each tied to a circular clause; keeping every fact sourced | **[TODO]** |
| Data and evaluation | Data template and dictionary, synthetic data, planted scenarios, tests | **[TODO]** |
| Links and ranking | Links between files, risk scores, weekly audit plan | **[TODO]** |
| Website and case history | Demo screens, follow-up, quarterly report draft, audit trail, README | **[TODO]** |

Team: Mohamed Soliman (team leader), Loay Ayman, Ahmed Mamdouh, Abdelrahman Hossam, Shady Wael.

## Decisions

1. **6 Dec 2026: problem statement 7.** The team leader judged problem 1 too common in Egypt. Problem 7 has a direct regulatory basis: the CBE circular of 3 Nov 2026 makes banks fully responsible for their agents (clause 7-8).
2. **Data:** synthetic data built by us, plus the public BAF dataset if its licence allows. The bank adds its real data later through the data template.
3. **People decide:** the platform ranks, explains and recommends a review. It never blocks a customer or stops an agent, and any action against an agent needs a second reviewer.
4. **Compare like with like:** agents are compared only with similar agents, so rural and busy outlets are not flagged unfairly.
5. **SaGuard (a team member's idea):** the confirmed-fraud check is part of the platform; sharing signals across banks is a future slide only, not in the demo.

## Open questions

- **[TODO]** Deadlines, judging criteria, and whether fully synthetic data is acceptable.
- **[TODO]** Roles.
- The BAF licence, columns and size.
- The CBE digital identity rules (Book 17, chapter 4) and inclusion limits (Book 10, chapter 3): `cbe.org.eg` blocks automated reading, so a team member should download them.
- What the CBE's agent assessment model (clause 8-1-6) contains, once it is published.
- Legal review of collecting agents' device and location data, and of sharing fraud signals between banks.
