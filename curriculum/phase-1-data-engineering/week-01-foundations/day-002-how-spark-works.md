# Day 2 — How Spark works

| | |
|---|---|
| **Phase · Week** | 1 · Week 1: Foundations |
| **Time** | 60 min (Learn 20 · Hands-on 25 · Interview 10 · Wrap-up 5) |
| **You'll need** | Your Free Edition workspace; the `wines_raw` table from Day 1 |
| **By the end you can** | Explain why Spark is distributed · describe driver, executors, partitions and tasks · tell transformations from actions · read a simple `explain()` plan · explain what Spark Connect changes on serverless |

[← Day 1](day-001-lakehouse-and-databricks.md) · [Syllabus](../../SYLLABUS.md) · [Day 3 →](day-003-dataframes-reading-and-transforming.md)

---

## 🔁 Warm-up (5 min)

**1. Where does a Databricks table's data physically live?**
<details markdown="1"><summary>Answer</summary>In cloud object storage (S3 / ADLS / GCS), as Parquet data files plus a `_delta_log` folder of commit files. Databricks holds the metadata (Unity Catalog) and runs the compute.</details>

**2. Why was `price` a STRING yesterday, and what fixed it?**
<details markdown="1"><summary>Answer</summary>Notes containing quotes are written with doubled quotes (`""`), RFC-4180 style. The reader's default escape character is `\`, so those rows were split wrongly and note text landed in `price`. `escape => '"'` fixed it.</details>

**3. Managed or external table by default, and why?**
<details markdown="1"><summary>Answer</summary>Managed: Unity Catalog controls the location, it can be optimised automatically, and governance is simpler. Use external only when other systems need direct path access, or the data already lives somewhere it shouldn't be moved from.</details>

---

## 📖 Learn (20 min)

### 1. Why Spark exists: one machine isn't enough

**What:** Apache Spark is an engine that processes data **in parallel across many machines**, while you write code as if it were one table.

**Why:** suppose you need to scan 2 TB. One machine reading at ~500 MB/s needs over an hour just to read it. Split the data into 2,000 chunks and give them to 100 machines with 8 cores each (800 parallel workers), and each core reads ~2.5 GB: seconds to minutes. Spark handles the splitting, distribution, fault recovery and combining of results.

**How it compares with what you know:**

| | pandas / plain Python | Spark |
|---|---|---|
| Runs on | One machine, one core (mostly) | Many machines, many cores |
| Data must fit in | One machine's memory | The cluster (and spills to disk) |
| Execution | Immediate (eager) | Lazy: builds a plan, runs on an action |
| Good for | Small to medium data, exploration | Large data, production pipelines |

> **Interview tip:** don't say "Spark is in-memory, so it's always fast". Spark *uses* memory heavily, but it spills to disk, and for small data its coordination overhead makes it slower than pandas or DuckDB. The honest answer: Spark is for data too big, or pipelines too critical, for one machine.

---

### 2. The cast: driver, executors, partitions, tasks

```mermaid
flowchart TB
    D[Driver<br/>plans the work, tracks progress,<br/>collects small results] --> E1
    D --> E2
    D --> E3
    subgraph E1[Executor 1]
      T1[task: partition 1]
      T2[task: partition 2]
    end
    subgraph E2[Executor 2]
      T3[task: partition 3]
      T4[task: partition 4]
    end
    subgraph E3[Executor 3]
      T5[task: partition 5]
      T6[task: partition 6]
    end
    E1 --- S[(Object storage)]
    E2 --- S
    E3 --- S
```

| Term | What it is | Analogy (a restaurant kitchen) |
|---|---|---|
| **Driver** | The process that runs your notebook code, builds the plan, splits it into tasks and coordinates | Head chef reading the order and assigning work |
| **Executor** | A worker process on a machine that runs tasks and holds data in memory | A cook at a station |
| **Core / slot** | One thread on an executor; runs one task at a time | One pair of hands |
| **Partition** | A chunk of the data (a slice of rows) | One tray of ingredients |
| **Task** | The work for **one partition** in one step | Prepping one tray |

**The key rule:** *one task processes one partition on one core.* Parallelism = number of cores working at once. If your data has 4 partitions and the cluster has 32 cores, only 4 cores work; 28 sit idle. If it has 10,000 tiny partitions, Spark wastes time scheduling 10,000 tasks. Partition count matters, and you'll tune it in Week 3.

**Where partitions come from:**
- **Reading files:** Spark splits files into chunks of about 128 MB (`spark.sql.files.maxPartitionBytes`). Your 15 MB wine CSV fits in **one partition**; a 10 GB dataset becomes about 80.
- **After a shuffle** (e.g. `groupBy`): the number of shuffle partitions (default 200; adjusted automatically by AQE and on serverless).
- **Explicitly:** `repartition(n)`, or `spark.range(start, end, step, numPartitions)`.

---

### 3. Lazy evaluation: transformations vs actions

**What:** Spark operations come in two kinds.

| Transformations (lazy) | Actions (trigger execution) |
|---|---|
| `select`, `filter`/`where`, `withColumn`, `join`, `groupBy().agg()`, `orderBy`, `distinct`, `union` | `count()`, `show()`, `display()`, `collect()`, `take(n)`, `write…save()` / `saveAsTable()` |
| Return a **new DataFrame** (a description of work) | Return a **result** or **write data** |
| Take ~milliseconds (nothing is computed) | Take as long as the real work |

**Why lazy?** Because Spark sees the *whole* chain before running anything, it can optimise across steps:
- **Predicate pushdown:** a `filter` written at the end gets applied while *reading* the files, so less data is loaded.
- **Column pruning:** only columns actually used are read (this matters a lot with Parquet/Delta).
- **Combining steps:** consecutive `withColumn`/`filter` steps run in one pass over the data.

**Example:**
```python
from pyspark.sql import functions as F

df = spark.range(0, 10_000_000)                           # transformation: instant
ev = (df.withColumn("sq", F.col("id") * F.col("id"))       # transformation: instant
        .filter("id % 2 = 0"))                             # transformation: instant
ev.count()                                                 # ACTION: now Spark plans and runs everything
```
Measured locally: defining the transformations took **0.18 s**; the `count()` took **1.8 s** and returned **5,000,000**.

**The consequence that surprises people:** every action runs the plan **from the beginning**.
```python
cleaned = big_df.filter(...).withColumn(...)   # expensive cleaning
cleaned.count()                                 # runs the cleaning
cleaned.write.saveAsTable("silver")             # runs the cleaning AGAIN
```
Fixes: write once and read the result back; or `cache()` on classic compute (caching is restricted on serverless). Week 3 covers this.

> **Common mistake:** calling `df.count()` after every step "to check it". Each count re-runs the whole chain. On large data that can double or triple a job's runtime.

---

### 4. Narrow vs wide transformations: a first look at shuffles

- **Narrow:** each output partition needs only *one* input partition. Examples: `filter`, `select`, `withColumn`. Each task works on its own partition independently.
- **Wide:** an output partition needs rows from *many* input partitions. Examples: `groupBy`, `join`, `distinct`, `orderBy`. Spark must **shuffle**: redistribute rows across the cluster so that all rows with the same key end up together.

Example: `groupBy("country").count()`. Rows for "France" are spread across every partition. To count them, all the France rows have to travel to the same task. That network transfer, plus the disk writes behind it, is the **shuffle**, usually the most expensive part of a job.

Each shuffle splits the work into **stages**: stage 1 does everything up to the shuffle, and stage 2 continues after it. (Week 3 goes deep; today, learn to *spot* a shuffle in a plan.)

---

### 5. Reading `explain()`: your window into the plan

Spark turns your code into a **logical plan** (what to compute), optimises it (Catalyst optimizer), then picks a **physical plan** (how to compute it). `explain()` prints the physical plan, which you read **from the bottom up**.

Real output for:
```python
(spark.range(0, 100)
   .withColumn("even", F.col("id") % 2 == 0)
   .filter("even")
   .groupBy("even").count()
   .explain())
```
```
== Physical Plan ==
AdaptiveSparkPlan isFinalPlan=false
+- HashAggregate(keys=[even#17], functions=[count(1)])                    ← 5. final count per key
   +- Exchange hashpartitioning(even#17, 8), ENSURE_REQUIREMENTS          ← 4. SHUFFLE by key
      +- HashAggregate(keys=[even#17], functions=[partial_count(1)])      ← 3. partial count per partition
         +- Project [((id#16L % 2) = 0) AS even#17]                       ← 2. compute the column
            +- Filter ((id#16L % 2) = 0)                                  ← 1b. filter
               +- Range (0, 100, step=1, splits=4)                        ← 1a. source: 4 partitions
```
What to notice:
- **`Exchange`** = a shuffle. One `Exchange` means 2 stages.
- **Two `HashAggregate`s:** Spark counts *within each partition first* (partial), shuffles only those small partial counts, then combines them. Far less data moves than if it shuffled every row.
- The optimizer **rewrote your filter** to `id % 2 = 0` and placed it before the projection.
- **`AdaptiveSparkPlan`:** AQE (adaptive query execution) is on, so Spark may change the plan at runtime.

---

### 6. Spark Connect: what's different on serverless (Free Edition)

**What:** in classic Spark, your notebook *is* the driver. With **Spark Connect** (used by Databricks serverless), your notebook is a thin **client** that sends the plan to a remote Spark server, which executes it and returns results.

**What this changes for you:**

| | Classic compute | Serverless (Spark Connect) |
|---|---|---|
| RDD API, `spark.sparkContext` | Available | **Not available.** Use DataFrame / SQL APIs |
| Spark UI | Available | **Not available.** Use the **query profile** |
| When a misspelled column errors | Usually when you define the transformation | **Often only when an action runs** (analysis is deferred) |
| Caching | `cache()` / `persist()` | Restricted (preview, newer environments only) |

**Why it matters in interviews:** being able to say "on serverless, analysis is deferred, so errors surface at the action" shows hands-on, current experience. It also explains a confusing debugging moment: a typo in cell 3 that only fails in cell 9.

> **Deep dive (optional):** Databricks docs, "Compare Spark Connect to Spark Classic" and "Serverless compute limitations".

---

## 🛠️ Hands-on (25 min)

Create a **Python** notebook `day02_spark_basics` (serverless).

### Exercise 1 — See lazy evaluation (5 min)
```python
import time
from pyspark.sql import functions as F

t = time.time()
df = spark.range(0, 50_000_000)
ev = df.withColumn("sq", F.col("id") * F.col("id")).filter("id % 2 = 0")
print("define:", round(time.time() - t, 3), "s")

t = time.time()
print("rows:", ev.count())
print("action:", round(time.time() - t, 2), "s")
```
**Expected:** "define" is near 0 s; "action" takes noticeably longer; rows = **25,000,000**. Run the `count()` cell twice: it does the work again each time.

### Exercise 2 — Partitions and tasks (7 min)
You can't use `df.rdd.getNumPartitions()` on serverless (no RDDs), so count rows per partition with a DataFrame function instead:
```python
df4 = spark.range(0, 1000, 1, 4)      # ask for 4 partitions
display(df4.groupBy(F.spark_partition_id().alias("partition")).count().orderBy("partition"))
```
**Expected:** 4 rows (partitions 0–3), **250** rows each.

Now check the wine table from Day 1:
```python
wines = spark.table("workspace.default.wines_raw")
display(wines.groupBy(F.spark_partition_id().alias("partition")).count())
```
**Expected:** most likely a single partition holding all **32,780** rows. The table is small (a few MB), so Spark doesn't split it. **Question:** on a 32-core cluster, how many cores would work on a narrow transformation of this table? *(One. Think about what that means for a 50 GB table stored as one giant file.)*

### Exercise 3 — Read a plan (8 min)
```python
q = (wines.filter(F.col("price") > 100)
          .withColumn("country", F.trim(F.element_at(F.split("region", ","), -1)))
          .groupBy("country")
          .agg(F.count("*").alias("wines"), F.round(F.avg("rating"), 2).alias("avg_rating")))
q.explain()
```
Answer from the plan, before revealing:
1. Where is the filter on `price` applied?
2. Is there a shuffle? On what key?
3. Do you see partial and final aggregation?

<details markdown="1"><summary>What to look for</summary>

1. Near the bottom, at or next to the **Scan** of the table (often listed as `PushedFilters` / `DataFilters`). Spark pushed your filter down to the read.
2. Yes: `Exchange hashpartitioning(country, …)`. Shuffling by `country` brings each country's rows together.
3. Yes: a `HashAggregate` with `partial_count` / `partial_avg` *below* the Exchange, and the final `HashAggregate` *above* it.

Run `display(q)` and then open the **query profile** (the "See performance" link under the cell output) to see the same steps with row counts and time per step. That's the serverless replacement for the Spark UI.
</details>

### Exercise 4 — The deferred-error surprise (5 min)
```python
bad = wines.select("nmae")      # typo on purpose
print("defined without error?")
```
On serverless this cell will most likely **succeed**. Now run:
```python
bad.show()
```
It fails with an "unresolved column" error naming `nmae` and suggesting `name`. On classic compute, the first cell usually fails immediately.

**Lesson:** on serverless, an error message can point to a later cell than the one with the bug. Read the error text for the column or table name.

---

## 🎯 Interview questions (10 min)

### 🟢 Easy

**E1. What's the difference between a transformation and an action? Give examples.**
<details markdown="1"><summary>Model answer</summary>A transformation (`filter`, `select`, `withColumn`, `join`, `groupBy`) returns a new DataFrame describing work, but computes nothing; it's lazy. An action (`count`, `show`, `collect`, `write`) triggers Spark to optimise the accumulated plan and run it on the cluster. Example: chaining five filters takes milliseconds; the `count()` at the end does all the work.</details>

**E2. What are the driver and executors?**
<details markdown="1"><summary>Model answer</summary>The driver runs the main program: it builds and optimises the plan, splits it into stages and tasks, schedules them, and collects small results. Executors are worker processes on cluster nodes that run the tasks (one task per partition per core) and hold data in memory or on disk.</details>

**E3. What is a partition?**
<details markdown="1"><summary>Model answer</summary>A chunk of a DataFrame's rows. It's the unit of parallelism: one task processes one partition on one core. Partitions come from file splits when reading (~128 MB each by default), from shuffle settings after wide operations, or from an explicit `repartition`.</details>

### 🟡 Medium

**M1. Why is Spark lazy? What does that let it do?**
<details markdown="1"><summary>Model answer</summary>Seeing the whole chain before execution lets the Catalyst optimizer improve the plan: push filters down into the file scan (read less data), prune unused columns, combine consecutive steps into one pass, and pick join strategies. It also lets Spark rebuild lost partitions from the plan (lineage) if an executor fails. The downside: every action re-runs the plan unless results are saved or cached.</details>

**M2. What happens, step by step, when you call `df.count()`?**
<details markdown="1"><summary>Model answer</summary>(1) The driver takes the logical plan of everything that built `df`; (2) Catalyst analyses it (resolves columns and tables), optimises it, and chooses a physical plan; (3) the plan is split into stages at shuffle boundaries; (4) each stage becomes a set of tasks, one per partition, scheduled on executor cores; (5) for a count, each task counts its partition's rows (a partial count), and those small numbers are combined into the final count; (6) the result returns to the driver. With AQE, the plan can be re-optimised between stages using real statistics.</details>

**M3. Narrow vs wide transformations?**
<details markdown="1"><summary>Model answer</summary>Narrow: each output partition depends on one input partition (`filter`, `select`, `withColumn`), so there's no data movement. Wide: an output partition depends on many input partitions (`groupBy`, `join`, `distinct`, `orderBy`), so Spark shuffles data across the network by key. Shuffles create stage boundaries and are usually the costliest part of a job, so a lot of optimisation is about avoiding or shrinking them.</details>

### 🔴 Hard

**H1. In the plan for `groupBy(...).count()` there are two HashAggregate operators. Why?**
<details markdown="1"><summary>Model answer</summary>Spark does a **two-phase aggregation**. Before the shuffle, each task aggregates its own partition (`partial_count`), reducing millions of rows to one row per key per partition. Only these partial results are shuffled (`Exchange hashpartitioning`), and after the shuffle a final HashAggregate merges them. It's like combiners in MapReduce: it can cut shuffle volume by orders of magnitude. It works for algebraic aggregates (sum, count, min, max, avg as sum/count); exact `COUNT(DISTINCT)` needs more work.</details>

**H2. What changes for a data engineer when moving from classic clusters to serverless (Spark Connect)?**
<details markdown="1"><summary>Model answer</summary>(1) No RDD API or `sparkContext`, so old code using `.rdd`, `sc.parallelize` or broadcast variables via `sc` must move to DataFrame/SQL equivalents; (2) no Spark UI: you diagnose with the query profile; (3) analysis is deferred, so schema and name errors appear at action time; (4) most Spark configs can't be set (sizing and tuning are automatic), so you optimise through code and data layout rather than cluster knobs; (5) caching is restricted; (6) streaming uses `availableNow` / once triggers. Upsides: instant start, no cluster management, and per-use billing.</details>

### 🧩 Tricky scenario

**T1. A notebook reads a large table, cleans it, then runs `display(df)`, `df.count()` and `df.write.saveAsTable(...)`. It takes three times longer than expected. Why, and what would you change?**
<details markdown="1"><summary>Model answer</summary>Each of the three is an **action**, and each re-executes the whole read-and-clean plan from scratch, because Spark is lazy and doesn't keep intermediate results by default. So the expensive work runs three times. Fixes: (1) remove debugging actions (`display`, `count`) from production code; (2) write once, then run checks against the written table (cheap, and Delta keeps row counts in its statistics); (3) on classic compute, `cache()` a DataFrame that's genuinely reused, and unpersist it afterwards. Also check whether `display` is only showing a sample, while `count` and `write` scan everything.</details>

---

## 🎯 Interview drill+ (extra practice)
**How to use:** in today's 10-minute interview slot, do the questions above plus **any 3** from here. Finish the rest on Day 7 or in the Week 14 interview sprint. Say each answer out loud before opening it. In a real interview, *how you reason* scores as much as the final answer.

**What interviewers are really testing today:** whether you can predict what Spark will do (jobs, stages, shuffles, memory) from a piece of code, and diagnose slowness or crashes from symptoms.

### 🧩 Tricky scenarios
**S1. A job works on a dev sample but the **driver** runs out of memory in production. Executors look fine. Most likely causes?**
<details markdown="1"><summary>Model answer</summary>

Something is pulling data **to the driver**: `collect()`, `toPandas()`, `display()` on a huge result, a Python loop over rows, or broadcasting a table that turned out to be large (the broadcast is built via the driver). Fix: keep work distributed (write results to a table instead of collecting), aggregate before collecting, use `limit`, remove broadcast hints on tables that grew. Driver OOM ≠ 'add more executors'.

</details>

**S2. A small daily aggregate (~50 MB) is written as hundreds of tiny files. Why, and how do you fix it?**
<details markdown="1"><summary>Model answer</summary>

The final stage after a shuffle had many partitions (classic default `spark.sql.shuffle.partitions = 200`), and each partition writes at least one file. On Databricks, **Adaptive Query Execution** usually coalesces small shuffle partitions automatically and optimized writes help; if you still see it: `coalesce(n)` before writing a small result, enable optimized writes / auto compaction, or `OPTIMIZE` the table. Small files hurt every future read.

</details>

**S3. A stage has 200 tasks: 199 finish in about a minute; one runs for 40 minutes. What is it and what do you do?**
<details markdown="1"><summary>Model answer</summary>

**Data skew**: one partition (one key, e.g. `country = 'US'` or `customer_id = NULL`) has far more rows than the rest. Confirm with task metrics (input size/records per task) in the Spark UI or the query profile. Fixes: AQE's skew-join handling (on by default on Databricks), filter or separately handle NULL/'unknown' keys, broadcast the smaller side, or **salt** the hot key (add a random suffix, aggregate twice). More executors won't help, since one task does all the work.

</details>

### 🔍 Predict the output / spot the problem
**P1. With an explicit schema: `df = spark.read.schema(s).csv(path)`, `df2 = df.filter('price > 50').select('name')`. How many Spark jobs have run so far? What about after `df2.count()`?**
<details markdown="1"><summary>Model answer</summary>

**Zero** so far: reading with an explicit schema and applying transformations only builds a plan (with `inferSchema=True`, the read itself would trigger a job to sample the data). `df2.count()` is an action, so it triggers execution (one job, possibly several stages depending on the plan).

</details>

**P2. Spot the problem: `for c in df.columns: df = df.withColumn(c, F.trim(F.col(c)))` on a 300-column table.**
<details markdown="1"><summary>Model answer</summary>

Each `withColumn` adds a projection to the logical plan; 300 of them create a very deep plan that is slow to analyse and can even hit stack/planning limits. Build all expressions in **one** `select` (or `withColumns` with a dict): `df.select([F.trim(F.col(c)).alias(c) for c in df.columns])`.

</details>

**P3. Spot the problem: `for d in dates: print(d, df.filter(F.col('date') == d).count())` over 60 dates.**
<details markdown="1"><summary>Model answer</summary>

60 separate actions = the source is scanned up to 60 times. Do it in one pass: `df.filter(F.col('date').isin(dates)).groupBy('date').count()`. (Caching could help in classic compute, but one aggregation is the real fix and works on serverless too.)

</details>

### 🔗 Follow-up chain
**F1. L1: "What is a stage?" → L2: "What decides where one stage ends and the next begins?" → L3: "A pipeline does `groupBy(customer_id)` and then joins on `customer_id`. Can you avoid one of the shuffles?"**
<details markdown="1"><summary>Model answer</summary>

**L1:** a set of tasks that run the same narrow operations on different partitions, with no data movement between them.
**L2:** a **shuffle** (wide dependency): `groupBy`, `join` (non-broadcast), `distinct`, `orderBy`, `repartition`. Data must be redistributed by key, so a new stage starts.
**L3:** yes, often. If both sides end up hash-partitioned by `customer_id` with compatible partitioning, Spark can reuse it and skip an exchange; check `explain()` for `Exchange` nodes. Other options: broadcast the smaller side (no shuffle of the big side), or aggregate *before* joining so less data moves. Always verify in the plan rather than assuming.

</details>

### ⚡ Rapid-fire (answer in one breath, then click)

**R1. How many tasks does a stage have?**
<details markdown="1"><summary>Answer</summary>One task per partition of the data that stage processes.</details>

**R2. What is AQE?**
<details markdown="1"><summary>Answer</summary>Adaptive Query Execution: re-optimises at runtime using actual shuffle statistics: coalesces partitions, switches to broadcast joins, splits skewed partitions.</details>

**R3. repartition vs coalesce?**
<details markdown="1"><summary>Answer</summary>`repartition(n)` does a full shuffle to exactly n balanced partitions (can increase); `coalesce(n)` merges partitions without a full shuffle (decrease only, can be unbalanced).</details>

**R4. Is `cache()` immediate?**
<details markdown="1"><summary>Answer</summary>No, it's lazy: data is cached when the next action computes it. (Restricted on serverless.)</details>

**R5. Why do errors in Spark Connect sometimes appear late?**
<details markdown="1"><summary>Answer</summary>The plan is sent to the server and analysed/executed lazily, so some errors only surface at the action.</details>

## 🏗️ System design (10 min): SD-01 part 2
Read **Tuesday — WHAT: requirements and numbers** of [SD-01: nightly sales from 400 stores](../../system-design/SD-01-retail-pos-nightly-batch.md#-tuesday--what-requirements-and-numbers-10-min). Guess first, then read.

## 📌 Key takeaways
1. Spark splits data into **partitions**. **One task = one partition = one core.** Partition count controls parallelism.
2. **Transformations are lazy; actions run the plan**, and every action runs it from the start.
3. **Wide transformations shuffle** data by key and create stage boundaries. `Exchange` in a plan = a shuffle.
4. Read `explain()` **bottom-up**. Look for pushed filters, Exchanges and two-phase aggregation.
5. Serverless = **Spark Connect**: no RDDs or Spark UI, and errors may appear at action time.

## ✅ Checklist
- [ ] Measured lazy vs action timing
- [ ] Counted rows per partition with `spark_partition_id()`
- [ ] Explained a plan with a shuffle and two-phase aggregation
- [ ] Saw a deferred error on serverless
- [ ] Answered the interview questions aloud · logged in [progress.csv](../../progress.csv)

## 🔗 Go deeper
- Concepts: [Spark section](../../../01-data-engineering/interview-prep/01-concepts-cheatsheet.md#5-spark) · [Spark/Delta performance §1](../../../01-data-engineering/interview-prep/04-spark-delta-performance.md#1-how-spark-runs-your-code) · Questions: [E2 narrow vs wide](../../../01-data-engineering/interview-prep/questions/E-spark.md)
- Your course material: `I:\Learning\Spark-Programming-In-Python-master\01-HelloSpark`, `02-spark-dataframe-demo.ipynb`
- Docs: "Compare Spark Connect to Spark Classic"; "Query profile"

**Tomorrow:** reading data properly with explicit schemas, transforming it, and handling bad records. [Day 3 →](day-003-dataframes-reading-and-transforming.md)
