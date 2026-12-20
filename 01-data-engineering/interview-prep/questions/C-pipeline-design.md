# C. Pipeline design and load patterns ★★★

[← Question bank](../02-question-bank.md) · Concepts: [01 §1, §10, §12](../01-concepts-cheatsheet.md) · Drill: [02_idempotency.py](../drills/02_idempotency.py)

---

### C1. Explain an end-to-end data pipeline you worked on (from ingestion to reporting). ★★★

**Short answer:** walk the data's path in order (source → ingestion → storage layers → transformations → quality → serving → orchestration and monitoring), with numbers at each step and one real problem you solved.

**A template, filled in with the Lab 6 / portfolio pipeline (swap in your own details):**

> "I built a wine pricing and inventory pipeline on Databricks.
> **Sources:** a product catalogue CSV (~10k rows, batch) and daily price-update files (streaming, a few hundred rows a day).
> **Ingestion:** Auto Loader picks up new price files from a Unity Catalog volume, processing each file exactly once using checkpoints.
> **Bronze:** raw data stored as-is in Delta, plus `ingestion_time` and source file name for traceability.
> **Silver:** cleaned text, deduplicated, typed. Expectations drop rows with null names and *fail* the pipeline on a bad price, because a wrong price would corrupt everything downstream.
> **Gold:** SCD Type 1 table of current prices and an SCD Type 2 price history using `apply_changes`, sequenced by effective date, so out-of-order files are handled.
> **Serving:** a dashboard of price movements by region.
> **Operations:** a scheduled Lakeflow job with retries and alerts. Writes are idempotent, so reruns are safe.
> **A problem I solved:** price files sometimes arrived late and out of order; sequencing the CDC by `effective_date` instead of arrival time fixed the history."

**What interviewers are checking:** do you know *why* each choice was made, can you give numbers (volume, latency, SLA), and do you mention failure handling? Prepare a 2-minute version and a 10-minute deep-dive.

---

### C2. Full load vs incremental load: when do you use each? ★★★

**Short answer:** a full load reloads the whole source every run. It's simple and self-correcting, but slow and costly at scale. An incremental load moves only new or changed rows using a watermark column or CDC. It's fast and cheap, but needs care with deletes, late updates and reruns.

**Example:**

| Table | Size | Daily change | Choice | Why |
|---|---|---|---|---|
| `country_codes` | 250 rows | almost none | Full | Trivial size; zero risk of drift |
| `products` | 50k rows | ~200 | Full (or incremental) | Still small; full keeps deletes correct |
| `orders` | 200M rows | ~300k new | Incremental on `created_at` | A full reload would take hours |
| `customers` | 10M rows | updates + deletes | CDC | Needs deletes; `updated_at` isn't reliable |

**Incremental done right:**
```sql
-- read the saved watermark, e.g. '2026-01-14 23:59:59'
SELECT * FROM src.orders
WHERE updated_at >  :last_watermark
  AND updated_at <= :this_run_upper_bound;
-- write with MERGE (idempotent), and only then save :this_run_upper_bound as the new watermark
```

**Follow-ups:**
- *"How does incremental handle deletes?"* It doesn't, unless the source uses soft deletes (an `is_deleted` flag) or you use CDC. A weekly full reconciliation (compare keys) catches drift.
- *"What about rows updated without changing `updated_at`?"* That's a source bug. Detect it with periodic hash comparison, or move to CDC.

---

### C3. How does Azure Data Factory handle incremental loads? ★★

**Short answer:** with the watermark pattern. A Lookup activity reads the old watermark and the new maximum, a Copy activity copies rows between them, and a Stored Procedure (or script) activity saves the new watermark. For SQL Server sources, ADF can also use native CDC.

**Example pipeline:**
```mermaid
flowchart LR
    L1[Lookup: old watermark<br/>from control table] --> C
    L2[Lookup: new max<br/>SELECT MAX updated_at FROM src] --> C
    C[Copy activity<br/>WHERE updated_at > old AND <= new] --> S[Stored proc:<br/>update watermark = new]
```
The Copy activity's source query uses dynamic content:
```
SELECT * FROM dbo.orders
WHERE updated_at > '@{activity('OldWatermark').output.firstRow.value}'
  AND updated_at <= '@{activity('NewWatermark').output.firstRow.maxval}'
```
**Explanation:** the watermark is updated only if Copy succeeds (ADF's success dependency), so a failed run is simply retried over the same window. Make the sink idempotent too: copy into a staging table and MERGE, so a rerun after a *partial* copy can't duplicate rows.

**Other options worth naming:** tumbling window triggers (each run gets a fixed time slice as parameters, which is good for backfills), the "Copy new files only by LastModifiedDate" option for file sources, and Change Data Capture resources in ADF.

---

### C4. Explain idempotency in data pipelines. Give a real scenario where its absence caused a failure. ★★★

**Short answer:** a pipeline step is idempotent if running it twice with the same input gives the same result as running it once. This matters because retries and reruns *will* happen.

**The failure scenario** (the "revenue jumped 40%" interview question):
1. The daily job appends one day of orders to `fact_orders`, row by row, without a transaction.
2. It crashes after writing 4 of 5 rows (cluster lost).
3. On-call reruns it. It appends all 5 rows again.
4. Result: 4 orders exist twice and revenue reads 1,400 instead of 1,000 (+40%).

[Drill 2](../drills/02_idempotency.py) reproduces this exactly:
```
=== 1. Append-only load, crash, then rerun
   run failed: cluster lost | revenue now 900.0
   after rerun revenue = 1400.0 (expected 1000)
   -> +40%: the 4 rows from the failed run are now duplicated
```

**Fixes:**
- **Replace the slice** you're loading, atomically: Delta `replaceWhere "order_date = '2026-01-15'"`, or `DELETE` + `INSERT` in one transaction.
- **MERGE on the business key:** `ON t.order_id = s.order_id`, so existing rows are updated, not duplicated.
- **Guardrails:** a uniqueness test on `order_id`, and reconciliation of daily totals against the source.

**Follow-up:** *"Is `INSERT OVERWRITE` of a whole table idempotent?"* Yes, but it's expensive and dangerous if the input is incomplete: you'd replace good data with a partial set. Overwrite only the partition you're loading.

---

### C5. How do you backfill data without affecting current production loads? ★★

**Short answer:** run the backfill as a separate, throttled job that processes one partition at a time with idempotent writes, on separate compute, off-peak, and validate each slice before it's visible.

**Example plan for backfilling 2 years of `fact_orders` after a logic fix:**
1. **Isolate compute:** a separate job cluster (or serverless job) so production jobs aren't starved.
2. **Chunk:** loop over months (24 chunks). Each chunk uses `replaceWhere "order_month = '2025-03'"`, so a rerun of any chunk is safe.
3. **Control table:** record each chunk's status (pending / running / done / failed), so the backfill can resume where it stopped.
4. **Avoid collisions:** production writes only the current day; the backfill never touches the last 3 days. Delta's optimistic concurrency handles writes to separate partitions safely.
5. **Validate:** compare row counts and sums per month, old vs new, before swapping. Or write to `fact_orders_v2` and swap views once everything checks out.
6. **Communicate:** dashboards may change. Tell stakeholders which months are being restated.

---

### C6. How do you design a data lake vs a data warehouse, and when would you use each? ★★

**Short answer:** a **data lake** stores raw files of any type cheaply in object storage, with schema applied when reading. It's good for raw history, ML and unstructured data. A **warehouse** stores structured, modelled tables with schema enforced on write and fast SQL. It's good for BI. A **lakehouse** (Delta / Iceberg) adds warehouse features (ACID, schema enforcement, fast SQL, governance) on top of lake storage, and is the default choice today.

| | Data lake | Warehouse | Lakehouse |
|---|---|---|---|
| Storage | Files (S3 / ADLS) | Proprietary | Open formats on S3 / ADLS |
| Schema | On read | On write | Enforced, evolvable |
| Transactions | None | Full | Full (Delta log) |
| Data types | Anything | Tables | Tables + files |
| Main risk | "Data swamp" | Cost, lock-in, poor fit for ML | Needs layout discipline |

**Example answer for a retail company:** "Raw POS files, clickstream JSON and product images land in the lake (Bronze). Cleaned, conformed tables (Silver) and star-schema marts (Gold) live in Delta on the same storage. BI connects through Databricks SQL, and data scientists read the same Silver tables for ML. One copy of the data, governed by Unity Catalog. I'd add a separate warehouse only if the company had already standardised on one for BI."

---

### C7. What are the differences between batch and streaming pipelines? Give real examples. ★★

**Short answer:** batch processes a bounded chunk of data on a schedule (minutes to hours of latency). Streaming processes an unbounded flow continuously (seconds). Choose by *the business need for freshness*, against cost and complexity.

| | Batch | Streaming |
|---|---|---|
| Data | Bounded (yesterday's files) | Unbounded (events keep coming) |
| Latency | Minutes to hours | Seconds |
| Complexity | Lower | State, watermarks, late events, exactly-once |
| Cost | Compute only while running | Always-on compute (unless micro-batch with `availableNow`) |
| Examples | Nightly finance close, daily sales report, monthly billing | Fraud detection, live delivery tracking, WhatsApp delivery/read receipts |

**A middle ground worth naming:** incremental batch with streaming APIs. `trigger(availableNow=True)` processes everything new and stops, so you get streaming's exactly-once bookkeeping at batch cost. Lab 3's streaming table works this way.

**Follow-up:** *"The business wants a 'real-time' dashboard. What do you ask?"* "How fresh is fresh enough, and what decision changes because of it?" Often 15 minutes is enough, and a scheduled micro-batch is far cheaper than true streaming.

---

### C8. What is the difference between OLAP and OLTP databases, and where does data engineering fit? ★★

**Short answer:** OLTP systems run the business: many small, fast reads and writes of single rows (placing an order). OLAP systems analyse the business: few, large queries scanning millions of rows (revenue by region per month). Data engineering moves data from OLTP to OLAP and reshapes it along the way.

| | OLTP | OLAP |
|---|---|---|
| Example | Postgres behind the order app | Databricks SQL, Snowflake, BigQuery |
| Query | `UPDATE orders SET status='paid' WHERE id=42` | `SELECT region, SUM(amount) … GROUP BY region` |
| Storage | Row-based, normalised (3NF) | Columnar, denormalised (star schema) |
| Optimised for | Concurrency, integrity | Scans, aggregations |

**Why not just run analytics on the OLTP database?** Heavy scans slow down the live application, history is often overwritten, and data from other systems isn't there. Hence: CDC from OLTP → Bronze → Silver → Gold star schema.

---

### C9. If you're asked to ingest PDF and image files into your pipeline and make them queryable, how would you design it? ★

**Short answer:** store the binary files with a metadata table, extract text and structured fields with parsers or AI models, then serve two ways: structured fields through SQL, and full content through vector search.

**Example: supplier invoices (PDFs) and product photos:**
```mermaid
flowchart LR
    A[Upload / email / SFTP] --> B[Bronze: files in a volume<br/>+ metadata table: path, hash, source, received_at]
    B --> C[Parse: OCR / layout parser<br/>e.g. ai_parse_document]
    C --> D[Silver: invoice_header, invoice_lines<br/>vendor, date, total, line items]
    C --> E[Chunk + embed text]
    E --> F[Vector index]
    D --> G[SQL / BI: spend by vendor]
    F --> H[Semantic search / RAG:<br/>'invoices mentioning late fees']
```
**Key design points:**
- The **hash** column deduplicates re-sent files, and the metadata table makes every file traceable.
- **Version the extraction** (`parser_version`): when a better model comes out, reprocess from Bronze and compare.
- **Quality:** validate extracted totals (line items sum to header total) and send low-confidence extractions to human review.
- **Images:** generate captions or tags with a vision model and store them as text fields, so they're searchable.
- **PII:** invoices contain bank details; mask them in Silver.
