# AI & Data Engineering Learning

Amit's personal learning repository: a **6-month, 1-hour-a-day curriculum** to become interview-ready for **Databricks data engineering** and **AI engineering** roles, with four real-world projects.

> **Start here → [curriculum/README.md](curriculum/README.md)** (how each day works) · **Today's lesson:** [Day 1](curriculum/phase-1-data-engineering/week-01-foundations/day-001-lakehouse-and-databricks.md) · **Full day-by-day plan:** [SYLLABUS.md](curriculum/SYLLABUS.md) · **Where you are:** [PROGRESS.md](PROGRESS.md)
>
> **Read in a browser and track progress:** run `course start` (it builds the site and opens the site at http://127.0.0.1:8765). Every lesson has **Started / Partly done / Completed** buttons with a date and a note, saved to the course database `curriculum/course.db`; [📊 My progress](curriculum/MY-PROGRESS.md) shows everything. You can also just open `html\index.html` (progress is then kept in that browser until you next use the server). After editing any `.md` file, rebuild with `course build`. (First time: `setup_env.bat`.)

## Structure

```
ai_engineering/
├── README.md                 ← you are here
├── ROADMAP.md                ← the 6-month plan on one page
├── PROGRESS.md               ← where you are, plus the weekly log
├── MENTORING_GUIDE.md        ← teaching standard for all lessons and mentoring sessions
│
├── curriculum/               ← ★ THE MAIN PATH: 189 daily lessons (1 hr each)
│   ├── README.md                    how a day works (warm-up → learn → hands-on → interview)
│   ├── SYLLABUS.md                  all 27 weeks, day by day
│   ├── progress.csv                 tick off each day (open in Excel)
│   ├── interview-question-log.md    real interview questions you share, answered and mapped to days
│   ├── phase-1-data-engineering/    weeks 1–14 (week 1 written; later weeks added as you progress)
│   ├── phase-2-ai-engineering/      weeks 15–25 (to be added)
│   └── phase-3-interview-readiness/ weeks 26–27 (to be added)
│
├── 01-data-engineering/      ← reference material used by the lessons
│   ├── interview-prep/              concepts, 80+ questions with detailed answers, SQL, Spark/Delta, scenarios, design, drills
│   ├── databricks-course/           labs, examples, sample data (labs are done in Week 8)
│   ├── tracks/                      the original 30-session tracks (absorbed into the curriculum)
│   └── LEARNING-PLAN.md             the earlier 8-week plan (replaced by the curriculum)
│
├── 02-ai-engineering/        ← reference material for Phase 2
│   ├── llm-engineering/             8-week LLM Engineering course
│   ├── agentic-ai-bootcamp/         LangGraph / LangChain bootcamp
│   └── AI_Engineering_30_Day_Roadmap.xlsx
│
├── ai-fde-forward-deployed-engineer-agentic-ai-architect/
│                             ← 🚀 separate sub-project: AI FDE course plan, resources, progress
│
├── html/                     ← browsable HTML of every page
├── CLAUDE.md                 ← project memory: how all material is written (details: curriculum/AUTHORING_GUIDE.md)
├── tools/build_html.py       ← regenerates html/
└── tools/course_server.py    ← serves html/ and saves session progress to curriculum/course.db
```

## How to study
1. Open the day's lesson (from [SYLLABUS.md](curriculum/SYLLABUS.md) or `html/index.html`).
2. Follow its four blocks: 🔁 warm-up (5 min) → 📖 learn (20) → 🛠️ hands-on (25) → 🎯 interview questions 🟢🟡🔴🧩 (10).
3. Tick the day in [curriculum/progress.csv](curriculum/progress.csv); every Sunday, update [PROGRESS.md](PROGRESS.md).
4. Got a real interview question? Share it in chat, and it goes into the [question log](curriculum/interview-question-log.md) and the right lesson.

## Quick start
Everything runs from **one project virtual environment** (`.venv` in this folder), not your global Python.

```bat
cd I:\Learning\ai_engineering
setup_env.bat              :: once: creates .venv (Python 3.13) and installs requirements.txt
course start               :: build the HTML site and open it with progress tracking
course drills              :: run all SQL drill scripts (no cloud account needed)
:: interactive version: open 01-data-engineering\interview-prep\drills\01_sql_patterns.ipynb in VS Code
course help                :: every command
```
Hands-on work uses **Databricks Free Edition** (set up on Day 1). For local PySpark (Week 3 fallback): `setup_env.bat spark` (needs Java 17+).

## Python environment
| | |
|---|---|
| **Project env** | `.venv` at the repo root, created by `setup_env.bat` from [`requirements.txt`](requirements.txt) (+ [`requirements-spark.txt`](requirements-spark.txt) with `spark`, the AI course packages with `ai`, or `all`). Not committed |
| **Run anything with it** | `course <command>`: `build`, `serve`, `start`, `drills`, `lint`, `test`, `python <file>`, `pip <args>`, `shell` (new terminal with `.venv` activated), `info` |
| **VS Code** | Ctrl+Shift+P → *Python: Select Interpreter* → `.\.venv\Scripts\python.exe`. Notebooks: pick the kernel **Python (ai_engineering)** |
| **Older per-folder envs** | `01-data-engineering\tracks\python\.venv` and `02-ai-engineering\agentic-ai-bootcamp\.venv` are superseded; you can delete them. `02-ai-engineering\llm-engineering` can still use its own `uv` env if you follow that course's own instructions |

API keys belong in `.env` files, which `.gitignore` excludes. Never commit them.

## Credits
- `01-data-engineering/databricks-course/`: from [paiml/databricks-data-engineering](https://github.com/paiml/databricks-data-engineering) by Pragmatic AI Labs, Apache License 2.0 (see its `LICENSE`).
- `02-ai-engineering/llm-engineering/`: Ed Donner's LLM Engineering course materials (see its `LICENSE`).
- Lesson datasets: the wine pricing data from the Databricks course; Olist e-commerce data (Kaggle) for Project 1.
