# Interview Prep Track

This folder adds a full interview-preparation track to the Databricks course. The [course labs](../databricks-course/labs/) teach you to *build* pipelines. This track checks that you can *explain* them under interview pressure, and fills in the topics the labs don't cover.

It was put together from about 15 recent interview-question posts (Microsoft, NTT DATA, Azure DE roles, and roles at 31–35 LPA) and several senior engineers' write-ups. **Every concept has an explanation and a worked example, and every question has a detailed answer.** SQL examples show real outputs from running each query.

> **Prefer reading in a browser?** Every page here also exists as HTML: open `I:\Learning\ai_engineering\html\index.html`.

## How to use it

1. **Learn:** read the concept guide for a topic ([01](01-concepts-cheatsheet.md), [03](03-sql-patterns.md), [04](04-spark-delta-performance.md)).
2. **Do:** run the matching drill in [`drills/`](drills/README.md) on your laptop (DuckDB, no cloud account needed).
3. **Explain:** answer the matching questions from the [question bank](02-question-bank.md) aloud in under 2 minutes, then compare with the detailed answer.
4. **Track:** update the topic in [`progress-tracker.csv`](progress-tracker.csv).

## Files

| File | What's inside |
|---|---|
| [`01-concepts-cheatsheet.md`](01-concepts-cheatsheet.md) | 13 areas of data engineering: a summary table per area for revision, then each concept explained with an example (code, tables, diagrams) |
| [`02-question-bank.md`](02-question-bank.md) | Index of 80+ real interview questions, tagged by frequency |
| [`questions/`](questions/) | Detailed answers, one file per topic (A–O): short answer, explanation, example, follow-ups |
| [`03-sql-patterns.md`](03-sql-patterns.md) | The 12 SQL patterns, each with sample tables, query, **real output** and a row-by-row walkthrough |
| [`04-spark-delta-performance.md`](04-spark-delta-performance.md) | How Spark executes jobs; joins, skew, AQE, partitions; Delta file layout, liquid clustering, MERGE tuning, with before/after examples |
| [`05-scenarios.md`](05-scenarios.md) | 10 incident scenarios, each worked through with actual investigation queries and an example spoken answer |
| [`06-system-design.md`](06-system-design.md) | A 6-step framework and 6 designs with estimates, diagrams, trade-off tables and failure handling |
| [`07-behavioral.md`](07-behavioral.md) | STAR method, a full example answer for each of the 6 story types, and a worksheet |
| [`08-platform-map.md`](08-platform-map.md) | What each platform layer does, names across Databricks / AWS / Azure / GCP / Snowflake, and the Azure stack |
| [`09-my-resources.md`](09-my-resources.md) | Your own course folders in `I:\Learning`, matched to each week and topic |
| [`drills/`](drills/README.md) | 5 runnable Python + DuckDB drills with self-checks |
| [`projects/portfolio-project.md`](projects/portfolio-project.md) | Spec for an end-to-end portfolio project (Olist: dlt → DuckDB → dbt → Dagster) |
| [`progress-tracker.csv`](progress-tracker.csv) | Topic checklist with a confidence score; open it in Excel |

## Topic map: what interviewers ask vs where you learn it

| Topic | Asked | Learn | Practise |
|---|---|---|---|
| SQL window functions, top-N, duplicates | ●●●●● | [03](03-sql-patterns.md) | [A](questions/A-sql.md), [drill 1](drills/01_sql_patterns.py) |
| Spark optimisation, skew, joins | ●●●●● | [04](04-spark-delta-performance.md) | [E](questions/E-spark.md) |
| SCD Type 1 / 2 | ●●●●● | [01 §3](01-concepts-cheatsheet.md#3-modelling-shaping-data-for-use), Lab 6 | [D](questions/D-modelling.md), [drill 3](drills/03_scd2.py) |
| Late-arriving data | ●●●●○ | [01 §7](01-concepts-cheatsheet.md#7-late-arriving-data-three-tools-for-three-problems), Lab 3 | [H](questions/H-streaming.md), [drill 4](drills/04_late_data.py) |
| Idempotency, duplicates, reruns | ●●●●○ | [01 §10](01-concepts-cheatsheet.md#10-failure-recovery) | [C4](questions/C-pipeline-design.md), [05](05-scenarios.md), [drill 2](drills/02_idempotency.py) |
| Schema evolution | ●●●●○ | Lab 3 | [G](questions/G-schema-evolution.md) |
| Data-quality frameworks | ●●●●○ | [01 §8](01-concepts-cheatsheet.md#8-data-quality), Lab 2 | [I](questions/I-data-quality.md), [drill 5](drills/05_data_quality.py) |
| Medallion (Bronze / Silver / Gold) | ●●●○○ | Labs 4–5 | [C1](questions/C-pipeline-design.md) |
| Data modelling (star schema, facts) | ●●●○○ | [01 §3](01-concepts-cheatsheet.md#3-modelling-shaping-data-for-use) | [D](questions/D-modelling.md) |
| Partitioning vs bucketing vs clustering | ●●●○○ | [04 §5–6](04-spark-delta-performance.md) | [E6](questions/E-spark.md) |
| Delta Lake vs Parquet | ●●●○○ | [01 §2](01-concepts-cheatsheet.md#2-storage-how-data-is-kept) | [F](questions/F-delta.md) |
| Streaming (watermarks, windows, Kafka) | ●●●○○ | [01 §6](01-concepts-cheatsheet.md#6-streaming), Lab 3 | [H](questions/H-streaming.md) |
| Orchestration and monitoring | ●●●○○ | [01 §9–11](01-concepts-cheatsheet.md#9-orchestration) | [J](questions/J-orchestration.md) |
| Azure (ADF, ADLS Gen2) | ●●○○○ | [08](08-platform-map.md) | [K](questions/K-azure.md) |
| Security / PII / row-level access | ●●○○○ | — | [L](questions/L-governance.md) |
| System design | ●●●○○ | [06](06-system-design.md) | [M](questions/M-system-design.md) |
| Behavioral | ●●●●● | [07](07-behavioral.md) | [N](questions/N-behavioral.md) |

## Prepare for these, not "guides"

Many interview posts end with "Get the complete guide here". That's usually a lead magnet. The questions themselves are the useful part, and they're all answered in this folder.
