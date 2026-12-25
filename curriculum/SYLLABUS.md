# Syllabus: 189 Days, Day by Day

One hour a day. Days 1–6 of each week are lessons; day 7 is review + mock interview. Lessons that are already written are linked; the rest are written week by week, in this order.

**Columns:** *Topic* · *Concepts* you'll learn · *Hands-on* you'll build · *Interview focus*: the kind of questions that day prepares you for.

**🏗️ = weekly system design.** Each week has one end-to-end pipeline case study read in ~10-minute parts (Mon why · Tue what · Wed how · Thu nuances · Fri failure & trade-offs · Sat build a slice · Sun defend). [All case studies](system-design/README.md).

**📚 = extra resources** for that week: [field notes from real posts](resources/field-notes.md), [🏢 company case studies](case-studies/README.md), [visual guides and repos](resources/external-resources.md), [production AI concepts](resources/ai-engineering-production-concepts.md). Job descriptions you share are mapped in the [JD coverage map](resources/jd-coverage-map.md); rows changed because of a JD say so there.

**☁️ = Azure lab day.** About ten short labs use your paid Azure Databricks workspace ($10/month budget) for things Free Edition can't do: Spark UI, ADLS + Unity Catalog, Event Hubs, ADF + Key Vault, CI/CD, governance, cost, Unity Gateway (formerly AI Gateway). Each one replaces part of that day's hands-on. Schedule, budget and cost log: [azure-labs/README.md](azure-labs/README.md).

**Contents:** [Phase 1: Data engineering](#phase-1--data-engineering-on-databricks-weeks-114) (weeks 1–14) · [Phase 2: AI engineering](#phase-2--ai-engineering-on-databricks-weeks-1525) (weeks 15–25) · [Phase 3: Interview readiness](#phase-3--interview-readiness-weeks-2627) (weeks 26–27)

---

# Phase 1 — Data engineering on Databricks (weeks 1–14)

## Week 1 — Foundations: lakehouse, Spark and Delta basics
**Goal:** understand what Databricks is and how Spark executes code; read, transform and write data; build your first Bronze → Silver → Gold pipeline.

🏗️ **System design SD-01:** [Nightly sales from 400 stores into a lakehouse (retail)](system-design/SD-01-retail-pos-nightly-batch.md) (~10 min/day, Mon–Sun)

📚 **Extra:** [2026 Databricks names](resources/field-notes.md#1-databricks-product-names-in-2026) · [from HDFS and self-managed Spark to cloud storage and Databricks](resources/field-notes.md#122-from-hdfs-and-self-managed-spark-to-cloud-storage-and-databricks)

| Day | Topic | Concepts | Hands-on | Interview focus |
|---|---|---|---|---|
| [1](phase-1-data-engineering/week-01-foundations/day-001-lakehouse-and-databricks.md) | The lakehouse and the Databricks platform | Warehouse vs lake vs lakehouse; control vs compute plane; account vs workspace vs metastore; serverless; Unity Catalog's catalog.schema.table; volumes; managed vs external | Set up Free Edition; create schema + volume; upload a CSV; query it with SQL; create your first table | "What is a lakehouse?", "Where does my data physically live?" |
| [2](phase-1-data-engineering/week-01-foundations/day-002-how-spark-works.md) | How Spark works | Distributed processing; driver and executors; partitions; lazy evaluation; transformations vs actions; DAG; Spark Connect | Watch lazy evaluation happen; read `explain()` output; count rows per partition | "Transformation vs action?", "What happens when you run `count()`?" |
| [3](phase-1-data-engineering/week-01-foundations/day-003-dataframes-reading-and-transforming.md) | DataFrames I: reading and transforming | Reading CSV/JSON/Parquet; schema inference vs explicit schema; select/filter/withColumn/cast; NULLs; bad-record handling; ANSI mode | Load and clean the wine dataset with an explicit schema; handle malformed rows | "inferSchema in production?", "Handling corrupt records?" |
| [4](phase-1-data-engineering/week-01-foundations/day-004-aggregations-joins-spark-sql.md) | DataFrames II: aggregations, joins, Spark SQL | groupBy/agg; join types incl. semi/anti; Spark SQL vs DataFrame API (same plan); temp views; first look at shuffles | Price and rating analytics; find orphans with an anti join; compare SQL and DataFrame plans | "Left semi vs inner join?", "Why did my join multiply rows?" |
| [5](phase-1-data-engineering/week-01-foundations/day-005-delta-lake-fundamentals.md) | Delta Lake fundamentals | Why Delta; transaction log; ACID; save modes; DESCRIBE HISTORY/DETAIL; time travel; UPDATE/DELETE/MERGE; schema enforcement | Create a Delta table, change it 5 ways, travel back in time, restore it | "Delta vs Parquet?", "How does time travel work?" |
| [6](phase-1-data-engineering/week-01-foundations/day-006-mini-project-medallion-v0.md) | Mini-project: medallion pipeline v0 | Bronze/Silver/Gold responsibilities; ingestion metadata; idempotent writes; reruns | Build wine Bronze → Silver → Gold in notebooks and prove reruns don't duplicate | "Walk me through your pipeline", "Revenue +40% after a rerun" |
| [7](phase-1-data-engineering/week-01-foundations/day-007-week-1-review-and-mock.md) | Review + mock interview | Spaced repetition of days 1–6 | 15-question quiz, 2 tricky scenarios, 10-question mock · ☁️ [A0: Azure setup + budget guardrails](azure-labs/A0-azure-setup-and-budget-guardrails.md) (once, any day this week, ~30 min) | Mixed |

## Week 2 — Spark SQL, semi-structured data and tricky types
**Goal:** be fluent in the transformations that appear in every coding round, and the data types that cause production bugs.

🏗️ **System design SD-02:** [Food-delivery clickstream, nested JSON](system-design/README.md#catalog) (~10 min/day, Mon–Sun)

📚 **Extra:** [SQL correctness traps](resources/field-notes.md#4-sql-correctness-traps) · [fundamentals checklist](resources/field-notes.md#141-fifteen-fundamentals-that-ai-coding-doesnt-replace) · drills 1.15–1.17 · [Parquet vs CSV, with real numbers](resources/field-notes.md#121-why-parquet-beats-csv-with-real-numbers) · 🏢 case studies: [CS-14](case-studies/CS-14-airbnb-iceberg.md)

| Day | Topic | Concepts | Hands-on | Interview focus |
|---|---|---|---|---|
| 8 | Window functions in Spark | Window spec; ROW_NUMBER/RANK/DENSE_RANK; LAG/LEAD; PIVOT (including dynamic columns); running totals; frames (ROWS vs RANGE); QUALIFY for latest-row-per-key | Top-N per group, latest record per key, running revenue, in SQL and PySpark | Top-N, dedupe, "second-highest salary" (RQ-001) |
| 9 | Semi-structured data | Structs, arrays, maps; explode vs explode_outer; from_json/schema_of_json; VARIANT type | Flatten nested order JSON with items and payments | "Flatten nested JSON in PySpark" |
| 10 | Dates, timestamps and time zones | Session time zone; UTC storage; to_utc_timestamp / from_utc_timestamp; DST; date_trunc; ANSI cast errors | Reproduce and fix a midnight timezone bug (the "3,639 rows" bug) | "Why are daily totals off near midnight?" |
| 11 | UDFs vs built-ins | Python UDF vs pandas UDF vs SQL UDF; Arrow; higher-order functions (transform, filter, aggregate) | Replace a slow UDF with built-ins; measure the difference | "Why are Python UDFs slow?" |
| 12 | File formats and writing data | Row vs columnar storage (why Parquet beats CSV: column pruning, compression, statistics); table formats: Delta vs Iceberg (and UniForm; how each records row deletes); object storage underneath (S3 and flat-namespace Blob: immutable objects, a "rename" is a copy; ADLS Gen2 with hierarchical namespace: atomic metadata rename; replication LRS/ZRS/GRS); CSV pitfalls; multiline JSON; Parquet internals (row groups, stats); `read_files`; save modes; partitionBy; output file count | Measure the same data as CSV vs Parquet (size, one-column read time); read messy files; write partitioned output; inspect the files | "CSV vs Parquet vs Delta", "Why so many small files?" |
| 13 | Mini-project: messy order feed → clean Silver | Data profiling; quality counts; quarantine | Clean and flatten a nested feed; quarantine bad rows; report quality metrics | "How do you handle bad data?" |
| 14 | Review + mock (SQL / PySpark coding round) | | 6 timed coding problems | Coding round |

## Week 3 — Spark internals: how your code actually runs
**Goal:** read a query plan and explain where time goes. *Spark UI labs run on a small Azure cluster (☁️ A1); local PySpark is the free fallback.*

🏗️ **System design SD-03:** [Telecom call records, 2B rows/day](system-design/README.md#catalog) (~10 min/day, Mon–Sun)

📚 **Extra:** [production debugging](resources/field-notes.md#6-production-debugging-and-operations) · [Spark UI diagnosis guides](resources/external-resources.md#weeks-34-spark-internals-and-performance) · [the stuck last task](resources/field-notes.md#134-a-learning-order-for-spark-and-the-stuck-last-task) · 🏢 case studies: [CS-11](case-studies/CS-11-cloudflare-jetflow.md)

| Day | Topic | Concepts | Hands-on | Interview focus |
|---|---|---|---|---|
| 15 | Execution model | Jobs, stages, tasks; narrow vs wide; Catalyst (logical → optimised → physical plan); Tungsten; Photon | Read four `explain("formatted")` outputs; predict the stage count | "Narrow vs wide transformations" |
| 16 | Shuffles and partitions | Shuffle mechanics; shuffle partitions; repartition vs coalesce; partition sizing | ☁️ A1 (session 1): Spark UI on a single-node Azure cluster: watch a shuffle; tune partition counts (local PySpark as fallback) | "repartition vs coalesce" |
| 17 | Join strategies | Broadcast hash, sort-merge, shuffle hash, nested loop; hints; thresholds | Force each strategy and compare plans and times | "2 TB ⨝ 200 MB" (RQ-005) |
| 18 | AQE and the query profile | Coalescing partitions, switching joins, skew splitting at runtime; reading Databricks' query profile | Same query with AQE on/off locally; read a query profile on Databricks | "What is AQE?" |
| 19 | Memory, spill and caching | Executor memory regions; spill; cache/persist (classic vs serverless); the disk cache, which already keeps remote Parquet on local SSD; lineage and checkpointing | Cause and fix a spill locally; cache vs no cache | "Your job spills to disk: what now?" |
| 20 | Lab: diagnose three slow queries | Diagnostic method: measure → hypothesise → change one thing | ☁️ A1 (session 2): fix three prepared slow queries using the Spark UI; write before/after notes | "Optimise a slow Spark job" |
| 21 | Review + mock (Spark internals round) | | | Internals rapid-fire + 2 scenarios |

## Week 4 — Performance tuning and data layout
**Goal:** fix slowness at its root, which is usually data layout and skew.

🏗️ **System design SD-04:** [Ad-impressions table for 200 analysts](system-design/README.md#catalog) (~10 min/day, Mon–Sun)

📚 **Extra:** [layout before compute](resources/field-notes.md#5-performance-fix-the-layout-before-the-compute) · [when not to use Spark](resources/field-notes.md#133-when-not-to-use-spark) · 🏢 case studies: [CS-07](case-studies/CS-07-datadog-husky.md), [CS-02](case-studies/CS-02-discord-messages.md)

| Day | Topic | Concepts | Hands-on | Interview focus |
|---|---|---|---|---|
| 22 | Data skew | Detecting skew; AQE skew join; NULL keys; salting; two-stage aggregation; why `repartition(n)` alone doesn't fix a hot key | Create a skewed join; fix it three ways | "What is skew and how did you handle it?", "Job stuck at 199/200 tasks" |
| 23 | Small files and OPTIMIZE | Why small files hurt; OPTIMIZE; optimized writes; auto-compaction; target file size; predictive optimization (OPTIMIZE, VACUUM and ANALYZE run for you on Unity Catalog managed tables); when you still run ANALYZE TABLE | Generate 5,000 tiny files; compact; compare query times | "Too many small files: impact and fix" |
| 24 | Data skipping and clustering | File statistics; partitioning vs Z-order vs liquid clustering; search optimization for needle-in-a-haystack text lookups (`search_substring`, `search_word`; [field note](resources/field-notes.md#1510-search-optimization-text-lookups-without-elasticsearch)); sargable filters; stats on the first 32 columns | Cluster a table; compare files pruned in the query profile | "Billion-row table, 10 rows, slow" (RQ-003) |
| 25 | Compute and cost | Serverless vs classic; all-purpose vs jobs compute vs SQL warehouse; standard vs dedicated access mode; Photon; DBUs; autoscaling; spot instances; cost attribution; **when not to use Spark** (DuckDB, Polars, warehouse SQL for data that fits one machine) | Read billing system tables; estimate a job's cost; process a 500 MB CSV with DuckDB and compare with a serverless Spark job | "How do you reduce Databricks cost?", "500 MB CSV every morning" ([RQ-013](interview-question-log.md#rq-013--process-a-500-mb-csv-every-morning-with-pyspark)) |
| 26 | Writing efficient Spark | Column pruning; predicate pushdown; avoiding collect; loops of withColumn; broadcast variables (concept) | Refactor an inefficient notebook; measure | Code-review style questions |
| 27 | Tricky scenario lab | Runtime regression, slow MERGE, OOM on collect | Three hands-on investigations with write-ups | Scenario round |
| 28 | Review + mock | | | Performance round |

## Week 5 — Delta Lake deep dive
**Goal:** master MERGE, SCD and Delta internals, the most-asked Databricks topics.

🏗️ **System design SD-05:** [Bank customer master, SCD2 from CDC](system-design/README.md#catalog) (~10 min/day, Mon–Sun)

📚 **Extra:** [incremental loads](resources/field-notes.md#2-incremental-loads-done-right) · drill 2.5 · [the 45-minute MERGE](resources/field-notes.md#1310-the-45-minute-merge-that-changed-500-rows) · 🏢 case studies: [CS-05](case-studies/CS-05-notion-data-lake.md), [CS-08](case-studies/CS-08-uber-incremental-hudi.md)

| Day | Topic | Concepts | Hands-on | Interview focus |
|---|---|---|---|---|
| 29 | Transaction log internals | Commits, checkpoints, optimistic concurrency, isolation levels, conflict exceptions; row-level concurrency (deletion vectors + row tracking) | Read `_delta_log` JSON; cause a write conflict | "How does Delta guarantee ACID?" |
| 30 | MERGE in depth | Matched / not matched / not matched by source; conditions; duplicate-source-key error; performance: `operationMetrics` (files rewritten vs rows changed), pruning predicates in the ON clause, copy-on-write vs merge-on-read (deletion vectors; Iceberg position deletes vs v3 deletion vectors), liquid clustering (not ZORDER) | Upserts and deletes; trigger and fix the duplicate-key error; read a MERGE's metrics in `DESCRIBE HISTORY` | "Write an upsert", "MERGE of 500 rows takes 45 minutes" ([field note](resources/field-notes.md#1310-the-45-minute-merge-that-changed-500-rows), [CoW vs MoR](resources/field-notes.md#151-copy-on-write-vs-merge-on-read-why-a-small-merge-rewrites-so-much)) |
| 31 | SCD Type 1 and 2 by hand | Hash-based change detection; the union trick; point-in-time joins | Build an SCD2 customer dimension; verify a rerun adds nothing | "SCD2 at scale" (RQ-004) |
| 32 | Schema enforcement and evolution | mergeSchema (and what it won't fix: [field note](resources/field-notes.md#1517-a-new-column-breaks-the-delta-write)); column mapping (rename/drop); type widening; generated and identity columns; CHECK constraints | Evolve a table safely; block bad data with constraints | "A producer added a column" |
| 33 | Time travel, VACUUM, clones, Change Data Feed | Retention; RESTORE; deletion vectors (and `REORG TABLE … APPLY (PURGE)`); VACUUM FULL vs LITE and why 0-hour retention is dangerous; UNDROP TABLE; shallow vs deep clone; CDF | Recover from a bad write; feed a downstream table from CDF | "Recover from a bad write", "What is CDF?" |
| 34 | Mini-project: SCD2 + CDF pipeline | Idempotency testing | Customer SCD2 → CDF → downstream mart; rerun test | Pipeline walkthrough |
| 35 | Review + mock | | | Delta round |

## Week 6 — Incremental ingestion and Structured Streaming basics
**Goal:** load only what's new, exactly once.

🏗️ **System design SD-06:** [Insurance claims files from 30 partners](system-design/README.md#catalog) (~10 min/day, Mon–Sun)

📚 **Extra:** [incremental loads](resources/field-notes.md#2-incremental-loads-done-right) · [late data](resources/field-notes.md#3-late-data-three-techniques-three-problems) · 🏢 case studies: [CS-09](case-studies/CS-09-pinterest-cdc.md), [CS-06](case-studies/CS-06-spotify-events.md), [CS-15](case-studies/CS-15-doordash-iguazu.md)

| Day | Topic | Concepts | Hands-on | Interview focus |
|---|---|---|---|---|
| 36 | Ingestion patterns | Full vs incremental vs CDC; watermark tables; COPY INTO; Lakeflow Connect managed connectors vs Auto Loader; on-premises SQL Server or Oracle: ADF with a self-hosted integration runtime, Spark JDBC over VPN/ExpressRoute, or Lakeflow Connect's database connectors; CDC's load on the source (a stalled replication slot keeps WAL growing until the source database fills up, as at Hex); idempotency | Watermark-based incremental load with MERGE | "Full vs incremental load" |
| 37 | Auto Loader | cloudFiles; directory listing vs file events; checkpoints; schema inference, hints and evolution modes; rescued data | Ingest arriving files; add a column mid-stream · ☁️ A2: the same from your own ADLS Gen2 via a Unity Catalog external location | "How does Auto Loader avoid reprocessing?" |
| 38 | Structured Streaming fundamentals | Unbounded-table model; sources/sinks; output modes; triggers (`availableNow` on serverless); checkpoints; exactly-once | First streaming query, file source → Delta | "How does Spark achieve exactly-once?" |
| 39 | Streaming with Delta | Streaming from a Delta table; foreachBatch + MERGE; CDF as a stream | Upsert stream with foreachBatch | "Streaming upserts" |
| 40 | Kafka and event sources | Topics, partitions, offsets, consumer groups; reading Kafka in Spark; Event Hubs; replay | ☁️ A3: real Azure Event Hubs (Kafka endpoint) → Structured Streaming; offsets, consumer groups, replay | "Kafka consumer lag" |
| 41 | Lab: messy incremental ingestion | Late files, duplicate files, schema change | Make the pipeline survive all three; prove it with counts | "Hourly pipeline has duplicates" (RQ-006) |
| 42 | Review + mock | | | Ingestion round |

## Week 7 — Streaming deep dive
**Goal:** handle event time, late data and state correctly.

🏗️ **System design SD-07:** [Ride-hailing surge pricing in real time](system-design/README.md#catalog) (~10 min/day, Mon–Sun)

📚 **Extra:** [late data](resources/field-notes.md#3-late-data-three-techniques-three-problems) · 🏢 case studies: [CS-10](case-studies/CS-10-stripe-billing-analytics.md) · [ClickHouse real-time pipeline: why Kafka twice?](resources/field-notes.md#157-real-time-analytics-with-clickhouse)

| Day | Topic | Concepts | Hands-on | Interview focus |
|---|---|---|---|---|
| 43 | Event time, windows, watermarks | Event vs processing time; tumbling, sliding and session windows; watermark semantics; Spark micro-batch vs Flink record-at-a-time, and Structured Streaming real-time mode | Windowed aggregation with late events | "What is a watermark?" |
| 44 | Stateful streaming | State store; deduplication within a watermark; state growth; state TTL | Deduplicate a duplicate-heavy stream; watch state size | "Duplicates in streaming" |
| 45 | Streaming joins | Stream-static vs stream-stream joins; watermark and time-bound requirements | Join orders and payments streams | "Joining two streams" |
| 46 | Late data in batch | Rolling lookback; restatement policy; bitemporal modelling | Lookback pipeline (extends drill 4); a bitemporal query | "Late data keeps changing yesterday's numbers" |
| 47 | Streaming reliability | Restart and recovery; checkpoint problems; reprocessing; monitoring query progress; overload protection and back-pressure (Cloudflare's lost logs) | Kill and restart a stream; verify no loss or duplication | "A stream failed overnight: recovery?" |
| 48 | Lab: real-time payments aggregation | Correctness checks for streams | Late + duplicate payments → correct per-minute totals | Streaming design |
| 49 | Review + mock | | | Streaming round |

## Week 8 — Lakeflow Declarative Pipelines (the course labs)
**Goal:** build pipelines the modern Databricks way. *Labs 1–6 of the Databricks course are done this week.*

🏗️ **System design SD-08:** [E-commerce orders with quality gates](system-design/README.md#catalog) (~10 min/day, Mon–Sun)

📚 **Extra:** [Lakeflow Designer and the landscape](resources/field-notes.md#9-the-architecture-landscape)

| Day | Topic | Concepts | Hands-on | Interview focus |
|---|---|---|---|---|
| 50 | Declarative pipelines | Streaming tables vs materialized views vs views; dependency graph; triggered vs continuous; dev vs prod | Course Lab 1 | "Declarative vs imperative pipelines" |
| 51 | Expectations | Warn / drop / fail; quarantine pattern; event log queries | Course Lab 2 + quarantine table | "Data quality in pipelines" |
| 52 | Streaming in pipelines | Auto Loader in pipelines; streaming tables; full refresh | Course Lab 3 | "When is a streaming table right?" |
| 53 | Auto CDC (apply_changes) | SCD1/SCD2; `sequence_by`; deletes; out-of-order events; AUTO CDC FROM SNAPSHOT for sources with no change feed | Course Lab 6 | "apply_changes vs a hand-written MERGE" |
| 54 | Pipeline operations | Parameters; multi-file pipelines; incremental MV refresh; monitoring; cost | Course Labs 4–5 | "How do you operate pipelines?" |
| 55 | Lab: rebuild weeks 5–6 declaratively | Hand-written vs declarative trade-offs | Rebuild SCD2 + ingestion as one pipeline | Trade-off discussion |
| 56 | Review + mock | | | Lakeflow round |

## Week 9 — Project 1: Retail lakehouse (Olist)
**Goal:** a complete, documented, portfolio-grade batch pipeline.

🏗️ **System design SD-09:** [Marketplace seller payouts and reconciliation](system-design/README.md#catalog) (~10 min/day, Mon–Sun)

| Day | Topic | Hands-on |
|---|---|---|
| 57 | Kickoff | Requirements, data exploration, architecture diagram, data contracts |
| 58 | Bronze | Ingest 9 CSVs with Auto Loader; metadata columns |
| 59 | Silver | Types, dedupe, timezone handling done once, quality rules, quarantine |
| 60 | Gold | Star schema (fct_orders, dim_customer SCD2, dim_product), KPIs |
| 61 | Reliability | Idempotent reruns; inject late data; independent reconciliation job in levels (schema → counts → aggregates → row hashes), results stored per run; the source behaviour tests don't know about (reversed transactions: [field note](resources/field-notes.md#1519-a-textbook-scd2-merge-that-was-still-wrong)) |
| 62 | Documentation | README, diagram, results, LinkedIn post draft |
| 63 | Review + project defence | Explain it in 5 and in 20 minutes; answer probing questions |

## Week 10 — Orchestration, testing and CI/CD

🏗️ **System design SD-10:** [Month-end finance close across 6 systems](system-design/README.md#catalog) (~10 min/day, Mon–Sun)

📚 **Extra:** [production debugging](resources/field-notes.md#6-production-debugging-and-operations) · [Airflow + Snowflake](resources/field-notes.md#125-airflow-and-snowflake) · 🏢 case studies: [CS-03](case-studies/CS-03-netflix-maestro.md), [CS-04](case-studies/CS-04-shopify-bfcm.md), [CS-12](case-studies/CS-12-slack-emr-ssh-to-rest.md)
| Day | Topic | Concepts | Hands-on | Interview focus |
|---|---|---|---|---|
| 64 | Lakeflow Jobs | Tasks, dependencies, task values, parameters, retries, timeouts, concurrency, triggers (schedule, file arrival, table update) | Orchestrate Project 1 | "Design a DAG with retries" |
| 65 | Orchestration patterns | Backfills, for-each and conditional tasks; **metadata-driven pipelines** (a control table lists sources, a for-each task runs one parameterised notebook per row); run-if, SLAs and alerts; **Airflow basics** (DAG, operator, sensor, XCom, schedule and catchup) and triggering Databricks from Airflow (`DatabricksRunNowOperator`, `DatabricksWorkflowTaskGroup`); Airflow vs Lakeflow Jobs | Backfill 30 days safely; read a small Airflow DAG that runs Snowflake + Databricks steps and spot its retry bug · ☁️ A4: trigger a Databricks job from Azure Data Factory; secrets in Key Vault | "Backfill without hurting production", "Airflow or Lakeflow Jobs?" |
| 66 | Git folders and Declarative Automation Bundles (formerly Asset Bundles) | Bundle layout; dev/prod targets; deploy; local development from VS Code (Databricks extension + CLI); what Terraform owns vs what bundles own ([JD-05 Q13](resources/jd-coverage-map.md#jd-05--suvinix-tech-forward-deployed-engineer-recruiter-post)) | Put Project 1 in a bundle | "How do you deploy Databricks code?" |
| 67 | Testing pipelines | pytest with a local SparkSession; DataFrame equality; fixtures; data tests; design patterns that make pipelines testable (pure transform functions, pass the SparkSession in, a factory for sources) | Unit-test Project 1 transformations | "How do you test PySpark?" |
| 68 | CI/CD | GitHub Actions; promotion; rollback; secrets; Docker and Kubernetes basics (what serverless hides, when a team still needs containers) | ☁️ A5: GitHub Actions tests and deploys the bundle to your Azure workspace with a service principal | "Describe your CI/CD" |
| 69 | Lab | Bundle + job + tests + CI for Project 1, end to end | |
| 70 | Review + mock | | | DevOps round |

## Week 11 — Governance and security (Unity Catalog)

🏗️ **System design SD-11:** [Hospital data platform with patient data](system-design/README.md#catalog) (~10 min/day, Mon–Sun)
| Day | Topic | Concepts | Hands-on | Interview focus |
|---|---|---|---|---|
| 71 | Unity Catalog deep dive | Securables, privileges and inheritance, ownership, external locations, storage credentials; migrating Hive metastore tables to Unity Catalog (inventory, SYNC external tables, deep clone managed ones, move in waves) | Design a catalog layout for dev/prod | "How does UC security work?" |
| 72 | Fine-grained access | Row filters, column masks, dynamic views, tags, PII classification; ABAC policies on governed tags (one rule for many tables) | ☁️ A6: external locations, storage credentials, row filters + masks on real Unity Catalog | "Row-level security" |
| 73 | Lineage, audit, system tables | Lineage; audit logs; billing, job and pipeline system tables | ☁️ A7: dashboard of your own Azure spend from `system.billing` tables + Cost Management | "Who changed this table?" |
| 74 | Sharing and federation | OpenSharing (formerly Delta Sharing); Lakehouse Federation (PostgreSQL, Oracle, Snowflake as sources); clean rooms (concept) | Share a table; federate a query against a PostgreSQL source | "Multi-cloud data access" |
| 75 | Compliance | GDPR deletes (DELETE + VACUUM); retention; encryption; secrets; backups vs time travel, and why an untested restore isn't a recovery plan (GitLab 2017) | Right-to-be-forgotten runbook | "Securing PII" |
| 76 | Lab | Governance pack for Project 1 | | |
| 77 | Review + mock | | | Governance round |

## Week 12 — Data modelling and serving

🏗️ **System design SD-12:** [Retail BI semantic layer for Power BI](system-design/README.md#catalog) (~10 min/day, Mon–Sun)

📚 **Extra:** [semantic layers, dbt, platform map](resources/field-notes.md#9-the-architecture-landscape) · [Unity Ontology](resources/field-notes.md#131-unity-ontology-the-context-layer-for-agents) · [async report queues](resources/field-notes.md#132-async-report-queues-zerodhas-throwaway-result-tables) · [Databricks → Fabric](resources/field-notes.md#1312-from-databricks-to-microsoft-fabric) · 🏢 case studies: [CS-01](case-studies/CS-01-openai-postgres.md)
| Day | Topic | Concepts | Hands-on | Interview focus |
|---|---|---|---|---|
| 78 | Dimensional modelling | Kimball's four steps (business process, grain, dimensions, facts); grain; transaction / snapshot / accumulating facts; conformed dimensions; surrogate keys; unknown members | Model a new subject area | "Design a sales fact table" |
| 79 | Other models | Data Vault, one-big-table vs star: when each fits a lakehouse | Compare query patterns | "Star vs snowflake vs OBT" |
| 80 | Databricks SQL | Warehouses; query performance; result caching; materialized views | Tune 3 dashboard queries | "Speed up BI queries" |
| 81 | Semantic layer | Metric views; consistent KPI definitions; open-source semantic layers (Cube, dbt MetricFlow) for comparison; AI/BI dashboards; Genie Agents (formerly Genie spaces); semantic layer vs ontology (Unity Ontology); Fabric equivalents (Direct Lake, semantic models) | Define KPIs once; build a dashboard | "Finance and sales disagree on revenue" |
| 82 | Serving patterns | BI, reverse ETL, APIs, Lakebase (OLTP); async report generation (queue + per-request result tables, as at Zerodha); Postgres for lookups vs columnar files for scans | Serve a gold table to an app | "Serving data to applications" |
| 83 | Lab | Dashboards + metrics for Project 1 | | |
| 84 | Review + mock | | | Modelling round |

## Week 13 — Project 2: Real-time messaging analytics

🏗️ **System design SD-13:** [WhatsApp message delivery analytics](system-design/README.md#catalog) (~10 min/day, Mon–Sun)
| Day | Topic | Hands-on |
|---|---|---|
| 85 | Design | WhatsApp-style status events; requirements; estimates; architecture |
| 86 | Generator + Bronze | Event generator; landing; streaming Bronze |
| 87 | Silver | Dedupe (message_id, status); status precedence for out-of-order events; watermarks |
| 88 | Gold | Delivery/read funnels per campaign and window; cost per conversation |
| 89 | Operations | Monitoring; inject failures (restart, schema change, late burst); backfill |
| 90 | Documentation | Diagram, demo, batch vs streaming cost comparison |
| 91 | Review + project defence | |

## Week 14 — Data engineering interview sprint

🏗️ **System design SD-14:** [UPI fraud features, batch + streaming](system-design/README.md#catalog) (~10 min/day, Mon–Sun)

📚 **Extra:** [AI-era interviews](resources/field-notes.md#8-interviews-in-the-ai-era) · [market signals](resources/field-notes.md#10-market-signals-and-your-portfolio) · [resources](resources/external-resources.md#week-14-data-engineering-interview-sprint) · [JD coverage map](resources/jd-coverage-map.md)
| Day | Topic | Hands-on |
|---|---|---|
| 92 | SQL round | 12 patterns timed + NULL / fan-out traps |
| 93 | PySpark coding round | Dedupe, top-N, sessionization, flatten JSON, timed |
| 94 | Internals | Spark/Delta/Databricks rapid-fire + scenarios |
| 95 | System design | Batch design + streaming design, full mocks; write a one-page design doc for one SD case study |
| 96 | Behavioral | 6 STAR stories from your real work; fill the [JD-driven prep worksheet](resources/jd-coverage-map.md#jd-driven-interview-prep-worksheet) for one real JD |
| 97 | Certification | Databricks Data Engineer Associate practice; close gaps; which other certifications are worth it ([field note](resources/field-notes.md#1528-a-pyramid-of-ai-certifications)) |
| 98 | Full mock loop | Phase 1 retrospective; draw the end-to-end platform (sources → Bronze → quality/quarantine → Silver → PII masking → Gold, classic vs serverless) from memory |

---

# Phase 2 — AI engineering on Databricks (weeks 15–25)

## Week 15 — LLM foundations for engineers

🏗️ **System design SD-15:** [Support tickets prepared for an LLM](system-design/README.md#catalog) (~10 min/day, Mon–Sun)

📚 **Extra:** [visual guides and repos](resources/external-resources.md#week-15-llm-foundations-for-engineers)
| Day | Topic | Concepts | Hands-on | Interview focus |
|---|---|---|---|---|
| 99 | How LLMs work | Tokens; context window; attention (intuition); sampling (temperature, top-p); cost and latency model | Token counting; temperature experiments | "Explain an LLM to an engineer" |
| 100 | Calling models on Databricks | Foundation Model APIs; OpenAI-compatible client; external models via Unity Gateway | First chat completion from a notebook | "Hosted vs external models" |
| 101 | Prompt engineering | System prompts; few-shot; delimiters; reasoning vs concise; templates; prompt registry | Build and version a prompt | "Prompt engineering best practices" |
| 102 | AI Functions in SQL | ai_query, ai_classify, ai_extract, ai_summarize, ai_parse_document | Batch-classify product reviews in SQL | "LLMs inside data pipelines" |
| 103 | Structured outputs | JSON schema; Pydantic validation; retries; failure handling | Reliable extraction with validation | "Getting reliable JSON from LLMs" |
| 104 | Lab: LLM enrichment pipeline | Accuracy vs cost check | Enrich Olist reviews in a job; measure accuracy and cost | "LLM pipeline design" |
| 105 | Review + mock | | | LLM basics round |

## Week 16 — Embeddings and retrieval

🏗️ **System design SD-16:** [Product-catalog embeddings kept in sync](system-design/README.md#catalog) (~10 min/day, Mon–Sun)

📚 **Extra:** [visual guides and repos](resources/external-resources.md#week-16-embeddings-and-retrieval)
| Day | Topic | Concepts | Hands-on | Interview focus |
|---|---|---|---|---|
| 106 | Embeddings | What vectors capture; cosine vs dot product; embedding models; dimensions; normalisation | Similarity experiments | "What is an embedding?" |
| 107 | Chunking | Fixed, recursive, semantic, structure-aware; overlap; metadata; tables and PDFs | Compare chunkers on the same docs | "How do you chunk documents?" |
| 108 | Document ingestion pipeline | Parsing; incremental chunk tables; deletes and updates | Docs → chunks Delta table (DE skills applied) | "Keeping an index fresh" |
| 109 | AI Search (formerly Vector Search) on Databricks | Endpoints; Delta Sync index; managed vs self-managed embeddings; filters; hybrid search | Index your repo's docs | "How does vector search work?" |
| 110 | Retrieval quality | recall@k, MRR; reranking; query rewriting; hybrid; labelled eval sets | Measure and improve retrieval | "Improve RAG retrieval" |
| 111 | Lab | Index + retrieval evaluation over this repo's docs | | |
| 112 | Review + mock | | | Retrieval round |

## Week 17 — RAG applications

🏗️ **System design SD-17:** [Insurer policy documents for RAG](system-design/README.md#catalog) (~10 min/day, Mon–Sun)

📚 **Extra:** [visual guides and repos](resources/external-resources.md#week-17-rag-applications) · [production AI concepts](resources/ai-engineering-production-concepts.md)
| Day | Topic | Concepts | Hands-on | Interview focus |
|---|---|---|---|---|
| 113 | RAG architecture | Prompt assembly; grounding; citations; context budgeting | Diagram + minimal RAG | "Design a RAG system" |
| 114 | Building a RAG chain | LangChain/LangGraph vs plain Python; Databricks LLM + retriever | RAG chain v1 | Coding RAG |
| 115 | Multi-turn RAG | Conversation memory; follow-up rewriting; long chats: recent turns + running summary + stored facts within a token budget ([RQ-016](interview-question-log.md#rq-016--a-chat-reaches-message-200-how-do-you-manage-conversation-history)) | Chat RAG | "Follow-up questions in RAG" |
| 116 | Failure modes | Hallucination; stale index; conflicting docs; PII leakage; lost-in-the-middle | Reproduce and fix 3 failures | Tricky RAG scenarios |
| 117 | Tracing | MLflow tracing; spans; debugging retrieval vs generation | Trace and debug RAG v1 | "How do you debug an LLM app?" |
| 118 | Lab: "Ask my learning repo" v1 | With citations | | |
| 119 | Review + mock | | | RAG round |

## Week 18 — Evaluation and quality

🏗️ **System design SD-18:** [From traces to evaluation datasets](system-design/README.md#catalog) (~10 min/day, Mon–Sun)

📚 **Extra:** [visual guides and repos](resources/external-resources.md#week-18-evaluation-and-quality) · [production AI concepts](resources/ai-engineering-production-concepts.md)
| Day | Topic | Concepts | Hands-on | Interview focus |
|---|---|---|---|---|
| 120 | Why evaluation is hard | Golden datasets; synthetic evaluation data; model evaluation (benchmarks, perplexity) vs application evaluation | Build a 50-question eval set | "How do you evaluate an LLM app?" |
| 121 | MLflow 3 GenAI evaluation | `mlflow.genai.evaluate`; built-in LLM judges; custom scorers | Evaluate RAG v1 | "LLM-as-judge pros and cons" |
| 122 | Human feedback | Review app; labelling; aligning judges with humans | Collect and use feedback | "Human vs automatic evaluation" |
| 123 | Optimisation | Prompt and model iteration; quality vs cost vs latency; A/B tests | Measured improvement v1 → v2 | "Choosing a model" |
| 124 | Production monitoring | Production tracing; inference tables; online evaluation; drift | Monitoring dashboard | "Monitoring LLM quality in production" |
| 125 | Lab | Evaluation suite + v2 with measured gain | | |
| 126 | Review + mock | | | Evaluation round |

## Week 19 — Agents I

🏗️ **System design SD-19:** [Governed data tools for an agent](system-design/README.md#catalog) (~10 min/day, Mon–Sun)

📚 **Extra:** [visual guides and repos](resources/external-resources.md#weeks-1920-agents) · [production AI concepts](resources/ai-engineering-production-concepts.md) · [trusted data for agents](resources/field-notes.md#123-trusted-data-for-ai-agents)
| Day | Topic | Concepts | Hands-on | Interview focus |
|---|---|---|---|---|
| 127 | What is an agent? | Tool calling; ReAct loop; workflows vs agents (when *not* to use agents); stopping conditions (step and token budgets, so it can't loop all night: [RQ-017](interview-question-log.md#rq-017--your-agent-is-in-production-what-happens-when-a-tool-call-fails)) | Minimal tool-calling loop | "Agent vs workflow" |
| 128 | Tools | Unity Catalog functions as tools; tool design (descriptions, schemas, idempotency, safety); trusted data for agents (freshness and quality status in tool results, metric views for business definitions, table/column comments) | Three UC tools, one returning a data-freshness flag | "Designing tools for agents" |
| 129 | Agent Framework | Authoring interfaces; LangGraph agents; logging with MLflow | First Databricks agent | "Building agents on Databricks" |
| 130 | LangGraph deep dive | State, nodes, edges, conditional routing, checkpoints | Graph agent (uses your bootcamp folder) | LangGraph questions |
| 131 | Text-to-SQL agents | Schema grounding; read-only guardrails; LIMIT; blocking destructive SQL; Genie comparison | Safe SQL tool | "Risks of text-to-SQL" |
| 132 | Lab: SQL analyst agent over Project 1 | | | |
| 133 | Review + mock | | | Agents round |

## Week 20 — Agents II

🏗️ **System design SD-20:** [Agent observability pipeline](system-design/README.md#catalog) (~10 min/day, Mon–Sun)

📚 **Extra:** [visual guides and repos](resources/external-resources.md#weeks-1920-agents) · [production AI concepts](resources/ai-engineering-production-concepts.md) · [persistent agents](resources/field-notes.md#138-persistent-agents) · [six levels of AI coding agents](resources/field-notes.md#152-six-levels-of-working-with-an-ai-coding-agent)
| Day | Topic | Concepts | Hands-on | Interview focus |
|---|---|---|---|---|
| 134 | Planning | Plan-and-execute; reflection; multi-step reasoning | Planning agent | "How do agents plan?" |
| 135 | Memory | Short-term state; long-term memory (Delta/Lakebase); summarisation; memory scopes for multi-user (persistent) agents: user, agent, organisation | Agent with memory | "Agent memory design" |
| 136 | Multi-agent patterns | Supervisor, router, handoffs; Agent Bricks overview | Supervisor with 2 sub-agents | "When multi-agent?" |
| 137 | Safety | Human-in-the-loop approvals; guardrails enforced outside the prompt; prompt-injection defence; whose credentials an agent uses (on-behalf-of-user vs service identity) | Approval step + injection tests | "Securing agents" |
| 138 | MCP | Model Context Protocol; managed MCP servers; connecting tools | Connect an MCP tool | "What is MCP?" |
| 139 | Lab: Project 3 kickoff | Design the data incident agent | | |
| 140 | Review + mock | | | Agents round |

## Week 21 — Project 3: Data incident agent

🏗️ **System design SD-21:** [Detecting data incidents across 500 tables](system-design/README.md#catalog) (~10 min/day, Mon–Sun)

📚 **Extra:** [visual guides and repos](resources/external-resources.md#week-21-project-3-data-incident-agent) · [self-healing pipelines](resources/field-notes.md#7-self-healing-pipelines-and-agentic-data-platforms)
| Day | Topic | Hands-on |
|---|---|---|
| 141 | Design and tools | Tools over quality results, system tables, lineage, safe queries |
| 142 | Build + tracing | Agent v1 |
| 143 | Evaluation dataset | Inject 10 incidents into projects 1–2; judges |
| 144 | Iterate | Improve tools and prompts; measure |
| 145 | Agent vs rules | Compare with rule-based diagnostics; write up findings |
| 146 | Documentation | README, demo, post |
| 147 | Review + project defence | |

## Week 22 — LLMOps and deployment

🏗️ **System design SD-22:** [LLM token-cost chargeback](system-design/README.md#catalog) (~10 min/day, Mon–Sun)

📚 **Extra:** [visual guides and repos](resources/external-resources.md#week-22-llmops-and-deployment) · [production AI concepts](resources/ai-engineering-production-concepts.md) · [TOON vs JSON](resources/field-notes.md#137-toon-vs-json-measure-before-you-switch) · [pricing by agents and tokens](resources/field-notes.md#139-pricing-by-agents-and-tokens)
| Day | Topic | Concepts | Hands-on | Interview focus |
|---|---|---|---|---|
| 148 | Packaging and registry | Logging agents to UC; versions; aliases | Register an agent | "Versioning AI apps" |
| 149 | Model Serving | Endpoints; scaling; latency; Free Edition limits | Deploy an agent endpoint | "Serving LLM apps" |
| 150 | Unity Gateway | Rate limits; usage tracking; guardrails; fallbacks; inference tables | Put the gateway in front · ☁️ A8: route an external model (Azure OpenAI) through Unity Gateway, pay-per-token | "Governing LLM usage" |
| 151 | Databricks Apps | Simple UI (Streamlit/Gradio); authentication | Chat UI for RAG | "Shipping an AI app" |
| 152 | Cost and latency | Caching; smaller models; prompt compression (and why TOON's savings depend on the baseline); batching; routing; costing an agent workflow (runs × steps × tokens × price) | Cut cost 50% at the same quality; compare token counts of pretty JSON, minified JSON, CSV and TOON for one payload | "Reduce LLM cost" |
| 153 | Lab | Deploy RAG v2: gateway + app + monitoring | | |
| 154 | Review + mock | | | LLMOps round |

## Week 23 — Advanced topics and AI system design

🏗️ **System design SD-23:** [Real-time personalisation feature store](system-design/README.md#catalog) (~10 min/day, Mon–Sun)

📚 **Extra:** [visual guides and repos](resources/external-resources.md#week-23-advanced-topics-and-ai-system-design) · [production AI concepts](resources/ai-engineering-production-concepts.md)
| Day | Topic | Concepts | Hands-on | Interview focus |
|---|---|---|---|---|
| 155 | Fine-tune vs RAG vs prompt | Decision framework: prompt → RAG → SFT → CPT; cost and freshness trade-offs (Week 24 goes hands-on) | Decide for 4 scenarios | "When to fine-tune?" |
| 156 | Batch inference at scale | `ai_query` on large tables; throughput; errors; cost | Enrich 100k rows reliably | "LLMs on millions of rows" |
| 157 | AI security and governance | Prompt injection; data exfiltration; PII redaction; permission-aware retrieval; audit | Red-team your RAG | "Secure an enterprise RAG" |
| 158 | Multimodal and documents | Images, tables, OCR pipelines; parse-then-text vs sending page images to a vision model | Parse invoices | "Make PDFs queryable" |
| 159 | AI system design 1 | Framework; enterprise RAG over 10k documents with permissions | Full design | Design round |
| 160 | AI system design 2 | Support agent at scale; LLM batch enrichment pipeline | Two designs | Design round |
| 161 | Review + mock | | | AI design round |

## Week 24 — Model training: CPT, post-training and multimodal LLMs
**Goal:** know how models are adapted after pre-training (continued pre-training, supervised fine-tuning, preference tuning), how multimodal models are built, and how to prove a trained model got better. Build the **training-data pipeline** as a data engineer would, and train small models yourself. *Added in December 2026 from a JD asking for multimodal LLM architectures, CPT, post-training and evaluation ([JD-02](resources/jd-coverage-map.md#jd-02--multimodal-llms-cpt-post-training-and-evaluation-company-not-named)).*

**Where it runs:** Databricks Free Edition has no GPUs, and GPU time doesn't fit the $10/month Azure budget. Data preparation runs on Free Edition; training runs on **small open models (about 100–500M parameters) in a free GPU notebook (Kaggle or Google Colab free tier; check their current quotas)**, with CPU fallbacks for the smallest steps. Databricks' managed option, **Foundation Model Fine-tuning** (formerly Foundation Model Training) under **Databricks Model Training** (formerly Mosaic AI Model Training), is covered as concepts and API walkthrough.

🏗️ **System design SD-24:** [Training-data pipeline for a domain LLM (legal-tech)](system-design/README.md#catalog) (~10 min/day, Mon–Sun)

📚 **Extra:** [JD coverage map](resources/jd-coverage-map.md) · [visual guides and repos](resources/external-resources.md#week-24-model-training-cpt-post-training-and-multimodal-llms) · [production AI concepts: fine-tuning](resources/ai-engineering-production-concepts.md#2-fine-tuning)

| Day | Topic | Concepts | Hands-on | Interview focus |
|---|---|---|---|---|
| 162 | The training stack, end to end | Pre-training → continued pre-training (CPT) → supervised fine-tuning (SFT) → preference tuning; what each changes; compute rule of thumb (≈ 6 × parameters × tokens FLOPs); GPU memory for full fine-tuning vs LoRA vs QLoRA; when *not* to train | Compute-and-memory calculator for 0.5B, 8B and 70B models; set up a free GPU notebook and run a 135M-parameter model | "Walk me through how an LLM is trained", "How much GPU for fine-tuning an 8B model?" |
| 163 | Training data pipelines (the DE part) | Sourcing and licensing; exact and near-duplicate removal (MinHash); quality filters; PII scrubbing; decontamination against eval sets; tokenisation and sequence packing; data mixtures and replay; dataset versioning | Build a CPT corpus in Spark + Delta from this repo's docs: dedup, filter, scrub, token counts, versioned with time travel | "Prepare 1 TB of text for training", "What is data contamination?" |
| 164 | Continued pre-training | Next-token objective on domain text; learning-rate warm-up and re-warming; replay of general data against catastrophic forgetting; perplexity | CPT a small model on the Day 163 corpus; perplexity before/after on held-out domain text **and** general text | "When is CPT worth it?", "Your model forgot general skills" |
| 165 | Supervised fine-tuning with LoRA / QLoRA | Instruction data; chat templates; loss only on answer tokens; LoRA rank, alpha, target modules; QLoRA; merging adapters; overfitting signs | LoRA-SFT a small model to return strict JSON for an extraction task; compare with few-shot prompting of the base model | "Explain LoRA", "SFT vs prompting" |
| 166 | Preference tuning and serving a tuned model | RLHF (reward model + PPO) vs DPO vs RL with verifiable rewards (e.g. GRPO); preference data; reward hacking; Foundation Model Fine-tuning on Databricks; registering a tuned model in Unity Catalog and serving it; reproducibility: tie every model to its data snapshot (Delta version), code commit, pinned environment and config with seeds, logged in MLflow; aim for results inside a known variance band, not bit-for-bit | DPO on a small preference set; log the run and model with MLflow | "RLHF vs DPO", "How would you fine-tune on Databricks?" |
| 167 | Multimodal architectures and model evaluation | Vision encoder (ViT) + projector + LLM; CLIP contrastive training; early vs late fusion; image token cost; model evals: perplexity, benchmarks, regression suites, LLM judges, contamination checks; model eval vs application eval (Week 18) | CLIP zero-shot classification on a few images (CPU); an eval harness comparing base vs CPT vs SFT models from Days 164–165 | "How does a vision-language model work?", "Prove your tuned model is better" |
| 168 | Review + mock | | 15-question quiz, 2 scenarios, 10-question mock (model-training round) | Mixed |

## Week 25 — Project 4: Enterprise knowledge assistant

🏗️ **System design SD-25:** [Data plane for an enterprise knowledge assistant](system-design/README.md#catalog) (~10 min/day, Mon–Sun)

📚 **Extra:** [visual guides and repos](resources/external-resources.md#weeks-2527-project-4-portfolio-mock-sprint)
| Day | Topic | Hands-on |
|---|---|---|
| 169 | Design | Permission-aware ingestion, hybrid retrieval, agent tools (docs + data), evaluation, serving |
| 170 | Ingestion + index | Incremental updates and deletes |
| 171 | Agent | Retrieval + SQL tool, tracing |
| 172 | Evaluation | Iterate with measurements |
| 173 | Deploy | Serving, gateway, app, monitoring |
| 174 | Documentation | README, demo script, post |
| 175 | Review + project defence | |

---

# Phase 3 — Interview readiness (weeks 26–27)

## Week 26 — Portfolio and certifications

🏗️ **System design SD-26:** [Migrating Hadoop/Informatica and Oracle PL/SQL to Azure Databricks](system-design/README.md#catalog) (~10 min/day, Mon–Sun)

📚 **Extra:** [visual guides and repos](resources/external-resources.md#weeks-2527-project-4-portfolio-mock-sprint) · [portfolio advice](resources/field-notes.md#10-market-signals-and-your-portfolio) · [JD coverage map and prep worksheet](resources/jd-coverage-map.md) · [prepare to demonstrate, not just answer](resources/field-notes.md#124-prepare-to-demonstrate-not-just-to-answer) · [volunteering sites for real AI projects](resources/field-notes.md#153-five-volunteering-sites-for-real-ai-project-experience) · [GCCs opening in India (unverified leads)](resources/field-notes.md#154-gccs-opening-in-india-20262027-unverified) · [35 tips for the AI era](resources/field-notes.md#1520-thirty-five-tips-for-junior-engineers-in-the-ai-era) · 🏢 case studies: [CS-13](case-studies/CS-13-meta-ingestion-migration.md)
| Day | Topic | Hands-on |
|---|---|---|
| 176 | Portfolio | Four projects with READMEs, diagrams, results tables · ☁️ A9: a production-style run of Project 1 on Azure jobs compute, for screenshots |
| 177 | Resume and LinkedIn | Quantified bullets; profile; every claim survives two follow-ups ([JD-driven prep](resources/jd-coverage-map.md#jd-driven-interview-prep-worksheet)) |
| 178 | Generative AI Engineer Associate | Exam guide domains; find gaps |
| 179 | Generative AI Engineer Associate | Practice set; weak areas |
| 180 | Legacy migration lab (with SD-26) | Convert an Oracle PL/SQL-style stored procedure (cursor loop + per-row updates) to set-based Spark SQL / PySpark with an AI assistant (Genie Code or Claude Code); review it; prove it with a reconciliation report. Tooling tour: Lakebridge analyzer, converters and reconciler. *(The Data Engineer Associate refresh is Day 97; redo its practice set on Day 188 if needed)* |
| 181 | Story bank | 8 STAR stories mapped to projects; one example per skill for each JD you're applying to |
| 182 | Review + mock | |

## Week 27 — Final mock-interview sprint

🏗️ **System design SD-27:** [Global logistics shipment tracking](system-design/README.md#catalog) (~10 min/day, Mon–Sun)

📚 **Extra:** [visual guides and repos](resources/external-resources.md#weeks-2527-project-4-portfolio-mock-sprint) · [AI-era interviews](resources/field-notes.md#8-interviews-in-the-ai-era)
| Day | Topic |
|---|---|
| 183 | Mock: SQL + PySpark coding |
| 184 | Mock: Spark / Delta / Databricks deep dive |
| 185 | Mock: data system design |
| 186 | Mock: AI engineering + AI system design |
| 187 | Mock: behavioral + project deep dive |
| 188 | Weak-area repair day |
| 189 | Retrospective + next 6-month plan |
