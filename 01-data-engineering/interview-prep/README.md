# Interview Prep Track

This folder adds a full interview-preparation track to the Databricks course. The course labs teach you to *build* pipelines. This track checks that you can *explain* them under interview pressure, and fills in the topics the labs don't cover.

It was put together from about 15 recent interview-question posts (Microsoft, NTT DATA, Azure DE roles, and roles at 31–35 LPA) and several senior engineers' write-ups. Each topic below is tagged with how often it came up.

## How to use it

1. **Learn**: read the concept guide for a topic (`01`, `04`).
2. **Do**: run the matching drill in `drills/` on your laptop (DuckDB, no cloud account needed).
3. **Explain**: answer the matching questions in `02-question-bank.md` out loud in under 2 minutes, then compare with the model answer.
4. **Track**: tick the topic in `progress-tracker.csv`.

## Files

| File | What it's for |
|---|---|
| [`01-concepts-cheatsheet.md`](01-concepts-cheatsheet.md) | "Data engineering in one page": problem → fix pairs, grouped by area, each with a one-line *why* |
| [`02-question-bank.md`](02-question-bank.md) | 80+ real interview questions grouped by topic and tagged by frequency, with concise model answers |
| [`03-sql-patterns.md`](03-sql-patterns.md) | The 12 SQL patterns behind almost every SQL round, with runnable examples |
| [`04-spark-delta-performance.md`](04-spark-delta-performance.md) | Spark internals, joins, skew, AQE, and Delta file layout (liquid clustering, file pruning, OPTIMIZE) |
| [`05-scenarios.md`](05-scenarios.md) | Debugging and incident scenarios ("revenue jumped 40% after a rerun"), each with an answer framework |
| [`06-system-design.md`](06-system-design.md) | A 6-step framework and 5 worked designs (real-time transactions, lake vs warehouse, multi-cloud...) |
| [`07-behavioral.md`](07-behavioral.md) | STAR templates for the managerial round, plus how to turn your own project into stories |
| [`08-platform-map.md`](08-platform-map.md) | Databricks ↔ AWS ↔ Azure ↔ GCP ↔ Snowflake equivalents, plus a name-change cheat sheet |
| [`09-my-resources.md`](09-my-resources.md) | Your own course folders in `I:\Learning`, matched to each week and topic |
| [`drills/`](drills/) | Runnable Python + DuckDB drills: SQL patterns, idempotency, SCD2, late data, data-quality checks |
| [`projects/portfolio-project.md`](projects/portfolio-project.md) | Spec for an end-to-end portfolio project (Olist e-commerce data: dlt → DuckDB → dbt → Dagster) |
| [`progress-tracker.csv`](progress-tracker.csv) | Topic checklist with a confidence score; open it in Excel |

## Topic map: what interviewers ask vs where you learn it

| Topic | Asked in | Learn it in |
|---|---|---|
| SQL window functions, top-N, duplicates | ●●●●● | `03`, `drills/01_sql_patterns.py` |
| Spark optimization, skew, joins | ●●●●● | `04` |
| SCD Type 1 / 2 | ●●●●● | Lab 6, `drills/03_scd2.py` |
| Late-arriving data | ●●●●○ | Lab 3, `01`, `drills/04_late_data.py` |
| Idempotency, duplicates, reruns | ●●●●○ | `05`, `drills/02_idempotency.py` |
| Schema evolution | ●●●●○ | Lab 3, `02` §Schema |
| Data quality frameworks | ●●●●○ | Lab 2, `drills/05_data_quality.py` |
| Medallion (Bronze/Silver/Gold) | ●●●○○ | Labs 4–5 |
| Data modelling (star schema, facts) | ●●●○○ | `02` §Modelling |
| Partitioning vs bucketing vs clustering | ●●●○○ | `04` |
| Delta Lake vs Parquet | ●●●○○ | `04` |
| Streaming (watermarks, windows, Kafka) | ●●●○○ | Lab 3, `02` §Streaming |
| Orchestration and monitoring | ●●●○○ | `02` §Orchestration, project |
| Azure (ADF, ADLS Gen2) | ●●○○○ | `02` §Azure, `08` |
| Security / PII / row-level access | ●●○○○ | `02` §Governance |
| System design | ●●●○○ | `06` |
| Behavioral | ●●●●● | `07` |

## Prepare for these, not "guides"

Many of these posts end with "Get the complete guide here". That's usually a lead magnet. The questions themselves are the useful part, and they're all in this folder.
