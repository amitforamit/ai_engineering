# Master Roadmap

Two phases, one after the other. Phase 1 makes you a job-ready data engineer. Phase 2 adds AI engineering on top, and its projects reuse the data skills.

**Daily budget:** 45–60 minutes on the main plan, plus an optional 30-minute track session (about 5 a week). If time is short, keep the main plan and skip the track session. Slipping a week is fine; skipping checkpoints isn't.

---

## Phase 1: Data engineering (12 weeks)

Main plan: [`01-data-engineering/LEARNING-PLAN.md`](01-data-engineering/LEARNING-PLAN.md) (weeks 0–8).
Track sessions: [`python`](01-data-engineering/tracks/python/ROADMAP.md) · [`pyspark-databricks`](01-data-engineering/tracks/pyspark-databricks/ROADMAP.md) · [`architecture`](01-data-engineering/tracks/architecture/ROADMAP.md)

| Week | Main plan focus | Track sessions that week | Why they pair |
|---|---|---|---|
| 0 | Setup: Free Edition, volumes, DuckDB, first drill | Python 1–3 | Objects, data structures, hashing: the basics behind dedupe |
| 1 | Lakeflow basics, expectations, streaming (Labs 1–3) | Python 4–7 | Functions, generators, grouping; checkpoint on day 7 |
| 2 | Medallion architecture, Delta (Labs 4–5) | Python 8–11 | Exceptions, files, CSV/JSON, **timezones and Decimal** |
| 3 | CDC and SCD2 end to end (Lab 6) | Python 12–14 | Typed records, environments; robust-ingestion checkpoint |
| 4 | Course capstone | PySpark 1–7 | DataFrames, schemas, joins, windows, dedupe; checkpoint |
| 5 | **SQL + Spark internals** | PySpark 8–14 | Stages, shuffles, Spark UI, join strategies, skew, AQE, caching |
| 6 | **Reliability + modelling + portfolio v0.1** | PySpark 15–21 | Delta transactions, MERGE and idempotency, schema evolution, Auto Loader, streaming |
| 7 | **Operations, Azure, scenarios + portfolio v0.2** | Architecture 1–7 | Requirements, capacity, batch vs streaming, layers, modelling, layout |
| 8 | **Design, behavioral, mocks + portfolio v0.3** | Architecture 8–14 | CDC, idempotency, late data, orchestration, contracts, quality |
| 9–10 | Consolidation: weak topics from `interview-prep/progress-tracker.csv`; start applying | Architecture 15–30 | Performance, serving, security, DR, cost, CI/CD, two full designs, mock |
| 11–12 | Databricks Data Engineer Associate exam prep; interviews | PySpark 22–30, Python 15–30 | Streaming state, Unity Catalog, jobs; Python concurrency, retries, testing, mocks |

**Phase 1 exit criteria:** the "Ready-for-interviews checklist" in `LEARNING-PLAN.md` is complete; the portfolio project is public; all three tracks have passed their mock-interview session; every tracker topic is at confidence 4 or higher.

---

## Phase 2: AI engineering (about 10 weeks)

| Weeks | Source | Focus | Data engineering tie-in |
|---|---|---|---|
| 13–14 | `02-ai-engineering/AI_Engineering_30_Day_Roadmap.xlsx` days 1–7 + `llm-engineering/week1–2` | LLM APIs, prompting, structured JSON output, Pydantic validation and retries | Pydantic models are data contracts |
| 15–16 | xlsx days 8–14 + `llm-engineering/week3–5` | Embeddings, chunking, vector search, RAG, metadata filters, "I don't know" rule | A document pipeline is an ingestion pipeline (see `interview-prep/06` design 5) |
| 17–18 | xlsx days 15–21 + `agentic-ai-bootcamp` | Tools, input validation, text-to-SQL, blocking destructive SQL, SQL assistant | Query your own gold tables safely |
| 19–20 | xlsx days 22–28 + `llm-engineering/week6–8` | Agent loop (think → act → observe), planning, memory, failure handling, **incident agent** | Portfolio v0.4: an agent that diagnoses data-quality failures |
| 21 | xlsx days 29–30 | READMEs, demo, resume bullets | Combine both portfolios into one story |

The xlsx has a link to a video for each day; open it in Excel for the links.

---

## Weekly rhythm
- **Monday:** read the week's section in the main plan; set the track sessions for the week.
- **Weekdays:** main plan work (Learn → Do → Explain → Track), plus one track session.
- **Saturday:** longer build (labs, portfolio project).
- **Sunday:** review: update [`PROGRESS.md`](PROGRESS.md), the tracker CSV, and each track's `PROGRESS.md`; redo one weak question.
