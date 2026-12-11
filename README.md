# FinYology – Agent Watch

Team project for the **FinYology** fintech competition (ECU – Egyptian Chinese University, Faculty of Computer Science, in partnership with a bank in Egypt).

## Problem statement 7

> A bank trying to serve remote customers but cannot guarantee the quality of KYC done by other agents. So what can we do to ensure quality of KYC done by other agents?

## What we are building

**Agent Watch** is a decision-support platform for a bank's compliance team. Banking agents (post offices, payment outlets, mobile shops) identify customers and take their applications for the bank. Agent Watch checks the files they send, ranks files and agents for review, and explains why. A person always decides.

1. **File checks** – rules tied to the clauses of the CBE circular of 3 November 2026 on banking agents.
2. **Links between files** – shared customer phones, addresses or IDs, and links to accounts confirmed as fraud.
3. **Risk scores** – a file score with reasons, and an agent score compared with similar agents.
4. **Weekly audit plan** – ranked slots, coverage slots and a random share.
5. **Follow-up and reports** – decisions with a second reviewer, a draft quarterly CBE report, and an audit trail.

All demo data is synthetic and labelled as such.

**→ Start with [PLAN.md](PLAN.md)** for the phases, tasks and open questions. The design is in [docs/plan-problem-7.md](docs/plan-problem-7.md), and the working rules are in [CLAUDE.md](CLAUDE.md).

## Setup (Windows, Python 3.12)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m ipykernel install --user --name finyology --display-name "Python 3 (finyology)"
```

## Synthetic data

```powershell
.\.venv\Scripts\python.exe -m src.agentwatch.generate
.\.venv\Scripts\python.exe -m src.agentwatch.check_data
```

The first command writes the synthetic tables to `data/synthetic/` in about five seconds: 72 agents, 102 outlets and 16,886 customer files from January to June 2027, plus their verifications, documents, complaints and confirmed-fraud accounts. The same seed always gives the same data (`--seed` changes it). The second command checks the data against the template and checks that each planted problem and harmless look-alike is where it should be.

The tables follow the [data dictionary](docs/data-dictionary.md), so a bank can fill the [empty templates](docs/data-template/) and run the same code. `data/synthetic/truth/files.csv` records which files hold planted problems; a bank would never have it, and it is used only for testing. After changing `src/agentwatch/schema.py`, run `python -m src.agentwatch.schema` to rewrite the dictionary and templates.

### The same data with everyday mess

```powershell
.\.venv\Scripts\python.exe -m src.agentwatch.mess
.\.venv\Scripts\python.exe -m src.agentwatch.evaluate --data data/synthetic_messy --out reports/tables/messy
```

The first command copies the clean data to `data/synthetic_messy/` and adds typing slips, empty fields, files sent twice, returning customers with a new phone, documents that arrived but were not logged, and dates, digits and phones written in different ways. The rates are assumptions, set at the top of `src/agentwatch/mess.py`. `score`, `audit` and `evaluate` accept it with `--data`. The website still uses the clean data.

`.\.venv\Scripts\python.exe -m unittest discover tests` checks that messy but harmless writing does not change the flags (it needs the synthetic data and the sample batches).

### Problems the checks were not designed for

```powershell
.\.venv\Scripts\python.exe -m src.agentwatch.unseen --repeat 10
```

Plants six problems no check looks for in a copy of the messy data (`data/synthetic_unseen/`, so run `mess` first), and writes what was flagged and reviewed to `reports/tables/unseen/`. It takes a few minutes. It shows what Agent Watch misses: almost all of them.

## File checks and scores

```powershell
.\.venv\Scripts\python.exe -m src.agentwatch.score
```

Runs every file check and link on the data in `data/synthetic/` and writes three tables to `data/processed/`: `file_alerts.csv` (one row per file and failed check, with its clause, points and reason), `file_scores.csv` (one row per file, highest score first) and `link_groups.csv` (files joined across families). `notebooks/02_files.ipynb` tests them against the planted scenarios.

## Agent scores and the weekly audit plan

```powershell
.\.venv\Scripts\python.exe -m src.agentwatch.audit plan --week 2027-03-06
.\.venv\Scripts\python.exe -m src.agentwatch.audit simulate
```

The first command prints one week's audit plan: 25 files, 15 ranked by evidence, 5 from outlets nobody has reviewed for four weeks, and 5 at random. `--week` is the last day of the week, and the plan uses only what the bank knew by then. The second command runs the plan for every week from January to June 2027 with **simulated auditors**, then shows what their decisions say about each check (advice for the compliance team; the points stay as agreed until a person changes them). It writes `simulated_reviews.csv`, `weekly_results.csv` and `check_advice.csv` to `data/processed/` in about twenty seconds. `notebooks/03_agents.ipynb` shows the agent scores (each agent compared with similar agents) and tests both against the planted scenarios.

## Evaluation

```powershell
.\.venv\Scripts\python.exe -m src.agentwatch.evaluate
```

Compares four ways of choosing 25 files a week for review (random review, rules only, rules + links, and the Agent Watch plan) on the planted scenarios, and writes the summary tables to `reports/tables/` in about twenty seconds. `notebooks/04_evaluation.ipynb` adds the fairness tables (harmless files flagged by area, governorate, age band and gender), the test of letting a model rank the files, the check that every alert has its reason and clause, and the business value estimate. All results are on planted scenarios in synthetic data, with simulated auditors.

## Demo website (Arabic)

```powershell
.\.venv\Scripts\python.exe -m src.app.export
.\.venv\Scripts\python.exe -m src.app.samples
.\.venv\Scripts\python.exe -m src.app.serve
```

The second command writes the four sample batches for the upload screen (`data/samples/`, with Excel copies and an answer key). The first command turns the platform's results (checks, links, agent scores, the weekly plans, the simulated reviews and the clause texts) into `src/app/web/data/data.js`, in about fifteen seconds. The synthetic data, the sample batches and this file are committed, so the site runs straight after cloning; rerun the commands only after changing the code. The second command serves the site on this computer only and opens http://127.0.0.1:8765. Nothing comes from the internet: the fonts, the animation library and the data are in the folder, so the demo runs offline on the day.

Eight screens, each labelled as a synthetic demonstration:

| Screen | What it shows |
|---|---|
| Upload a batch | Upload a CSV or Excel batch of agents' files in the [batch template](docs/data-template/upload_batch.md). The local server runs the platform's own checks on it, with the bank's existing files and fraud list, and shows in seconds how many files need review, what the checks found, every flagged file with its clause, the agents involved and links to the bank's files; each file opens on its own page. Four sample batches are one click away: all sound, mixed, combined, and problems only |
| Overview | The week's finding as a headline, the weekly plan in one line, the key figures, alerts and confirmed problems by week, every agent as one dot against its peers, the severity of flagged files, a tile map of governorates, the evaluation results and the link groups |
| Agents and agent page | The three agents furthest above their peers, then every agent against similar agents (estimate, 90% range, peers' rate), with its months, checks, outlets and cases |
| File page and link group | Why the file was flagged, each reason with its clause (click a clause for the circular's own text), the required documents against the 30-working-day deadline, and the link graph; a link group's page shows what joins its files and which were later confirmed as fraud |
| Weekly audit plan | The 25 slots of any week (ranked, coverage, random), with the simulated auditors' decisions; downloadable as CSV |
| Cases | Follow-up from review to action; an escalation closes only with a second reviewer. Each case shows its recheck: after the action, did the same violation come back above similar agents' level? If it did, the platform suggests escalation (clause 7-11) |
| Checks and weights | Every check with its clause and points, how often the (simulated) auditors confirmed it, the learning model's weight and advice, and a proposal flow: the compliance team proposes a change, its head approves it. Also the phase 4 test of why the model does not rank files on its own |
| Quarterly report and audit trail | A draft of the clause 9 report for each quarter, item by item, and every action of the platform and the reviewers |

Decisions taken in the demo (opening or closing a case, approving as second reviewer, proposing or approving points) are kept in the browser only; the link at the bottom of the side menu resets them.

The design is "Graphite & Gold": graphite surfaces with gold for what matters, a side menu with the current review week, a search box that suggests pages, agents, files, cases and link groups as you type (press `/` to reach it), and a light theme (the sun and moon button; the choice is remembered). The engraved rosette is drawn in the page, like the guilloché on a banknote or a certificate. Every chart mark shows its numbers on hover, and the chart colours were checked for colour-blind readers. The quarterly report keeps a light paper look and prints without the side menu. Motion uses GSAP (`src/app/web/vendor/gsap/`, free under its standard licence); the fonts are Noto Kufi Arabic, IBM Plex Sans Arabic and IBM Plex Mono, all under the SIL Open Font License in `src/app/web/fonts/`. Everything is in the folder, so it runs offline, and there is no build step.

**English version:** the EN button in the top bar (or `?lang=en` in the address) shows the whole site in English, left to right; the choice is remembered. The screens are written once, in Arabic: `i18n.js` translates the data and each screen with the phrases in `i18n-en.js`. After changing a screen, open it in English and check `AW_I18N.missing` in the browser console. Clause texts in English are our own unofficial translation, and the official Arabic text is one click away.

The code in `src/app/web/js/`: `core.js` (data lookups, Arabic formatting, shared components, the session store, page motion), `charts.js` (hand-drawn SVG charts), one `screen-*.js` file per group of screens, and `app.js` (masthead, router, clause drawer, search and actions).

## Reproducing the results

Run the commands above in order: generate the data, check it, score the files, simulate the audit plan, evaluate, export and serve. The notebooks in `notebooks/` rebuild every figure and table in `reports/` (Kernel → Restart and run all). Everything uses seed 42, so the numbers match the ones in PLAN.md.

## Repository layout

| Folder | What |
|---|---|
| `src/` | Project code (`src/config.py` holds the paths and the random seed) |
| `notebooks/` | Data exploration and evaluation notebooks |
| `data/` | Synthetic demonstration data, check outputs and sample batches (committed; `data/raw` and `data/synthetic_messy` are ignored) |
| `models/` | Model files (git-ignored) |
| `reports/` | Tables and figures for the presentation |
| `docs/` | Design, research checks, presentation |
