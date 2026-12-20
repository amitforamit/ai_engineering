# Learning Plan v2: Data Engineering with Databricks + Interview Prep

> **⚠️ Replaced:** this 8-week plan has been superseded by the 6-month daily curriculum in [`../curriculum/`](../curriculum/README.md) ([syllabus](../curriculum/SYLLABUS.md)). It's kept for reference only.


Repo: `I:\Learning\ai_engineering` (GitHub: amitforamit/ai_engineering). This plan lives in `01-data-engineering/`.
Folders used below: `databricks-course/` (labs, examples, data), `interview-prep/`, and the 30-session tracks in `tracks/`. Overall map: `../ROADMAP.md`.

**Goal:** be able to *build* production pipelines (weeks 1–4, the course) **and** pass data engineering interviews at the 25–35 LPA level (weeks 5–8: SQL, Spark internals, reliability, design, behavioral, and a portfolio project).
**Pace:** 45–60 minutes on weekdays, 2–3 hours on weekends. Track everything in `interview-prep/progress-tracker.csv`.

---

## Before you start: the repo is a bit out of date
1. **Community Edition is retired** (1 Jan 2026). Use **Databricks Free Edition**.
2. **DLT is now "Lakeflow Spark Declarative Pipelines"**: UI path is Jobs & Pipelines → Create → ETL pipeline. `import dlt` still works.
3. **`wine-ratings.csv` is missing.** Use `databricks-course/data/wine-prices.csv` instead (same columns plus price).
4. **Paths:** create volumes `raw` and `streaming` under `workspace.default`, and the example paths will work.
More name changes: `interview-prep/08-platform-map.md`.

## The daily loop (from week 1)
**Learn** (read) → **Do** (lab or drill) → **Explain** (answer 2 questions from `02-question-bank.md` out loud) → **Track** (update the CSV).
Also: one SQL problem a day from week 1 onwards (LeetCode SQL 50 / DataLemur). SQL is the most-tested skill.

---

## Phase 1: Build (the course)

### Week 0: Setup
> **Your material:** full map in `interview-prep/09-my-resources.md`. The three 30-session tracks in `tracks/` pair with these weeks (see `../ROADMAP.md`).

- [ ] Free Edition account; volumes `raw` and `streaming`; upload `databricks-course/data/wine-prices.csv`
- [ ] `pip install "duckdb>=1.4"` on your laptop and run `interview-prep/drills/01_sql_patterns.py` (from `01-data-engineering/`)
- [ ] Skim `interview-prep/README.md` (the topic map)

### Week 1: Pipeline fundamentals
> **Your material:** `Databricks-Certified-Data-Engineer-Associate\3- Incremental Data Processing\` (Auto Loader) and `\4- Production Pipelines\`; `GreatEx\` to compare with expectations.

| Day | Do | Then explain |
|---|---|---|
| 1–2 | Lab 1: first pipeline from the SQL file, then modify it | Q: Why declarative pipelines vs plain Spark jobs? |
| 3–4 | Lab 2: expectations (warn / drop / fail) + `drills/05_data_quality.py` | 02 §I1, I2 |
| 5–6 | Lab 3: streaming with `2024-01-15.csv`, then `2024-01-16.csv` | 02 §C7, G1 |

### Week 2: Medallion architecture
> **Your material:** `databricks-masterclass\delta_lake\` notebooks 00–09 (03 Schema Evolution, 07 OPTIMIZE VACUUM, 09 Liquid Clustering); cert PDFs 10, 13, 14.

| Day | Do | Then explain |
|---|---|---|
| 1–2 | Lab 4: Bronze from `wine-prices.csv` | Why is Bronze untransformed? |
| 3–4 | Lab 5: Silver cleaning | 02 §I3 |
| 5–6 | Lab 5: Gold + `OPTIMIZE`, liquid clustering (`04` §6, §10) | 02 §F1, F2 |

### Week 3: End-to-end with CDC
> **Your material:** `azure-databricks-spark-core-for-data-engineers\` formula1 incremental-load project; `complete-dbt-bootcamp-zero-to-hero\airbnb\snapshots\` (SCD2 in dbt).

| Day | Do | Then explain |
|---|---|---|
| 1–2 | Lab 6 setup + deploy the 3-file pipeline | 02 §C1 (start your "end-to-end" story) |
| 3–4 | `apply_changes` SCD1 vs SCD2, then `drills/03_scd2.py` | 02 §D1, D2 |
| 5 | Break it: bad price file → `expect_or_fail` | 05 §3 |

### Week 4: Course capstone
> **Your material:** `databricks-masterclass\projects\databricks-e2e-project\` as a template for structure and diagrams.

`databricks-course/docs/capstone-project.md`. Suggested dataset: WhatsApp message/delivery logs (see `06` design 6).

---

## Phase 2: Interview readiness

### Week 5: SQL + Spark internals
> **Your material:** `Spark-Programming-In-Python-master\` folders 15–20 (windowing, ranking, joins, shuffle join, bucket join), one a day; `tracks/pyspark-databricks/`; Snowflake masterclass sections 22 and 24 for SQL.

- Daily: 2 SQL problems; rework `03-sql-patterns.md` until you can name the pattern within 30 seconds
- [ ] `drills/01_sql_patterns.py`, including the YOUR TURN tasks
- [ ] `04-spark-delta-performance.md` §1–5: stages, joins, skew, AQE, partitions
- [ ] In Databricks: `EXPLAIN` a join, find the broadcast vs sort-merge choice, check the Spark UI
- [ ] Read `01-concepts-cheatsheet.md` once a day
- **Checkpoint:** answer 02 §A and §E aloud with no notes

### Week 6: Reliability + modelling + portfolio v0.1
> **Your material:** start the portfolio from `complete-dbt-bootcamp-zero-to-hero\dbt_dagster_project\` (same dbt + Dagster stack) and copy the `airbnb\models` layout; streaming in `pyspark-josePortila\...\Spark Streaming\`.

- [ ] `drills/02_idempotency.py` (the "revenue +40%" question) and `drills/04_late_data.py`
- [ ] 02 §C, §D, §G, §H
- [ ] Portfolio project v0.1 (`projects/portfolio-project.md`): dlt → DuckDB → dbt, plus a reconciliation script
- **Checkpoint:** explain full vs incremental vs idempotent, and watermark vs lookback vs bitemporal, without notes

### Week 7: Operations, Azure, scenarios + portfolio v0.2
> **Your material:** `airflow\airflow-materials\` sections 2–9; Kafka CLI and consumer groups in `Apache-Kafka-Series-LearnApacheKafkaforBeginnersv3\`; `Azure\synechron training\adf sep 2024\`; cert `5- Data Governance\`; Snowflake Streams, Tasks and masking for platform comparison.

- [ ] 02 §J (orchestration), §K (Azure), §L (governance); `08-platform-map.md` Azure section
- [ ] `05-scenarios.md`: one scenario a day, recorded, using Contain → Diagnose → Fix → Prevent → Communicate
- [ ] Portfolio v0.2: daily partitions, rerun proof, injected incidents
- Optional weekend: rebuild Lab 4 with ADF + ADLS on Azure's free tier
- **Checkpoint:** do 3 scenarios cold in 3 minutes each

### Week 8: Design, behavioral, mocks + portfolio v0.3
> **Your material:** `tracks/architecture/` (INTERVIEW_FRAMEWORK.md and design exercises). After week 8, sit the Associate exam using `Databricks-Certified-Data-Engineer-Associate\`.

- [ ] `06-system-design.md`: 3 designs on a whiteboard (35 minutes each)
- [ ] `07-behavioral.md`: write your 6 STAR stories (use Dev Hero client work for the stakeholder and expectation stories)
- [ ] Portfolio v0.3: port to a Lakeflow pipeline on Free Edition; publish the repo and a LinkedIn post
- [ ] 2 full mock interviews: SQL (30 min) + concepts (30 min) + design (40 min) + behavioral (20 min). Use a friend, a peer platform, or ask Claude to run a mock
- **Checkpoint:** everything in the tracker at confidence 4 or above

---

## Ready-for-interviews checklist
- [ ] Write top-N, dedupe, anti-join and gaps-and-islands SQL from scratch in under 10 minutes
- [ ] Explain shuffles, broadcast joins, skew and AQE using a Spark UI screenshot
- [ ] Explain Delta vs Parquet, liquid clustering, OPTIMIZE and MERGE performance
- [ ] Defend idempotency, late-data and schema-evolution choices with a concrete example
- [ ] Present the portfolio project end to end in 5 minutes, with the reconciliation finding
- [ ] Have 6 STAR stories with numbers
- [ ] Draw one real-time and one batch design in under 40 minutes

## Where to go next
Databricks Certified Data Engineer Associate (it maps closely to weeks 1–6) → Lakeflow Jobs, Unity Catalog, Asset Bundles (CI/CD for pipelines).
