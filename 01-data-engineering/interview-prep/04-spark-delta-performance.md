# Spark and Delta Performance

Interviewers at the 30+ LPA level ask about performance in almost every loop. The main idea senior engineers want to hear: **most slowness comes from data layout and shuffles, not from cluster size.**

## 1. How Spark runs your code
- **Transformations are lazy** and build a plan; **actions** (`count`, `write`, `collect`) trigger the work.
- **Job → stages → tasks.** A stage ends wherever a **shuffle** happens. One task processes one partition.
- **Narrow transformations** (`select`, `filter`, `withColumn`, `map`): each output partition comes from one input partition, so no shuffle.
- **Wide transformations** (`groupBy`, `join`, `distinct`, `orderBy`, `repartition`): rows move across the network, which means a shuffle, a new stage, and possible spill to disk.
- **Catalyst** optimises the logical plan (predicate pushdown, column pruning). **Tungsten** and **Photon** speed up execution.
- Read the plan with `df.explain("formatted")`. Read reality in the **Spark UI**: stage durations, shuffle read/write, spill, task-time skew.

## 2. Join strategies
| Strategy | When | Shuffle? |
|---|---|---|
| Broadcast hash join | One side is small (default ≤10 MB; often raised to ~100 MB–1 GB) | No (small side is copied to every executor) |
| Sort-merge join | Both sides large (default) | Yes, both sides |
| Shuffle hash join | Medium sides, one fits in memory per partition | Yes |

**2 TB ⨝ 200 MB:** use `broadcast(small_df)` or raise `spark.sql.autoBroadcastJoinThreshold`, and filter and project the big side first.

## 3. Skew
**Symptom:** 199 tasks finish in 10 seconds and one takes 20 minutes, because a hot key (e.g. `country='IN'`, or `customer_id = NULL`) holds most of the rows.

Fixes, in the order to try them:
1. **AQE skew join:** `spark.sql.adaptive.enabled=true` (default on) splits skewed partitions automatically.
2. **Filter or handle NULL keys separately**: null keys are a common hidden skew.
3. **Broadcast** the other side if it's small enough.
4. **Salting:** append `rand(0..N)` to the hot key on the big side and explode the small side N times, then join on `(key, salt)`.
5. **Two-stage aggregation:** aggregate by `(key, salt)`, then by key.

## 4. AQE (Adaptive Query Execution)
At runtime, Spark uses real shuffle statistics to: coalesce small shuffle partitions, switch sort-merge joins to broadcast, and split skewed partitions. It's on by default in Databricks, so mention it before suggesting manual tuning.

## 5. Partitions: in memory vs on disk
- **In memory:** `spark.sql.shuffle.partitions` (default 200; with AQE, set it to `auto` in Databricks). Aim for tasks of roughly 100–200 MB.
- `repartition(n, col)` does a full shuffle and gives even sizes. `coalesce(n)` only merges partitions, without a shuffle, so use it to *reduce* the number of output files.
- **On disk (Hive-style partitioning):** use only low-cardinality columns that are always filtered on (e.g. date). Partitioning by `user_id` creates millions of tiny files.

## 6. Delta file layout: the "10,000 files to return 10 rows" problem
A selective query is slow when it can't **skip files**. Delta keeps min/max statistics per file, for the first 32 columns by default.

| Technique | What it does | Use when |
|---|---|---|
| `OPTIMIZE` | Compacts small files into ~1 GB files | Always, after many small writes (or let auto-compaction / predictive optimisation do it) |
| **Liquid clustering** `CLUSTER BY (col)` | Incremental, flexible clustering; replaces partitioning and Z-order | **Default for new tables**; filters on 1–4 columns |
| Z-ORDER | Co-locates values across files (older approach) | Existing non-liquid tables |
| Partitioning | Folder per value | Very large tables with an obvious low-cardinality filter |
| `delta.dataSkippingNumIndexedCols` | Collect stats on more columns | Filter column is beyond position 32 |

```sql
ALTER TABLE catalog.schema.events CLUSTER BY (event_time);
OPTIMIZE catalog.schema.events;
-- then compare "files pruned" against "files read" in the query profile
```

**Keep filters sargable:** `WHERE event_time BETWEEN :a AND :b` can skip files. `WHERE CAST(event_time AS DATE) = ...` may not.

**Photon won't fix bad layout.** It makes compute faster, so a table with too many files just costs more to scan.

## 7. MERGE performance
- Add the partition or cluster key to the `ON` condition so MERGE touches fewer files.
- Deduplicate the source first (a source with duplicate keys causes an error).
- Enable deletion vectors so updates don't rewrite whole files.
- Merge only the changed rows (CDC), not a full snapshot.

## 8. Other quick wins
- Prefer built-in functions to Python UDFs. If you need a UDF, use a pandas/Arrow UDF.
- `cache()` only DataFrames you reuse, and `unpersist()` afterwards.
- Read only the columns you need. Filter before joins.
- Avoid `collect()` on big data. Use `limit`, then `display`.
- Small-files problem when *writing* streams: use `optimizeWrite` and auto-compact.

## 9. "Optimise a slow Spark job": a 60-second answer
> "I start with measurement: the Spark UI, to find the slowest stage and check for spill or task skew. Then I go top-down. **Layout:** are we pruning files, or reading thousands of small ones? OPTIMIZE plus liquid clustering on the filter columns. **Shuffles:** filter and project early, and broadcast small dimensions. **Skew:** AQE first, then salting or handling hot keys. **Code:** replace Python UDFs, cache reused DataFrames. **Partitions:** right-size the shuffle partitions. Only then do I scale the cluster, and I'd verify each change against the baseline runtime and cost."

## 10. Try it
In your Free Edition workspace, run the wine pipeline, then:
1. `DESCRIBE DETAIL` the silver table and note `numFiles`.
2. Run `OPTIMIZE` and compare.
3. Run `EXPLAIN` on a join between gold and silver and find the join strategy.
4. Add `CLUSTER BY (region)` to a gold table and query it with a region filter.
