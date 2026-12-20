# AI & Data Engineering Learning

Amit's personal learning repository. It's organised in two phases: **data engineering first** (Databricks, Spark, pipelines, interview readiness), then **AI engineering** (LLMs, RAG, agents), built on top of it.

> **Start here:** [`ROADMAP.md`](ROADMAP.md) shows what to do each week. [`PROGRESS.md`](PROGRESS.md) shows where you are.
>
> **Read in a browser:** open `html\index.html`. Every Markdown page has an HTML version with a sidebar, search filter, highlighted code and diagrams. After editing any `.md` file, rebuild with `pip install markdown` then `python tools/build_html.py`.

## Structure

```
ai_engineering/
├── README.md                 ← you are here
├── ROADMAP.md                ← master plan: phases, weeks, which track session goes with which week
├── PROGRESS.md               ← one dashboard linking every progress file
├── MENTORING_GUIDE.md        ← one teaching standard for all tracks
├── html/                     ← browsable HTML version of every page (open html/index.html)
├── tools/build_html.py       ← regenerates html/ from the .md files
│
├── 01-data-engineering/
│   ├── LEARNING-PLAN.md      ← detailed 8-week plan (course + interview prep)
│   ├── databricks-course/    ← labs, examples, sample data (Data Engineering with Databricks)
│   ├── interview-prep/       ← concepts explained, 80+ questions with detailed answers, SQL, Spark/Delta, scenarios, design, drills
│   └── tracks/               ← 30-session mentored tracks (30 min/day)
│       ├── python/                  Python for data engineers
│       ├── pyspark-databricks/      PySpark & Databricks internals
│       └── architecture/            Data architecture & system design
│
└── 02-ai-engineering/
    ├── llm-engineering/      ← 8-week LLM Engineering course (weeks 1–8)
    ├── agentic-ai-bootcamp/  ← LangGraph / LangChain bootcamp (started: Pydantic)
    └── AI_Engineering_30_Day_Roadmap.xlsx  ← 30-day build plan (API → RAG → tools → agents)
```

## How the pieces fit
| Piece | What it's for | Daily time |
|---|---|---|
| `01-data-engineering/LEARNING-PLAN.md` | The main 8-week path: build pipelines (weeks 1–4), then get interview-ready (weeks 5–8) | 45–60 min |
| `01-data-engineering/tracks/*` | Mentored 30-minute sessions that go deeper on Python, Spark and architecture. `ROADMAP.md` says which sessions go with which week | 30 min, ~5×/week |
| `01-data-engineering/interview-prep/` | Self-study reference and runnable drills, used from week 1 | inside the plan |
| `02-ai-engineering/` | Phase 2, after the data engineering plan | later |

## Quick start
```powershell
cd I:\Learning\ai_engineering
pip install "duckdb>=1.4"
python 01-data-engineering\interview-prep\drills\01_sql_patterns.py   # SQL drill, no cloud account needed
```
To start a mentored session, tell Claude: *"Start Python track Day 1 – I have 30 minutes"* (or PySpark / Architecture), and share the track's `PROGRESS.md` afterwards.

## Python environments
Virtual environments (`.venv`) are local only and aren't committed. They moved with their folders during the reorganisation:
- `01-data-engineering\tracks\python\.venv`: `.venv\Scripts\python.exe` still works. If `pip` or activation misbehaves, recreate it: `python -m venv .venv` then `.venv\Scripts\python -m pip install -r requirements.txt` (if present).
- `02-ai-engineering\llm-engineering\.venv`: if it errors, recreate it with `uv sync` from that folder (see the course README).
- `02-ai-engineering\agentic-ai-bootcamp\.venv`: recreate with `python -m venv .venv` and `pip install -r requirements.txt`.

API keys belong in `.env` files, which `.gitignore` excludes. Never commit them.

## Credits
- `01-data-engineering/databricks-course/`: from [paiml/databricks-data-engineering](https://github.com/paiml/databricks-data-engineering) by Pragmatic AI Labs, Apache License 2.0 (see its `LICENSE`). Interview-prep material and the learning plan were added on top.
- `02-ai-engineering/llm-engineering/`: Ed Donner's LLM Engineering course materials (see its `LICENSE`).
