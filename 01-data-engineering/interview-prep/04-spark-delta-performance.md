# Spark and Delta Performance (explained with examples)

Interviewers at the 30+ LPA level ask about performance in almost every loop. The main idea senior engineers want to hear: **most slowness comes from data layout and shuffles, not from cluster size.** This guide explains how Spark executes a job, where time goes, and how to fix each kind of slowness, with code and expected results.

Local practice: `I:\Learning\Spark-Programming-In-Python-master` folders 15–20 (windowing, ranking, joins, shuffle join, bucket join). Related questions: [E. Spark](questions/E-spark.md), [F. Delta](questions/F-delta.md).

---

## 1. How Spark runs your code

### 1.1 Lazy evaluation: transformations vs actions
**Transformations** (`filter`, `select`, `join`, `groupBy`) only *describe* work: Spark builds a plan. **Actions** (`count`, `collect`, `write`, `display`) trigger execution.

```python
df = spark.read.table("orders")            # nothing read yet
big = df.filter("amount > 1000")           # nothing executed
by_c = big.groupBy("customer_id").count()  # still nothing
by_c.write.saveAsTable("big_buyers")       # ACTION → Spark optimises the whole plan, then runs it
```
**Why it matters:** because Spark sees the whole plan before running it, it can push the filter down into the file scan (reading less) and drop unused columns. It also explains a classic surprise: calling `count()` and then `write()` on the same DataFrame runs the whole computation **twice**, unless you cache it.

### 1.2 Driver, executors, jobs, stages, tasks
- The **driver** plans the work; **executors** (on worker nodes) do it.
- Each action creates a **job**. A job is split into **stages** at every **shuffle**. Each stage runs one **task per partition**.

```mermaid
flowchart LR
    subgraph Stage 1 - narrow work, 8 tasks
      R[read 8 files] --> F[filter] --> P[project]
    end
    subgraph Stage 2 - after shuffle, 200 tasks
      A[aggregate by customer_id] --> W[write]
    end
    P -- shuffle: rows regrouped by customer_id --> A
```
**Example:** an input of 8 files gives 8 partitions, so stage 1 runs 8 tasks. The `groupBy` forces a shuffle into `spark.sql.shuffle.partitions` partitions (default 200; AQE coalesces this to fewer if the data is small), so stage 2 runs up to 200 tasks.

### 1.3 Narrow vs wide transformations
- **Narrow** (no data movement): `filter`, `select`, `withColumn`, `union`, and `map`-style operations. Each output partition comes from one input partition.
- **Wide** (shuffle): `groupBy`, `join` (unless broadcast), `distinct`, `orderBy`, `repartition`, window functions with `partitionBy`. Rows must move so that all rows with the same key meet.

**A shuffle** writes data to local disk on the sending side, then sends it over the network to the receiving side. It's usually the most expensive part of a job, so tuning means *fewer or smaller shuffles*.

### 1.4 Reading the plan and the Spark UI
```python
by_c.explain("formatted")
```
Look for:
- `Exchange hashpartitioning(customer_id, 200)`: a shuffle.
- `BroadcastHashJoin` vs `SortMergeJoin`: the join strategy.
- `PushedFilters: [GreaterThan(amount,1000)]`: the filter is applied while reading (good).
- `FileScan … PartitionFilters / DataFilters`: whether file and partition pruning happened.

In the **Spark UI → Stages** tab, for the slowest stage check: duration; shuffle read and write sizes; **spill (memory/disk)**, which means partitions were too big for memory; and the **task duration distribution** (median vs max), where a max 10× above the median means **skew**.

---

## 2. Join strategies

| Strategy | How it works | Use when | Shuffle? |
|---|---|---|---|
| **Broadcast hash join** | The small table is sent to every executor; each executor joins its slice of the big table locally | One side is small (default threshold 10 MB; often raised to 100 MB–1 GB) | No (big side stays put) |
| **Sort-merge join** | Both sides are shuffled by key and sorted, then merged | Both sides large (Spark's default) | Yes, both sides |
| **Shuffle hash join** | Both sides shuffled; a hash table built from the smaller side per partition | One side medium-sized; sorting expensive | Yes |
| **Broadcast nested loop** | Every row compared with every row | Non-equality joins (`a.ts BETWEEN b.start AND b.end`) | Avoid on big data |

**Example:** joining 2 TB of transactions to a 200 MB merchant table.
```python
from pyspark.sql import functions as F
tx = spark.read.table("transactions").filter("txn_date >= '2026-01-01'").select("merchant_id", "amount")
m  = spark.read.table("dim_merchant").select("merchant_id", "category")
joined = tx.join(F.broadcast(m), "merchant_id")
joined.explain()     # shows BroadcastHashJoin … BuildRight
```
Without the broadcast hint, the plan shows `SortMergeJoin` with an `Exchange` on both sides, so 2 TB crosses the network. With it, only the merchant table moves (once per executor).

---

## 3. Skew

**Symptom:** 199 tasks finish in 10 seconds; one takes 20 minutes. The cause is a hot key (`country = 'IN'`, a big merchant, or `NULL`) holding most of the rows, so one partition is enormous.

**How to confirm:**
```python
df.groupBy("merchant_id").count().orderBy(F.desc("count")).show(5)
# merchant_id | count
# M001        | 48,000,000     ← 40% of all rows
# M207        |    310,000
```

**Fixes, in the order to try them:**
1. **AQE skew join** (on by default in Databricks): `spark.sql.adaptive.skewJoin.enabled=true`. Spark detects oversized partitions in a sort-merge join and splits them into several tasks.
2. **Handle NULL keys separately:** rows with a `NULL` join key can never match, yet they all hash to the same partition. Filter them out before the join and union them back afterwards.
3. **Broadcast** the other side if it's small enough. There's then no shuffle of the skewed side at all.
4. **Salting:** spread the hot key over N sub-keys.
   ```python
   N = 16
   big_s   = big.withColumn("salt", (F.rand() * N).cast("int"))
   small_s = small.crossJoin(spark.range(N).withColumnRenamed("id", "salt"))
   out     = big_s.join(small_s, ["merchant_id", "salt"]).drop("salt")
   ```
   M001's 48M rows are now spread across 16 tasks of about 3M each. The cost is that the small side is 16× bigger, so salt only the hot keys when you can.
5. **Two-stage aggregation** for a skewed `groupBy`: aggregate by `(key, salt)` first, then by `key`.

---

## 4. AQE (Adaptive Query Execution)

AQE re-plans the query *during* execution using real statistics from completed stages. Three main behaviours:

| Feature | Example |
|---|---|
| **Coalesce shuffle partitions** | 200 shuffle partitions holding 50 MB in total become 1 partition, instead of 200 tiny tasks |
| **Switch join strategy** | After a filter, the "large" side turns out to be 8 MB, so the sort-merge join becomes a broadcast join at runtime |
| **Split skewed partitions** | One 20 GB partition is split into twenty 1 GB tasks |

In an interview, mention AQE *before* suggesting manual tuning. It shows you know the modern defaults and won't hard-code settings unnecessarily.

---

## 5. Partitions: in memory vs on disk

### 5.1 In-memory partitions (parallelism)
- **Target:** tasks processing roughly 100–200 MB each. Too many tiny tasks waste scheduling time; too few huge ones spill to disk and limit parallelism.
- **Example:** shuffling 400 GB / 200 MB ≈ 2,000 partitions. The default of 200 would give 2 GB tasks that spill heavily. In Databricks, `spark.sql.shuffle.partitions = auto` lets AQE choose.

### 5.2 `repartition` vs `coalesce`
```python
df.repartition(200, "customer_id")   # full shuffle; even sizes; co-locates rows by key
df.coalesce(10)                      # merges partitions without a shuffle; only reduces; can be uneven
```
**Example:** after filtering 1 TB down to 2 GB you still have 8,000 partitions. `coalesce(16)` before writing gives 16 files of about 128 MB instead of 8,000 tiny files.

### 5.3 On-disk partitioning (folders)
Partition only on **low-cardinality** columns that queries **always** filter on (e.g. `event_date`). Partitioning by `user_id` creates millions of tiny files, which makes every query slower. For most Delta tables today, use liquid clustering instead (§6).

---

## 6. Delta file layout: the "10,000 files to return 10 rows" problem

Delta stores **min/max statistics per file**, for the first 32 columns by default. A query like `WHERE event_time BETWEEN :a AND :b` skips every file whose range can't match. That only works if each file holds a **narrow** range of values, so **layout is what makes skipping possible**.

**Example before and after:**
```
Before: data appended in arrival order from 50 producers
  file_0001: event_time min=2025-03-01  max=2026-01-15
  file_0002: event_time min=2025-02-11  max=2026-01-15   ← every file overlaps every range
  → query reads 10,000 of 10,000 files: 4 minutes

ALTER TABLE events CLUSTER BY (event_time);
OPTIMIZE events;

After:
  file_0001: event_time min=2026-01-15 00:00  max=2026-01-15 03:10
  file_0002: event_time min=2026-01-15 03:10  max=2026-01-15 06:25
  → query reads 15 files, 9,985 pruned: 3 seconds
```

| Technique | What it does | Use when |
|---|---|---|
| `OPTIMIZE` | Compacts small files into ~1 GB files (and clusters, if defined) | After many small writes, or automatically with predictive optimisation |
| **Liquid clustering** `CLUSTER BY (cols)` | Groups similar values into the same files, incrementally; keys can be changed later | **The default for new tables**; filters on 1–4 columns |
| Z-ORDER | Older multi-column co-location (`OPTIMIZE t ZORDER BY (col)`) | Existing tables without liquid clustering |
| Partitioning | One folder per value | Very large tables with an obvious low-cardinality filter |
| `delta.dataSkippingNumIndexedCols` | Collect statistics on more columns | The filter column is beyond position 32 |

**Keep filters sargable** (able to use statistics):
```sql
-- can skip files
WHERE event_time >= '2026-01-15' AND event_time < '2026-01-16'
-- may NOT skip files: the function hides the raw column
WHERE CAST(event_time AS DATE) = '2026-01-15'
```
Then check the **query profile**: compare *files pruned* with *files read*.

**Photon won't fix bad layout.** It makes compute faster, so a table with too many files just costs more to scan.

---

## 7. MERGE performance

A MERGE rewrites every file containing at least one matched row. Slow MERGEs usually touch far more files than necessary.

**Example: before:**
```sql
MERGE INTO fact_orders t USING updates s ON t.order_id = s.order_id ...
-- 10,000 updates scattered across 2 years of data, so 70% of files are rewritten: 35 minutes
```
**After:**
```sql
MERGE INTO fact_orders t
USING updates s
ON t.order_id = s.order_id
AND t.order_date >= current_date() - INTERVAL 7 DAYS   -- updates only touch the last week
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;
-- table clustered by (order_date); deletion vectors enabled: 2 minutes
```
**Checklist:**
- Put a **cluster or partition column** in the `ON` condition, so files outside the range are skipped.
- **Deduplicate the source** first. Two source rows matching the same target row is an error.
- **Deletion vectors** (`delta.enableDeletionVectors = true`): updates and deletes mark rows as removed instead of rewriting whole files.
- MERGE only **changed** rows (CDC), not a full daily snapshot.

---

## 8. Other quick wins

| Problem | Fix | Example |
|---|---|---|
| Python UDF bottleneck | Built-in functions; or `pandas_udf` (Arrow, vectorised) | `F.to_date("s", "dd/MM/yyyy")` instead of a `udf(lambda s: datetime.strptime(...))` |
| Recomputing the same DataFrame | `cache()` / `persist()`, then `unpersist()` | A cleaned DataFrame used by 3 aggregations: cache once, compute 3 times |
| Reading unneeded columns | `select` early | `select("id", "amount")` on a 200-column table reads about 1% of the bytes |
| `collect()` on big data | `display` / `limit` / write to a table | `collect()` on 50M rows crashes the driver |
| Small files from streaming | `optimizeWrite` + auto-compaction | Set them as table properties |
| Huge plan from loops | Avoid `withColumn` in a 200-iteration loop; use a single `select` | Lineage explosion slows planning |

---

## 9. "Optimise a slow Spark job": a 60-second answer

> "I start with measurement: the Spark UI, to find the slowest stage and check for spill or task skew. Then I go top-down. **Layout:** are we pruning files, or reading thousands of small ones? OPTIMIZE plus liquid clustering on the filter columns. **Shuffles:** filter and project early, and broadcast small dimensions. **Skew:** AQE first, then handling NULL or hot keys, then salting. **Code:** replace Python UDFs, and cache reused DataFrames. **Partitions:** right-size the shuffle partitions. Only then do I scale the cluster, and I'd verify each change against the baseline runtime and cost."

A worked 40-minute-to-6-minute example is in [E1](questions/E-spark.md#e1-how-do-you-optimise-a-slow-running-spark-job-).

---

## 10. Try it (Free Edition)

Using the wine pipeline from the labs:
1. `DESCRIBE DETAIL workspace.default.wine_silver`: note `numFiles` and `sizeInBytes`.
2. `OPTIMIZE workspace.default.wine_silver` and run `DESCRIBE DETAIL` again. How many files now?
3. Join gold to silver and run `EXPLAIN FORMATTED`: find the join strategy and any `Exchange`.
4. `ALTER TABLE workspace.default.wine_gold_by_region CLUSTER BY (region)`, run `OPTIMIZE`, then query with `WHERE region = 'Napa Valley, California'` and compare files read in the query profile.
5. In the Spark UI, open the stage list for one pipeline run and identify the stage boundaries.
