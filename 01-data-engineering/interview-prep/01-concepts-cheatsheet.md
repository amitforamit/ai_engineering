# Data Engineering Concepts, Explained

There are two ways to use this page:
- **Quick revision:** read only the **summary table** at the top of each section. Each row is one "problem → fix" pair.
- **Learning:** read the explanations and examples under each table. Each concept answers *what it is*, *why it exists*, and *what it looks like in practice*.

For interview questions on each area, see the [question bank](02-question-bank.md). For hands-on practice, see the [drills](drills/README.md).

---

## 1. Ingestion: getting data in

| Problem | Fix | Why it works |
|---|---|---|
| Row-level changes in a source database | CDC (change data capture) | Read the DB's change log instead of re-scanning whole tables |
| First load of a new source | Full snapshot, then switch to incremental | The snapshot sets a baseline; deltas keep it current |
| Daily loads of a growing table | Track a high-water mark | Each run starts exactly where the last ended |
| Large API responses | Pagination | Bounded memory; resumable after failure |
| API rate limits | Throttling + retry with backoff | Stay under quota; survive temporary 429 errors |
| Traffic spikes | Buffer in a queue (Kafka, Event Hubs) | Producers and consumers run at their own speed |
| Files landing in cloud storage | Auto Loader / file-arrival triggers | Processes each new file once and remembers what it has seen |

### 1.1 Full load vs incremental load vs CDC
**What:** a *full load* copies the whole source table every run. An *incremental load* copies only rows added or changed since the last run. *CDC* reads the database's own transaction log to get every insert, update **and delete**.

**Example:** a `customers` table with 10 million rows, of which about 5,000 change per day.
- Full load: 10M rows a day. Simple, and it fixes itself (any missed change is picked up tomorrow), but slow and expensive.
- Incremental with a watermark:
  ```sql
  SELECT * FROM customers
  WHERE updated_at >  '2026-01-14 23:59:59'   -- last saved watermark
    AND updated_at <= '2026-01-15 23:59:59';  -- this run's upper bound
  ```
  About 5,000 rows. Fast, but it **misses deletes** (a deleted row has no `updated_at`) and misses rows whose `updated_at` wasn't changed by a buggy application.
- CDC (e.g. Debezium on MySQL/Postgres, or SQL Server CDC): each change arrives as an event `{op: "u", before: {...}, after: {...}, ts: ...}`, deletes included.

**Rule of thumb:** a full load for small tables (under about 1M rows) or when correctness matters more than cost; incremental for large append-mostly tables; CDC when you need deletes or near-real-time.

### 1.2 High-water mark (watermark table)
**What:** a small control table that stores "how far did the last successful run get?".

**Example:**

| source_table | last_value | updated_at |
|---|---|---|
| sales.orders | 2026-01-15 23:59:59 | 2026-01-16 00:12 |

Each run: (1) read `last_value`, (2) compute the new upper bound (e.g. `MAX(updated_at)` in the source), (3) copy rows between the two, (4) **only after the copy succeeds**, update `last_value`. If step 3 fails, the watermark doesn't move, so the next run retries the same window. Combine this with an idempotent write (section 10) so a retry can't create duplicates.

**Pitfall:** use `>` for the lower bound and `<=` for the upper. Using `>=` reprocesses the boundary rows every time.

### 1.3 Pagination, throttling and backoff (APIs)
**Example:** a CRM API returns at most 100 records per call and allows 10 calls per second.
```python
import time, requests

def fetch_all(url, token):
    page, rows = 1, []
    while True:
        for attempt in range(5):                       # retry with exponential backoff
            r = requests.get(url, params={"page": page, "per_page": 100},
                             headers={"Authorization": f"Bearer {token}"}, timeout=30)
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(2 ** attempt)                # 1s, 2s, 4s, 8s, 16s
                continue
            r.raise_for_status()
            break
        else:
            raise RuntimeError(f"page {page} failed after retries")
        batch = r.json()["data"]
        if not batch:
            return rows
        rows.extend(batch)
        page += 1
        time.sleep(0.1)                                 # throttle: max ~10 calls/second
```
**Why backoff:** if the API is overloaded, retrying immediately makes it worse. Waiting longer each time gives it room to recover. Only retry *retryable* errors (429, 5xx, timeouts). A 400 or 401 won't fix itself.

### 1.4 Queues for traffic spikes
**What:** a durable buffer between the systems that produce events and the systems that process them.

**Example:** a WhatsApp campaign sends 200,000 messages in 10 minutes, and delivery webhooks arrive at 300/second, while your processing job handles 100/second. Without a buffer, webhooks time out and are lost. With Kafka or Event Hubs, the webhook receiver just writes each event to a topic (which takes milliseconds), and the processor catches up over the next 20 minutes. Nothing is lost, and **consumer lag** (how far behind it is) becomes the metric you watch.

### 1.5 Auto Loader (incremental file ingestion)
**What:** Databricks' way to pick up new files from cloud storage exactly once. It keeps a checkpoint of which files it has already processed.
```python
(spark.readStream.format("cloudFiles")
   .option("cloudFiles.format", "csv")
   .option("cloudFiles.schemaLocation", "/Volumes/workspace/default/raw/_schemas/orders")
   .load("/Volumes/workspace/default/raw/orders/")
 .writeStream
   .option("checkpointLocation", "/Volumes/workspace/default/raw/_checkpoints/orders")
   .trigger(availableNow=True)           # process everything new, then stop (batch-style)
   .toTable("workspace.default.bronze_orders"))
```
Run it today and it loads 10 files. Upload 2 more tomorrow and run again: it loads **only the 2 new files**. This is what Lab 3 demonstrates.

---

## 2. Storage: how data is kept

| Problem | Fix | Why it works |
|---|---|---|
| Analytic queries read few columns | Columnar formats (Parquet, Delta) | Reads only the needed columns; compresses well |
| Need to reprocess when logic changes | Keep raw data immutable (Bronze) | You can always rebuild from the original |
| Thousands of tiny files | Compact (`OPTIMIZE`) | Fewer files means less metadata work per query |
| Queries filter on a column | Cluster (or partition) on it | The engine skips files that can't match |
| Need ACID, MERGE, time travel on a lake | Delta Lake / Iceberg | A transaction log on top of Parquet |
| Old data rarely read | Archive to a cheaper tier | Same data, lower cost |

### 2.1 Row vs columnar storage
**What:** row formats (CSV, a Postgres table) store each record together. Columnar formats (Parquet) store each *column* together.

**Example:** a 100-column, 1-billion-row `events` table, and the query `SELECT AVG(amount) FROM events WHERE country = 'IN'`.
- CSV: reads all 100 columns of every row, roughly the whole file.
- Parquet: reads only `amount` and `country`, about 2% of the data. Each column also compresses well, because similar values sit together (`IN, IN, IN, US...`). Parquet also stores min/max values per chunk, so whole chunks with no `'IN'` are skipped.

### 2.2 Parquet vs Delta Lake
**What:** Delta = Parquet data files + a `_delta_log/` folder of JSON commit files describing which files make up the table at each version.
```
orders/
├── _delta_log/
│   ├── 00000000000000000000.json   ← version 0: add part-000.parquet, part-001.parquet
│   └── 00000000000000000001.json   ← version 1: remove part-001, add part-002 (an UPDATE)
├── part-000.parquet
├── part-001.parquet
└── part-002.parquet
```
**What the log gives you:**
- **Atomic writes:** a job that crashes halfway never writes its commit file, so readers never see half-written data.
- **UPDATE / DELETE / MERGE:** rewrite the affected files and record the swap in one commit.
- **Time travel:** `SELECT * FROM orders VERSION AS OF 0` reads the old file list.
- **Schema enforcement:** a write with an unexpected column fails instead of silently corrupting the table.
- **Statistics for skipping:** min/max per file for the first 32 columns.

With plain Parquet, a crashed job leaves partial files that readers *will* see, and there's no MERGE and no rollback.

### 2.3 Small files and OPTIMIZE
**Example:** a streaming job writes every minute, which is 1,440 files a day and 525,000 files a year, each about 1 MB. Each query first has to list and open hundreds of thousands of files, and the metadata work outweighs the actual reading.
```sql
OPTIMIZE workspace.default.events;          -- rewrites small files into ~1 GB files
```
After OPTIMIZE, the same data might live in 500 files. Databricks can do this automatically (auto-compaction, predictive optimisation).

### 2.4 Partitioning vs liquid clustering
**Partitioning** splits the table into folders by a column value: `events/event_date=2026-01-15/part-0.parquet`. A query with `WHERE event_date = '2026-01-15'` reads one folder. It's good for a low-cardinality column that every query filters on. It's **bad** for high-cardinality columns: partitioning by `user_id` creates millions of tiny folders.

**Liquid clustering** (the modern Delta default) physically groups rows with similar values into the same files, without folders, and you can change the clustering keys later.
```sql
CREATE TABLE events (event_time TIMESTAMP, user_id BIGINT, country STRING, amount DOUBLE)
CLUSTER BY (event_time, country);
```
**Rule of thumb:** use liquid clustering for new tables. Partition only very large tables with an obvious date filter.

### 2.5 Keep raw data immutable
**Example:** you discover the Silver layer converted timestamps with the wrong timezone for 3 months. Because Bronze kept the original data untouched, you fix the code and rebuild Silver and Gold from Bronze. If you had overwritten the raw data during cleaning, the correct values would be gone for good.

---

## 3. Modelling: shaping data for use

| Problem | Fix |
|---|---|
| Need history of changes | SCD Type 2: a new row per change with validity dates |
| Only the latest value matters | SCD Type 1: overwrite in place |
| Designing a fact table | Define the grain first ("one row per …") |
| Fact rows reference a dimension that doesn't exist yet | "Unknown" member row (key −1) |
| Many-to-many relationship | Bridge table |
| Same ID used by two source systems | Include the source in the key, or use a surrogate key |
| Reporting performance | Star schema |

### 3.1 Facts, dimensions and grain
**What:** a **fact table** records events with numbers you add up (order lines: quantity, amount). A **dimension table** describes the things involved (customer, product, date). The **grain** is the exact meaning of one fact row.

**Example: star schema for sales**
```mermaid
erDiagram
    FACT_SALES }o--|| DIM_DATE : date_key
    FACT_SALES }o--|| DIM_CUSTOMER : customer_key
    FACT_SALES }o--|| DIM_PRODUCT : product_key
    FACT_SALES {
        int date_key
        int customer_key
        int product_key
        int quantity
        decimal amount
    }
    DIM_CUSTOMER {
        int customer_key
        string customer_id
        string city
        date valid_from
        date valid_to
    }
```
Grain: **one row per order line**. Writing that sentence down first prevents the most common modelling bug: mixing order-level values (shipping fee) and line-level values (item price) in the same table, which double-counts the shipping fee.

### 3.2 SCD Type 1 vs Type 2
Customer Amit moves from Pune to Bengaluru on 1 Feb.

**Type 1 (overwrite):**

| customer_id | name | city |
|---|---|---|
| 1 | Amit | Bengaluru |

History is lost. January's sales now appear under Bengaluru.

**Type 2 (new version):**

| sk | customer_id | city | valid_from | valid_to | is_current |
|---|---|---|---|---|---|
| 1 | 1 | Pune | 2026-01-01 | 2026-01-31 | false |
| 3 | 1 | Bengaluru | 2026-02-01 | 9999-12-31 | true |

January's sales join to the Pune version (`sale_date BETWEEN valid_from AND valid_to`), February's to Bengaluru.

**When to use which:** Type 1 for corrections (a typo in a name) and attributes nobody reports on historically. Type 2 when the business asks "what was it *at the time*?" (region, segment, price, manager). Runnable: [drill 3](drills/03_scd2.py). In Lakeflow: `apply_changes(..., stored_as_scd_type=2)`.

### 3.3 Surrogate keys and the unknown member
**Surrogate key:** a meaningless integer (`sk`) generated by the warehouse, separate from the source's business key (`customer_id`). It's needed for SCD2 (one customer has several rows) and when two sources reuse the same IDs (customer 42 in the CRM is not customer 42 in billing).

**Unknown member:** an order arrives for customer 999 before customer 999's record does (a *late-arriving dimension*). An inner join to `dim_customer` would silently drop the sale, so revenue is understated. Instead, put a row with `customer_key = -1, name = 'Unknown'` in the dimension and point unmatched facts at it. Revenue stays correct, and a data-quality check counts how many facts point to −1, then re-points them once the real customer arrives.

### 3.4 Star vs snowflake
**Star:** dimensions are wide and denormalised (`dim_product` holds product, category and department in one table), so you need one join per dimension. **Snowflake:** dimensions are normalised into sub-tables (`dim_product → dim_category → dim_department`), which saves storage but needs more joins. BI tools and columnar engines prefer star, and it's the usual default.

### 3.5 Bridge table (many-to-many)
**Example:** a bank account can have several holders, and a person can hold several accounts. Neither table can hold the other's key, so add `bridge_account_holder(account_key, customer_key, ownership_pct)`. The fact table (transactions) joins to the bridge, then to customers. Use `ownership_pct` to avoid double-counting balances.

---

## 4. SQL

| Need | Tool |
|---|---|
| Next / previous row | `LEAD()` / `LAG()` |
| Rank without gaps / unique numbering | `DENSE_RANK()` / `ROW_NUMBER()` |
| Latest record per ID | `ROW_NUMBER() OVER (PARTITION BY id ORDER BY ts DESC) = 1` |
| Rows with no match | Anti join (`LEFT JOIN … IS NULL`, `NOT EXISTS`) |
| Totals too high after a join | Check the join key is unique (fan-out) |
| Running totals | `SUM() OVER (ORDER BY … ROWS UNBOUNDED PRECEDING)` |

The full explanations, with real query outputs, are in [03-sql-patterns.md](03-sql-patterns.md).

---

## 5. Spark

| Problem | Fix | Why |
|---|---|---|
| Joining a big table to a small one | Broadcast join | The big table isn't shuffled |
| A few keys hold most of the data | AQE skew handling, then salting | Splits hot partitions across many tasks |
| Large shuffles | Filter and select columns before joining | Less data crosses the network |
| DataFrame reused several times | `cache()`, then `unpersist()` | Avoids recomputing the whole lineage |
| Slow Python UDFs | Built-in functions | Stay in the optimised JVM engine |
| Too many or too few output files | `repartition` / `coalesce` before writing | Controls file count and size |

Each of these has a full explanation and code in [04-spark-delta-performance.md](04-spark-delta-performance.md). The key mental model:

### 5.1 Narrow vs wide transformations
**Narrow:** each output partition needs data from only one input partition, so no data moves between machines. Examples: `filter`, `select`, `withColumn`.
**Wide:** output partitions need data from many input partitions, so a **shuffle** happens. Examples: `groupBy`, `join`, `distinct`, `orderBy`.

```python
df = spark.read.table("orders")              # 8 partitions
a = df.filter("amount > 100")               # narrow: each of the 8 partitions filtered in place
b = a.withColumn("tax", a.amount * 0.18)     # narrow
c = b.groupBy("customer_id").sum("amount")   # WIDE: all rows of a customer must meet → shuffle
c.write.saveAsTable("customer_totals")       # action: only now does anything run
```
In the Spark UI this job has **2 stages**, with the boundary at the `groupBy` shuffle. Shuffles are expensive (disk plus network), so most tuning is about avoiding or shrinking them.

### 5.2 Why UDFs are slow
```python
# Slow: every row is serialised to Python and back
from pyspark.sql.functions import udf
upper_udf = udf(lambda s: s.upper() if s else None)
df.withColumn("city_u", upper_udf("city"))

# Fast: built-in function, optimised and run in the JVM
from pyspark.sql import functions as F
df.withColumn("city_u", F.upper("city"))
```
On large data the difference is often 10x or more. If you really need Python logic, use a `pandas_udf`, which processes columns in batches using Arrow.

---

## 6. Streaming

| Problem | Fix |
|---|---|
| Events arrive late | Watermark + allowed lateness |
| Duplicate events | Deduplicate by event ID within the watermark |
| Fixed, non-overlapping periods | Tumbling windows |
| Rolling metrics | Sliding windows |
| User sessions | Session windows (inactivity gap) |
| Per-user ordering | Partition the topic by user ID |
| Correct results after restarts | Checkpoints + an idempotent or transactional sink |

### 6.1 Event time vs processing time
**Event time:** when the thing happened (the phone recorded a tap at 10:00:05). **Processing time:** when your job saw it (10:07:30, because the phone was offline). Business metrics ("taps per minute") must use event time, otherwise an outage moves activity into the wrong minute.

### 6.2 Windows
For a stream of payments, each with an `event_time`:
- **Tumbling, 5 minutes:** 10:00–10:05, 10:05–10:10. Each event belongs to exactly one window. Use for "payments per 5 minutes".
- **Sliding, 10 minutes every 5:** 10:00–10:10, 10:05–10:15. Windows overlap, so each event is counted in two. Use for "rolling 10-minute total, updated every 5 minutes".
- **Session, 30-minute gap:** a user's events grouped until they're inactive for 30 minutes. Use for "session length".

### 6.3 Watermarks
**What:** a rule that says "I'll wait up to X for late events. After that, the window is final and its state can be dropped."
```python
from pyspark.sql import functions as F
(events
  .withWatermark("event_time", "10 minutes")
  .groupBy(F.window("event_time", "5 minutes"), "merchant_id")
  .agg(F.sum("amount").alias("total")))
```
**Example timeline:** the latest event time seen is 10:20, so the watermark is 10:10. Windows ending at or before 10:10 are finalised. An event stamped 10:03 arriving now is **dropped**, being more than 10 minutes late. An event stamped 10:12 is still accepted. Without a watermark, Spark keeps state for every window forever and memory keeps growing.

**The trade-off:** a longer watermark accepts more late data but holds more state and delays final results.

### 6.4 Deduplication in streams
Mobile SDKs and webhooks often resend events (at-least-once delivery).
```python
events.withWatermark("event_time", "1 hour").dropDuplicatesWithinWatermark(["event_id"])
```
This keeps the first copy of each `event_id`, and only remembers IDs for an hour, so memory stays bounded.

---

## 7. Late-arriving data: three tools for three problems

| Technique | Solves | Example |
|---|---|---|
| Watermark + allowed lateness | When is a *streaming* window complete? | Accept events up to 2 hours late, then finalise |
| Rolling lookback | Repairing recent history in *batch* | Every run recomputes the last 3 days, using an idempotent upsert |
| Bitemporal model | Audit: what did we know, and when? | Store `valid_time` *and* `transaction_time` |

**Worked example:** a Monday sale (event date Monday) arrives on Tuesday after the daily cut-off.
- **Naive daily batch** ("process only today's date"): Monday's total is never corrected. The sale is lost from reporting.
- **Rolling 3-day lookback:** Wednesday's run recomputes Monday, Tuesday and Wednesday from deduplicated events and *replaces* those three days' totals. Monday is now correct, and because the write is a replace, nothing is double-counted. ([drill 4](drills/04_late_data.py) runs exactly this.)
- **Bitemporal:** every row stores both `event_date = Monday` and `loaded_at = Tuesday`. You can answer "what is Monday's revenue *now*?" (all rows) **and** "what did we report for Monday on Monday night?" (`WHERE loaded_at <= Monday 23:59`). Finance and auditors need the second question.

They complement each other; none replaces the others.

---

## 8. Data quality

| Problem | Check |
|---|---|
| Orphan rows | Foreign-key test (anti join) |
| Null keys | Quarantine the rows (don't silently drop them) |
| Missing feeds | Freshness: `MAX(loaded_at)` vs now |
| Schema drift | Validate incoming schemas; alert on new columns |
| Wrong totals | Reconcile with the source (counts and sums) |
| Sudden volume drops | Compare with historical row counts |

### 8.1 Expectations: warn, drop, fail
Lakeflow (DLT) expectations have three actions. Choose based on what bad data *costs*:
```sql
CREATE OR REFRESH STREAMING TABLE silver_orders (
  CONSTRAINT amount_positive EXPECT (amount > 0),                                  -- warn: keep row, log metric
  CONSTRAINT valid_customer  EXPECT (customer_id IS NOT NULL) ON VIOLATION DROP ROW, -- drop: remove row
  CONSTRAINT valid_currency  EXPECT (currency IN ('INR','USD')) ON VIOLATION FAIL UPDATE -- fail: stop pipeline
) AS SELECT * FROM STREAM(bronze_orders);
```
- **Warn** for issues you want to monitor without losing data (an odd but possible negative amount from a refund).
- **Drop** for rows that are unusable *and* safe to lose. Better still, route them to a quarantine table so someone can fix them.
- **Fail** when continuing would corrupt downstream numbers (unknown currency means every revenue total is wrong).

### 8.2 Freshness and volume checks
Row-level tests can't see data that **never arrived**. Add table-level checks:
```sql
-- Freshness: alert if the newest order is more than 2 hours old
SELECT CASE WHEN MAX(order_ts) < current_timestamp() - INTERVAL 2 HOURS THEN 'STALE' ELSE 'OK' END
FROM silver_orders;

-- Volume: alert if today's row count is outside ±3 standard deviations of the last 28 days
```

### 8.3 Reconciliation: why tests passing isn't enough
A public project had **all 60 dbt tests passing**, but an independent Python script that recomputed the KPIs straight from the source CSVs found a **timezone bug affecting 3,639 date/state combinations**. Tests check the rules you thought of; reconciliation checks the *answer*. Recompute 3–5 key numbers (row counts, revenue per day) from the source through a separate code path, and compare them with Gold. ([Drill 5](drills/05_data_quality.py) includes a reconciliation step.)

---

## 9. Orchestration

| Problem | Fix |
|---|---|
| Steps depend on each other | Define a DAG |
| A job hangs forever | Timeouts |
| Temporary failures | Retry with exponential backoff |
| Files arrive at unpredictable times | File-arrival / event triggers |
| Two runs overlap and corrupt data | Limit concurrency to 1 |
| Long jobs restart from zero | Checkpoints |

**Example DAG for a daily sales pipeline:**
```mermaid
flowchart LR
    A[ingest_orders] --> C[silver_orders]
    B[ingest_customers] --> D[silver_customers]
    C --> E[gold_daily_sales]
    D --> E
    E --> F[quality_checks]
    F --> G[refresh_dashboard]
```
`ingest_orders` and `ingest_customers` run in parallel. `gold_daily_sales` waits for both. If `quality_checks` fails, the dashboard isn't refreshed with bad numbers. Each task gets a retry policy (3 attempts, exponential backoff) and a timeout (twice its normal runtime). The whole job has `max_concurrent_runs = 1`, so a slow run and the next scheduled run can't write at the same time.

---

## 10. Failure recovery

| Problem | Fix |
|---|---|
| Reruns double-count | Idempotent writes (MERGE on a key, or partition overwrite) |
| Partial writes | Atomic commits (Delta transactions) |
| Missing dates | Backfill only the affected partitions |
| Bad deployment or bad data write | Roll back code (Git) and data (Delta `RESTORE`) |
| A message that always fails | Dead-letter queue |

### 10.1 Idempotency, the most important reliability idea
**Definition:** running the same job twice with the same input leaves the data in the same state as running it once.

**Not idempotent:**
```python
df.write.mode("append").saveAsTable("fact_orders")   # a rerun appends the same rows again
```
**Idempotent, option 1 (replace the partition you're loading):**
```python
(df.write.mode("overwrite")
   .option("replaceWhere", "order_date = '2026-01-15'")
   .saveAsTable("fact_orders"))
```
**Idempotent, option 2 (MERGE on the business key):**
```sql
MERGE INTO fact_orders t
USING staged_orders s
ON t.order_id = s.order_id
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;
```
[Drill 2](drills/02_idempotency.py) shows the append version turning 1,000 of revenue into 1,400 after a crash and rerun, and both fixes keeping it at 1,000.

### 10.2 Rollback with Delta time travel
```sql
DESCRIBE HISTORY fact_orders;                  -- find the last good version, e.g. 41
RESTORE TABLE fact_orders TO VERSION AS OF 41; -- undo the bad write in seconds
```

### 10.3 Dead-letter queue (DLQ)
A message that fails parsing (corrupt JSON) would block a stream if it kept being retried. Instead, after N failed attempts, write it to a separate `dlq` topic or table with the error message and carry on. Someone reviews the DLQ daily, and fixed messages are replayed.

---

## 11. Monitoring

| Problem | Signal to watch |
|---|---|
| Slow jobs | Duration per stage (Spark UI, query profile) |
| Stale dashboards | Data age: `now − MAX(event_time)` |
| Stream delays | Consumer lag |
| Broken reports | Lineage, to see what feeds what |
| Cost per pipeline | Tags on compute resources |
| SLA risk | Alerts *before* the deadline |

**Example:** the finance dashboard must be ready by 8:00. Alert at 7:15 if `gold_daily_sales` hasn't finished, which gives 45 minutes to react. "Job failed" alerts alone come too late when the job is slow rather than broken.

---

## 12. Load patterns compared

| | Full load | Incremental load | Idempotency |
|---|---|---|---|
| Meaning | Reload everything | Load only new or changed rows | Same input twice gives the same result |
| Pro | Simple; self-healing | Fast; cheap | Safe retries and reruns |
| Con | Slow and costly at scale | Needs a watermark or CDC; can miss deletes | Needs keys / MERGE / partition overwrite |

**Incremental *and* idempotent is the production standard:** load only what changed, written so that rerunning any day is safe.

---

## 13. Same ideas, new names
Raw/Stage/Prod → Bronze/Silver/Gold · Data validation → data observability · Metadata → semantic layer → ontology · ETL jobs → pipelines → orchestration · Data marts → data products · DLT → Lakeflow Spark Declarative Pipelines.

Knowing the older name shows experience; knowing the new one shows you're current. Underneath, the hard problems are the same as ever: one agreed definition per metric, clear data ownership, and numbers that reconcile with the source.
