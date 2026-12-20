# Question Bank

These are real questions from recent data engineering interviews (Microsoft, NTT DATA, Azure DE roles and others, 2025–26). Duplicates are merged and grouped by topic.

**Frequency:** ★★★ asked in 4 or more sources · ★★ in 2–3 · ★ in 1
**How to practise:** cover the answer, speak for at most 2 minutes, then compare. Model answers are kept short on purpose. Add one example from your own work to each.

---

## A. SQL ★★★
*Drills: `drills/01_sql_patterns.py` · Patterns: `03-sql-patterns.md`*

**A1. Top 2 highest salaries per department.** ★★★
`DENSE_RANK() OVER (PARTITION BY dept ORDER BY salary DESC)` in a CTE, then filter `rnk <= 2`. Say why you chose `DENSE_RANK`: ties share a rank, and you still get two distinct salary levels.

**A2. Second-highest salary in a table.** ★★★
`SELECT MAX(salary) FROM emp WHERE salary < (SELECT MAX(salary) FROM emp)`, or `DENSE_RANK() = 2`. Mention how you'd handle NULLs and the case where no second salary exists.

**A3. Employees who earn more than their direct manager.** ★★
Self-join: `FROM emp e JOIN emp m ON e.manager_id = m.id WHERE e.salary > m.salary`.

**A4. Detect duplicate records.** ★★★
`GROUP BY <business key> HAVING COUNT(*) > 1`. To keep only one, use `ROW_NUMBER() OVER (PARTITION BY key ORDER BY updated_at DESC) = 1`.

**A5. Users with more than 20 critical orders every week for at least a month.** ★
1) Filter critical orders. 2) Count per user per `date_trunc('week', ts)` and keep counts > 20. 3) Use a gaps-and-islands trick: `week - ROW_NUMBER() * 7 days` gives a constant for each run of consecutive weeks. 4) Group by user and that constant, and keep runs of 4 or more weeks.

**A6. INNER JOIN vs LEFT JOIN, with a project example.** ★★
INNER keeps only matched rows. LEFT keeps every row from the left table. Example: orders LEFT JOIN customers so orders with unknown customers aren't silently lost. Then count the NULL matches as a quality check.

**A7. Handling NULLs in SQL and PySpark.** ★★
SQL: `COALESCE`, `IS NULL`, and remember `NULL = NULL` is unknown, so use `IS NOT DISTINCT FROM`. PySpark: `fillna`, `dropna(subset=)`, `coalesce()`, `eqNullSafe`. Business rule: quarantine null *keys*, default null *measures* only when that is safe.

**A8. What is an index and how does it help?** ★
It's a sorted structure (usually a B-tree) that turns a full scan into a seek. It speeds up reads and slows down writes. Lakehouses have no classic indexes; the equivalents are data skipping, Z-order or liquid clustering, and bloom filters.

**A9. Running total, previous row, rank without gaps.** ★★
`SUM() OVER (ORDER BY d ROWS UNBOUNDED PRECEDING)`, `LAG()`, `DENSE_RANK()`.

---

## B. Python ★★

**B1. Reverse a string without built-ins.** ★
Loop from the end and build the result: `out = ''; for i in range(len(s)-1, -1, -1): out += s[i]`. Mention that slicing `s[::-1]` is what you'd actually use.

**B2. list vs tuple vs dict.** ★★
A list is mutable and ordered (a batch of rows). A tuple is immutable and hashable, so it can be a dict key (e.g. a composite key `(id, date)`). A dict is a key→value lookup with O(1) access (config, mapping tables).

**B3. Parse and flatten nested JSON in PySpark.** ★★
`spark.read.json`, then `col("a.b")` for structs, `explode()` for arrays, and `select("struct.*")`. For unknown depth, recurse over `df.schema` fields.

---

## C. Pipeline design and load patterns ★★★

**C1. Walk me through an end-to-end pipeline you built.** ★★★
Structure: source → ingestion → storage layers → transformations → quality → serving → orchestration and monitoring. Give numbers (volume, latency, SLA) and one problem you solved. *Use your Lab 6 or portfolio project.*

**C2. Full vs incremental load.** ★★★
Full reloads everything: simple, but slow at scale. Incremental loads only new or changed rows, using a watermark column or CDC. Risk: missed deletes and late updates. Fix: CDC, or a periodic full reconcile.

**C3. How does ADF handle incremental loads?** ★★
Use a watermark table. A Lookup activity reads the old and new watermark, a Copy activity filters `WHERE updated_at > @old AND <= @new`, and a stored procedure updates the watermark. Alternatives: built-in CDC (preview features) or tumbling-window triggers.

**C4. Explain idempotency and a real failure caused by its absence.** ★★★
Running the same job twice gives the same result. Failure example: a job that only appended crashed after writing half its data, the rerun appended everything again, and revenue was double-counted. Fix: `MERGE` on a business key, or overwrite the date partition. *Drill: `02_idempotency.py`.*

**C5. Backfill without affecting production loads.** ★★
Use a separate job or cluster, process partition by partition with idempotent writes, cap concurrency, and run off-peak. Write to a staging table first and swap it in, or rely on Delta's atomic commits.

**C6. Design a data lake vs a data warehouse; when do you use each?** ★★
A lake holds cheap files of any shape (schema-on-read), good for ML and raw data. A warehouse is structured and fast for SQL and BI. A lakehouse (Delta/Iceberg) puts ACID and warehouse performance on top of lake storage, which is the default choice today.

**C7. Batch vs streaming, with real examples.** ★★
Batch: nightly finance close, daily reports. Streaming: fraud detection, live inventory, WhatsApp delivery receipts. Choose by latency need × cost × complexity. Micro-batch sits in between.

**C8. OLAP vs OLTP; where does data engineering fit?** ★★
OLTP: many small transactional writes, normalised (Postgres). OLAP: large analytical scans, columnar, denormalised. Data engineering moves and reshapes data from OLTP to OLAP.

**C9. Ingest PDFs and images and make them queryable.** ★
Land the binaries in object storage with a metadata table (path, hash, source). Extract text with OCR or a parser, and images with captioning or a vision model. Chunk, embed, and store in a vector index plus a Delta table of extracted fields. Then you can query by SQL and by semantic search. *(Databricks: `ai_parse_document`, Vector Search.)*

---

## D. Modelling ★★★

**D1. SCD Type 1 vs Type 2, with a business case.** ★★★
Type 1 overwrites, e.g. fixing a typo in a customer name. Type 2 adds a new row with `valid_from`, `valid_to` and `is_current`, e.g. a customer moving city, where sales must be attributed to the city at the time of sale.

**D2. Implement SCD2 in Spark / at high scale (Type 1 and 2).** ★★★
Delta `MERGE`: close the current row when tracked columns change (compare a hash of them), and insert the new version. In DLT/Lakeflow, `apply_changes(... stored_as_scd_type=2)` (now `create_auto_cdc_flow`). At scale: MERGE only the changed keys, cluster on the key, and handle out-of-order updates with `sequence_by`. *Drill: `03_scd2.py`.*

**D3. Star vs snowflake schema, with an example.** ★★
Star: one fact table (sales) and denormalised dimensions (product, customer, date), so fewer joins and faster BI. Snowflake: dimensions normalised into sub-tables (product → category), which saves storage but adds joins. Default to star.

**D4. Design a sales fact table with product and customer dimensions.** ★★
Grain: one row per order line. Keys: `date_key`, `product_key`, `customer_key` (surrogates). Measures: qty, price, discount, amount. Customer is SCD2. Add an unknown member (-1) for late-arriving dimensions.

**D5. Data model for large logs: fast writes, moderately fast reads.** ★
Append-only Delta, partitioned by date (or liquid-clustered on `event_date, service`), small writes compacted by OPTIMIZE, a raw JSON column plus a few promoted columns for filtering, and TTL / archive for cold data.

---

## E. Spark and performance ★★★
*Deep dive: `04-spark-delta-performance.md`*

**E1. Optimise a slow Spark job.** ★★★
Measure first with the Spark UI (look for the slowest stage, spill and skew). Then check in order: data layout (file count and size, pruning) → shuffles (filter early, broadcast small tables) → skew (AQE, salting) → UDFs (replace with built-ins) → partition count → caching → cluster size last.

**E2. Narrow vs wide transformations.** ★★
Narrow: each output partition depends on one input partition (`filter`, `select`, `map`), so no shuffle. Wide: data moves between partitions (`groupBy`, `join`, `distinct`, `repartition`), so a shuffle creates a stage boundary.

**E3. Join strategies and when to use each.** ★★
Broadcast hash join (one side small), sort-merge join (both large; Spark's default), shuffle hash join (medium size, unsorted). AQE can switch strategy at runtime.

**E4. Join a 2 TB table with a 200 MB table.** ★★
Broadcast the 200 MB side: raise `spark.sql.autoBroadcastJoinThreshold` or use a `broadcast()` hint. Filter and select columns on the large side first.

**E5. Data skew: what it is and how you handle it.** ★★★
A few keys hold most of the rows, so one task runs for ages. Fixes: AQE skew join, salting (add a random suffix to the hot key on the big side and replicate the small side), isolating hot keys, or pre-aggregating.

**E6. Partitioning vs bucketing.** ★★
Partitioning splits data into folders by column value (good for date filters; bad for high cardinality, which creates tiny files). Bucketing hashes rows into a fixed number of files per key and avoids shuffles on joins. In Delta, prefer liquid clustering over both.

**E7. Partitioning strategies to avoid skew.** ★★
Use low-cardinality, evenly distributed partition columns (date, not user_id). Use hash partitioning for even spread, and range partitioning for ordered data. Watch file sizes (aim for 128 MB–1 GB).

**E8. A batch job takes 3x longer than usual. Find the bottleneck.** ★★
Compare with a previous good run: input volume, skewed keys, file count (small files), changes in the plan (`EXPLAIN`), spill, cluster or spot node loss, and upstream changes.

**E9. Join two huge datasets that don't fit in memory.** ★
Spark handles this with sort-merge join and spill. Help it: filter and project first, pre-partition or cluster both sides on the join key, increase shuffle partitions, and enable AQE.

---

## F. Delta Lake / lakehouse ★★★

**F1. What is Delta Lake and why is it better than Parquet?** ★★★
Parquet files plus a transaction log (`_delta_log`). That adds ACID transactions, MERGE/UPDATE/DELETE, schema enforcement and evolution, time travel, and data skipping statistics. Plain Parquet has none of these.

**F2. A billion-row Delta table returns 10 rows slowly.** ★★
It's reading thousands of files. Liquid-cluster on the filter column (`CLUSTER BY (event_time)`) and run `OPTIMIZE`. Keep the column within the first 32 columns so it gets statistics. Don't wrap it in `CAST()`. Then check pruned vs total files in the query profile.

**F3. Does Photon fix slow tables?** ★
No. Photon speeds up compute, but if the bottleneck is file layout (tiny files, wrong partitions, full-table MERGE) it just burns money faster. Fix storage first.

**F4. Hive external vs managed tables.** ★★
Managed: the metastore owns data and metadata, and `DROP` deletes the files. External: you own the location, and `DROP` only removes metadata. In Unity Catalog the same split applies, and managed tables get auto-optimisation.

**F5. Time travel and recovery.** ★
`SELECT ... VERSION AS OF n`; `RESTORE TABLE t TO VERSION AS OF n` after a bad write. Retention is controlled by `VACUUM`.

---

## G. Schema evolution ★★★

**G1. A producer adds a column unexpectedly. What happens, and how do you manage it?** ★★★
Delta enforces the schema by default, so the write fails. Options: `mergeSchema=true` to evolve additively, or Auto Loader `schemaEvolutionMode` (`addNewColumns` / `rescue`). Unexpected fields go to `_rescued_data`. Alert on drift. Type changes or dropped columns need a contract or versioned schema.

**G2. Schema evolution with Avro / Parquet / JSON.** ★★
Avro: a schema registry with compatibility rules (backward/forward). Parquet: per-file schema, so merge on read. JSON: no schema, so infer carefully and pin it explicitly in Silver.

**G3. A downstream system fails because of schema changes.** ★
Use data contracts (agreed schema plus a CI check), additive-only changes, versioned views as the consumer interface, and a deprecation window.

---

## H. Streaming and late data ★★★

**H1. Late-arriving / out-of-order events.** ★★★
Streaming: watermarks plus allowed lateness. Batch: rolling lookback with idempotent MERGE. Audit: a bitemporal model. See `01` §7 and `drills/04_late_data.py`.

**H2. Late-arriving data in Databricks specifically.** ★★
`withWatermark("event_time", "2 hours")` with windowed aggregations in Structured Streaming. In Lakeflow, `apply_changes` with `sequence_by` handles out-of-order CDC. In batch, use lookback-window MERGE.

**H3. Near-real-time ingestion for millions of events per minute.** ★★
Kafka / Event Hubs (partitioned by key) → Structured Streaming / Lakeflow → Delta Bronze, with checkpoints and Auto-scaling. Monitor consumer lag. See `06` design 1.

**H4. Kafka vs Kinesis vs Pub/Sub.** ★
Choose mostly by cloud: Kafka is portable, has the richest ecosystem and replay; Kinesis is AWS-native with shard limits; Pub/Sub is GCP, serverless, and makes no global ordering guarantees.

**H5. Delayed Kafka messages: how do you troubleshoot?** ★
Check consumer lag per partition, rebalances, slow processing (batch time > trigger interval), partition skew, and broker health or retention. Scale consumers up to the partition count.

**H6. Duplicates in a streaming pipeline.** ★★
`dropDuplicatesWithinWatermark(["event_id"])`, or MERGE on event_id in the sink.

---

## I. Data quality ★★★

**I1. How do you ensure data quality and validation?** ★★★
Layered checks: schema at ingest; nulls, ranges and uniqueness in Silver (DLT expectations: warn, drop or fail); referential integrity; freshness; volume anomalies; and reconciliation against the source. Quarantine bad rows; don't silently drop them.

**I2. Design a framework for freshness, uniqueness, null rates and drift.** ★★
A config-driven rules table (table, check, threshold, severity), a check runner after each load, results stored in a quality table, and dashboards plus alerts. Fail the pipeline on critical rules and warn on the rest. *Drill: `05_data_quality.py`.*

**I3. Duplicates found in production. Handle and prevent them.** ★★★
Contain: stop downstream jobs and find the scope with `GROUP BY key HAVING COUNT > 1`. Fix: dedupe with `ROW_NUMBER`. Root-cause: a rerun without idempotency, an at-least-once source, or a join fan-out. Prevent: MERGE on keys plus a uniqueness test.

**I4. An hourly pipeline shows duplicates downstream. Debug step by step.** ★★
See `05-scenarios.md` §2.

---

## J. Orchestration and reliability ★★

**J1. Design monitoring for data pipelines.** ★★
Four signals: run status and duration, freshness, volume, and quality results. Plus cost. Alert on SLA risk, not only on failure. Track lineage for impact analysis.

**J2. A pipeline fails during peak business hours.** ★★
Communicate first (who's affected, ETA), check whether a safe rerun is possible (idempotent?), apply a quick fix or roll back, then do the root cause and a postmortem.

**J3. Ensure reliability in production.** ★★
Idempotent tasks, retries with backoff, timeouts, checkpoints, a concurrency limit of 1, alerts, runbooks, and CI tests on pipeline code.

---

## K. Azure ★★

**K1. ADLS Gen2 vs Blob Storage.** ★★
ADLS Gen2 is Blob storage with a *hierarchical namespace*: real directories, atomic renames and POSIX-style ACLs. That makes it the right choice for analytics engines.

**K2. A cost-efficient pipeline with ADF + Databricks + ADLS.** ★★
ADF for orchestration and simple copies. Databricks job clusters or serverless for transforms, with auto-terminate. ADLS lifecycle tiers. Incremental loads only. Photon only where compute-bound.

**K3. Managed identity in ADF.** ★
ADF authenticates to ADLS with an Azure AD identity, so there are no keys or secrets to rotate. Grant the Storage Blob Data Contributor role.

---

## L. Governance and security ★★

**L1. Secure PII in a data lake and stay compliant.** ★★
Classify and tag PII, mask or tokenize it in Silver, encrypt at rest and in transit, use least-privilege access, audit logs, and retention / right-to-delete processes (Delta `DELETE` + `VACUUM`).

**L2. Row-level access control in a lakehouse.** ★★
Unity Catalog row filters and column masks (functions attached to tables), or dynamic views using `current_user()` / `is_member()`.

**L3. Multi-cloud (AWS + Azure) data access, secure and cost-effective.** ★
Keep data in one place and share it rather than copying (Delta Sharing). Use a central catalog, private networking, and federated identity. Watch egress costs.

---

## M. System design ★★
See `06-system-design.md`: real-time transactions, a cloud migration, multi-cloud, logs, and unstructured documents.

**M1. Migrate a large on-prem warehouse to the cloud: plan it.** ★
Assess (inventory, dependencies, usage) → choose a target and pattern (lift-and-shift vs re-architect) → migrate in waves, starting with low-risk marts → run both in parallel with reconciliation → cut over → decommission.

---

## N. Behavioral ★★★
See `07-behavioral.md`.
- A production issue you handled under pressure / faced and fixed
- Explaining technical problems to non-technical people
- Tight deadlines and multiple stakeholders; conflicting priorities
- A client with unrealistic timelines
- Why this company?

---

## O. Rapid-fire (aim for 30 seconds each)
1. What makes a write idempotent?
2. `RANK` vs `DENSE_RANK` vs `ROW_NUMBER`?
3. `repartition` vs `coalesce`?
4. What does `OPTIMIZE` do? And `VACUUM`?
5. What is a watermark?
6. Why is bronze not transformed?
7. What happens on `DROP TABLE` for a managed vs an external table?
8. When does Spark broadcast automatically?
9. What is AQE?
10. Expectations: warn vs drop vs fail, one use case each.
11. What is a surrogate key and why use one?
12. What does `sequence_by` do in `apply_changes`?
