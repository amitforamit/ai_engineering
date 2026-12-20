# E. Spark and performance ★★★

[← Question bank](../02-question-bank.md) · Deep dive: [04-spark-delta-performance.md](../04-spark-delta-performance.md) · Local practice: `I:\Learning\Spark-Programming-In-Python-master` folders 15–20

---

### E1. How do you optimise a slow-running Spark job? ★★★

**Short answer:** measure first, then work top-down: data layout → shuffles → skew → code → partitions → caching, and only then cluster size. Prove each change by comparing runtime and cost against a baseline.

**Example walkthrough** (a job that went from 40 to 6 minutes):
1. **Measure:** in the Spark UI, stage 3 takes 32 of the 40 minutes. Its tasks: median 20 seconds, max 28 minutes → **skew**. Stage 1 also reads 48,000 files for 200 GB → **small files**.
2. **Layout:** `OPTIMIZE` the source table: 48,000 files become 220. Stage 1 drops from 5 minutes to 1.
3. **Skew:** the join key `merchant_id` has one merchant with 30% of the rows. AQE skew join was off (an old config), so turning it on splits that partition into many tasks. Stage 3 drops from 32 minutes to 4.
4. **Shuffle:** the job joined a 300 MB `dim_merchant`. A broadcast hint removes one shuffle entirely.
5. **Code:** a Python UDF parsed dates; replacing it with `to_timestamp` gives a further 40 seconds.
6. **Result:** 6 minutes on the *same* cluster. Scaling up first would have doubled the cost and left the skewed task just as slow.

**Say this to show maturity:** "I change one thing at a time and keep a before/after table of runtime, shuffle bytes and cost."

---

### E2. What is the difference between narrow and wide transformations in Spark? Give examples. ★★

**Short answer:** with a **narrow** transformation, each output partition depends on a single input partition, so no data moves between executors (`filter`, `select`, `withColumn`, `map`). With a **wide** transformation, output partitions need data from many input partitions, which causes a **shuffle** across the network and starts a new stage (`groupBy`, `join`, `distinct`, `orderBy`, `repartition`).

**Example:**
```python
orders = spark.read.table("orders")                                   # say 8 partitions
big    = orders.filter("amount > 1000")                               # narrow
taxed  = big.withColumn("gst", big.amount * 0.18)                     # narrow
per_c  = taxed.groupBy("customer_id").agg(F.sum("amount").alias("t")) # WIDE → shuffle
per_c.write.saveAsTable("big_spenders")                               # action triggers execution
```
In the Spark UI this shows as **two stages**: stage 1 (read → filter → withColumn → write shuffle files) and stage 2 (read shuffle files → aggregate → write table). The `groupBy` is the boundary, because all rows of a customer must end up in the same partition.

**Why it matters:** shuffles write to disk and send data over the network, which is usually the most expensive part of a job. Optimisation means fewer or smaller shuffles: filter before joining, broadcast small tables, pre-aggregate.

---

### E3. What are the join strategies in Spark, and when do you use each? ★★

**Short answer:**
- **Broadcast hash join:** the small table is copied to every executor, so the big table isn't shuffled. Use when one side fits in memory (Spark auto-broadcasts below `spark.sql.autoBroadcastJoinThreshold`, 10 MB by default).
- **Sort-merge join:** both sides are shuffled and sorted by key, then merged. It's the default for two large tables and scales to any size.
- **Shuffle hash join:** both sides are shuffled, and a hash table is built from the smaller side per partition. Useful when one side is medium-sized and sorting would be expensive.
- (**Broadcast nested loop / cartesian:** for non-equi joins. Avoid on large data.)

**Example: checking which strategy Spark chose:**
```python
orders.join(F.broadcast(stores), "store_id").explain()
# == Physical Plan ==
# ... BroadcastHashJoin [store_id], [store_id], Inner, BuildRight ...
```
Without the hint, and with `stores` above the threshold, you'd see `SortMergeJoin` with an `Exchange hashpartitioning(store_id)` on both sides. That `Exchange` is the shuffle.

**AQE note:** with Adaptive Query Execution (on by default in Databricks), Spark can switch a sort-merge join to a broadcast join *at runtime* if a side turns out to be small after filtering.

---

### E4. You need to join a 2 TB table with a 200 MB table. How do you optimise it? ★★

**Short answer:** broadcast the 200 MB table so the 2 TB table never shuffles. Also filter and select only the needed columns on the 2 TB side before the join.

**Example:**
```python
from pyspark.sql import functions as F
facts = (spark.read.table("transactions")                  # 2 TB
           .filter("txn_date >= '2026-01-01'")             # prune early
           .select("txn_id", "merchant_id", "amount"))     # only the needed columns
merchants = spark.read.table("dim_merchant").select("merchant_id", "category")  # 200 MB

result = facts.join(F.broadcast(merchants), "merchant_id")
```
**Explanation:** a sort-merge join would shuffle 2 TB across the network. A broadcast sends 200 MB (much less after column pruning) once to each executor, and every executor joins its local slice of the 2 TB with no shuffle.

**Caveats to mention:**
- 200 MB on disk can be much larger in memory once decompressed and deserialised. Check executor and driver memory. The broadcast is first collected on the driver.
- Spark won't auto-broadcast it at the default 10 MB threshold. Use the hint, or raise `spark.sql.autoBroadcastJoinThreshold` (e.g. to 256 MB).
- If the small side also has skewed keys, broadcasting still works well. It's the safest fix for skew in this join shape.

---

### E5. What is data skew, and how have you handled it? ★★★

**Short answer:** skew is when a few keys hold a disproportionate share of rows, so a few tasks do most of the work while the rest sit idle. Fixes, in order: enable AQE skew join, deal with NULL or hot keys separately, broadcast the other side if it's small, then salting.

**How to spot it:** in the Spark UI stage summary, compare task durations. Median 15 seconds with a maximum of 25 minutes is skew. Input size per task shows the same pattern.

**Example: salting a hot key** (`country = 'IN'` holds 60% of the rows in a join with a large table):
```python
from pyspark.sql import functions as F
N = 16  # number of salt buckets

# big side: add a random salt 0..15
big_salted = big.withColumn("salt", (F.rand() * N).cast("int"))

# other side: replicate each row once per salt value
salts = spark.range(N).withColumnRenamed("id", "salt")
other_salted = other.crossJoin(salts)

joined = big_salted.join(other_salted, ["country", "salt"]).drop("salt")
```
The 'IN' rows are now spread over 16 partitions instead of one. The cost is that the other side becomes 16 times bigger, so salt only the hot keys if you can.

**Other fixes:**
- **AQE** (`spark.sql.adaptive.skewJoin.enabled=true`) automatically splits oversized partitions in sort-merge joins. It's usually enough, so try it first.
- **NULL keys:** often the biggest "hot key" is `NULL`. Filter those rows out, process them separately, and union them back.
- **Two-stage aggregation** for skewed `groupBy`: aggregate by `(key, salt)`, then by `key`.

---

### E6. What is the difference between partitioning and bucketing? When would you use each? ★★

**Short answer:** **partitioning** splits data into directories by column value, so queries filtering on that column skip whole directories. Use it for low-cardinality columns that are always filtered on, like date. **Bucketing** hashes rows into a fixed number of files by a column, so joins and aggregations on that column can avoid shuffles. Use it for high-cardinality join keys. On Delta, **liquid clustering** largely replaces both.

**Example:**
```python
# Partitioning: one folder per date
df.write.partitionBy("event_date").saveAsTable("events")
#   events/event_date=2026-01-15/part-0001.parquet
# WHERE event_date = '2026-01-15' reads one folder

# Bucketing (Hive-style tables, not Delta): 64 files hashed by customer_id
df.write.bucketBy(64, "customer_id").sortBy("customer_id").saveAsTable("orders_b")
# Joining two tables bucketed the same way on customer_id needs no shuffle
```
**Pitfalls:**
- Partitioning by a high-cardinality column (`customer_id`) creates millions of tiny files and slow queries. Keep partitions to around 1 GB or more each.
- Bucketing only helps when *both* tables are bucketed identically, and it isn't supported for Delta tables.
- **Delta today:** `CLUSTER BY (customer_id, event_date)` gives file skipping on both columns, and you can change the keys later without rewriting the folder structure.

---

### E7. What are the different data partitioning strategies, and how do you avoid skew? ★★

**Short answer:** **hash** partitioning spreads keys evenly (Spark's default for shuffles). **Range** partitioning keeps ordered ranges together (good for sorting and range queries). On disk, partition by low-cardinality, evenly distributed columns. Avoid skew by choosing columns without dominant values, adding a salt, or using clustering instead.

**Example of a bad choice:** partitioning a global sales table by `country`. India and the US hold 70% of the rows, while 150 countries have tiny partitions. Every job's tasks for IN and US run 50 times longer.
**Better:** partition by `sale_date` (even daily volume) and cluster by `country` within it.

**In-memory partition count:** aim for tasks processing roughly 100–200 MB each. 2 TB to shuffle / 200 MB ≈ 10,000 partitions. With AQE, set a generous number and let Spark coalesce small partitions. In Databricks, `spark.sql.shuffle.partitions=auto`.

---

### E8. A batch job is taking 3× longer than expected. How do you find the bottleneck? ★★

**Short answer:** compare the slow run with the last good run, *diffing* inputs, plan and environment, then find the stage that grew in the Spark UI.

**Checklist with what each finding means:**

| Check | How | If it changed… |
|---|---|---|
| Input volume | Rows / bytes read vs last run | Upstream sent 3× data: expected, or a duplicate load upstream |
| File count | `DESCRIBE DETAIL table` → `numFiles` | A new writer is creating small files → `OPTIMIZE` |
| Skew | Task duration max vs median in the slow stage | A new hot key (a big new customer) → AQE / salting |
| Plan | `EXPLAIN` now vs before | Lost a broadcast (table grew past the threshold) → hint |
| Spill | "Spill (disk)" in stage metrics | Partitions too big → more shuffle partitions or more memory |
| Cluster | Event log: lost executors, spot interruptions | Infrastructure issue → retry, or on-demand nodes |
| Concurrency | Other jobs on the same cluster | Resource contention → separate job clusters |

**Example answer:** "Last night's run read the same 50 GB, but the plan changed from BroadcastHashJoin to SortMergeJoin, because `dim_product` grew from 9 MB to 12 MB, past the 10 MB auto-broadcast threshold. I added an explicit broadcast hint and the runtime went back to normal."

---

### E9. You need to join two huge datasets that don't fit in memory. How do you approach it? ★

**Short answer:** Spark is built for this. A sort-merge join processes data partition by partition and spills to disk when needed, so neither side has to fit in memory. My job is to make that shuffle as small and even as possible.

**Steps:**
1. **Reduce before joining:** filter rows (date range) and select only the join and needed columns. This often cuts data by 80% or more.
2. **Right-size the partitions:** enough shuffle partitions that each is about 200 MB (AQE coalesces any that are too small).
3. **Check for skew** on the join key (E5).
4. **Pre-organise when the join repeats daily:** cluster both tables on the join key, so later joins read co-located data. Or join incrementally, with only new data against the big table.
5. **Consider whether you need the join at all:** sometimes pre-aggregating one side (to one row per key) shrinks it enough to broadcast.
