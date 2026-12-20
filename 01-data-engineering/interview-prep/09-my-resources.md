# My Resources Map

Course material already in `I:\Learning`, matched to each plan topic. Paths are relative to `I:\Learning` (the `ai_engineering` repo lives there too).
**Rule:** use these to *go deeper* on a topic once the plan reaches it. Don't start a whole course from the beginning.

## By week

| Week | Topic | Your material | What to do with it |
|---|---|---|---|
| 1 | Lakeflow / DLT basics | `Databricks-Certified-Data-Engineer-Associate\20. Databricks+Lakeflow.pdf`, `\4- Production Pipelines\` | Read alongside Lab 1 |
| 1 | Streaming / Auto Loader | `Databricks-Certified-Data-Engineer-Associate\3- Incremental Data Processing\` | Do with Lab 3 |
| 1 | Data quality | `GreatEx\` (your Great Expectations setup) | After Lab 2: compare GE checks with DLT expectations and `drills\05` |
| 2 | Delta Lake deep dive | `databricks-masterclass\delta_lake\` notebooks 00–09 | 00–04 with Lab 4; **03 Schema Evolution**, **07 OPTIMIZE VACUUM**, **09 Liquid Clustering** with Lab 5 |
| 2 | Delta concepts / file layout | `Databricks-Certified-...\10. Delta+Lake.pdf`, `13. Advanced+Delta+Lake+Features.pdf`, `14. Optimizing+Data+File+Layout.pdf` | Revision for `04-spark-delta-performance.md` §6 |
| 3 | Incremental loads (full vs incremental) | `azure-databricks-spark-core-for-data-engineers\` → `formula1-project-incremental-load` + `formula1-incremental-load-landing\` | Second end-to-end example after Lab 6, with real monthly increments |
| 3 | SCD2 in dbt | `complete-dbt-bootcamp-zero-to-hero\airbnb\snapshots\` | Compare dbt snapshots with `apply_changes` and `drills\03_scd2.py` |
| 4 | Capstone reference | `databricks-masterclass\projects\databricks-e2e-project\` (synthetic data, pipelines, dashboard metrics, diagrams) | Use its structure and diagrams as a template for your capstone README |
| 5 | Spark internals, joins, windows | `Spark-Programming-In-Python-master\` folders **15-WindowingDemo, 16-RankingDemo, 17-SparkJoinDemo, 18-OuterJoinDemo, 19-ShuffleJoinDemo, 20-BucketJoinDemo** | One folder a day alongside `04` §1–5; run each locally and open the Spark UI |
| 5 | Spark mentoring track | `ai_engineering\01-data-engineering\tracks\pyspark-databricks\` (lessons, exercises, PROGRESS.md) | Your 30-day Spark track. Do its sessions this week |
| 5 | SQL practice | `Snowflake\One-Stop-Shop...\Section 22 (Sub-Queries & CASE)`, `Section 24 (Row Numbers)` | Extra window-function practice for `03-sql-patterns.md` |
| 6 | dbt for the portfolio project | `complete-dbt-bootcamp-zero-to-hero\airbnb\` (models: src → dim/fct → mart, tests, snapshots) | Copy the folder structure for Olist |
| 6 | dbt + Dagster orchestration | `complete-dbt-bootcamp-zero-to-hero\dbt_dagster_project\` | **Exactly the portfolio stack.** Start v0.1 from this skeleton |
| 6 | Streaming concepts | `pyspark-josePortila\...\Spark Streaming\`, `apache_flink_synechron_training\` | Watermarks and windows for `02` §H |
| 7 | Orchestration | `airflow\airflow-materials\` sections 2–9, `airflow\Data-Pipeline-with-Airflow\` | DAGs, retries, backfills, sensors: answers for `02` §J |
| 7 | Kafka | `Apache-Kafka-Series-LearnApacheKafkaforBeginnersv3\` (CLI, consumer groups, offsets, schema registry), `apache-kafka-for-beginners\` | Consumer lag, partitions and offsets for `05` §6 and `06` design 1 |
| 7 | Azure (ADF / ADLS) | `Azure\synechron training\adf sep 2024\`, `azure-databricks-spark-core-for-data-engineers\` (Azure + Unity Catalog) | Rebuild Lab 4 with ADF + ADLS; `08` Azure section |
| 7 | Governance | `Databricks-Certified-...\5- Data Governance\`, `azure-databricks...\introduction-to-unity-catalog`, `Snowflake\...\Section 18 - Dynamic Data Masking` | Answers for `02` §L |
| 7 | Platform breadth | `Snowflake\` (Streams = CDC, Tasks, Time Travel, Zero-Copy Clone), `redshift\` | Map each to Databricks using `08-platform-map.md` |
| 8 | System design | `ai_engineering\01-data-engineering\tracks\architecture\` (INTERVIEW_FRAMEWORK.md, lessons, design exercises, PROGRESS.md) | Use with `06-system-design.md`; do its design sessions this week |
| 8 | Certification | `Databricks-Certified-Data-Engineer-Associate\` (all 5 sections + Labs) | After week 8: sit the Associate exam while everything is fresh |

## Not needed for this plan (park for later)
`ai_engineering\02-ai-engineering\` (LLM course, agentic bootcamp), `Self_AI_fromScratch`: AI track, after data engineering. Also `playwright_synechron`, `synechron-udemy-learn-jmeter...` (testing), `publiccode` (front-end demos), `docker\` (only as needed for Airflow / Kafka setups).

## Two mentoring tracks you already set up
`tracks\pyspark-databricks` and `tracks\architecture` both have a "Day 1 – not started" PROGRESS.md. They fit weeks 5 and 8. Start one with: *"Start Data Engineer Architect Day 1 – I have 30 minutes."*

## A note on credentials
`Azure\synechron training\credentials.txt` sits inside your learning folder. If it holds real passwords, move it to a password manager. Don't commit it to any Git repo.
