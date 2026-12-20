# Day 6 — Mini-project: medallion pipeline v0

| | |
|---|---|
| **Phase · Week** | 1 · Week 1: Foundations |
| **Time** | 60 min (Learn 10 · Build 35 · Interview 10 · Wrap-up 5) |
| **You'll need** | Files in `/Volumes/workspace/default/raw/`; everything from days 1–5 |
| **By the end you can** | Design Bronze/Silver/Gold layers and their responsibilities · capture ingestion metadata · deduplicate and quality-check in Silver · build Gold tables · **prove** your pipeline is safe to rerun |

[← Day 5](day-005-delta-lake-fundamentals.md) · [Syllabus](../../SYLLABUS.md) · [Day 7 →](day-007-week-1-review-and-mock.md)

---

## 🔁 Warm-up (5 min)

**1. Why is a daily job that uses `mode("append")` dangerous?**
<details markdown="1"><summary>Answer</summary>If it reruns (after a failure or by mistake), the same rows are appended again: duplicates and inflated totals. Use overwrite with `replaceWhere` for the slice, or MERGE on a key.</details>

**2. How do you undo a bad write to a Delta table?**
<details markdown="1"><summary>Answer</summary>Find the last good version in `DESCRIBE HISTORY`, verify it with `VERSION AS OF`, then `RESTORE TABLE t TO VERSION AS OF n`. Check first whether legitimate writes came after the bad one.</details>

**3. What does MERGE require of the source data?**
<details markdown="1"><summary>Answer</summary>At most one source row per target row, i.e. unique keys in the source batch. Deduplicate first.</details>

---

## 📖 Learn (10 min)

### 1. What each layer is responsible for

| Layer | Purpose | Rules | Our tables |
|---|---|---|---|
| **Bronze** | A faithful copy of what arrived | Don't change values; keep every row; add **ingestion metadata** (when, from which file); loose types (strings) so nothing is lost | `workspace.bronze.wine_prices_raw` |
| **Silver** | Clean, typed, deduplicated, trustworthy entities | Cast types; standardise values; deduplicate by business key; apply quality rules; route bad rows to **quarantine** | `workspace.silver.wines`, `workspace.silver.wines_quarantine` |
| **Gold** | Business-ready answers | Aggregations, KPIs and business logic for specific uses (dashboards, ML features) | `workspace.gold.wine_stats_by_country_variety`, `workspace.gold.top_rated_wines` |

**Why keep Bronze untouched?** When a bug is found in Silver logic (like Day 1's escape problem, or a timezone conversion), you fix the code and **rebuild Silver and Gold from Bronze**, with no need to re-fetch from the source, which may not even keep history.

**Why ingestion metadata?** `_ingested_at` and `_source_file` answer "where did this row come from?" during investigations, and let you reload or delete one file's rows precisely.

### 2. Idempotency: the property you must prove

A pipeline step is **idempotent** if running it twice with the same input leaves exactly the same result as running it once. Pipelines *will* be rerun: retries after failures, backfills, someone clicking "Run" twice.

| Write pattern | Idempotent? | Why |
|---|---|---|
| `append` | ❌ | A rerun adds the rows again |
| `overwrite` (whole table) | ✅ (for full rebuilds) | The result is always "exactly this input". Expensive for big tables |
| `overwrite` + `replaceWhere "<slice>"` | ✅ | Replaces just the slice being loaded (a date, a file), atomically |
| `MERGE` on a business key | ✅ | Existing keys are updated, not duplicated |

Today's design: Bronze replaces **per source file** (`replaceWhere _source_file = …`); Silver and Gold are **full rebuilds** (overwrite), which is fine at 32k rows. In Weeks 5–6 you'll make Silver incremental with MERGE.

---

## 🛠️ Build (35 min)

Create a Python notebook `day06_medallion_v0`. Build it cell by cell, run each cell, and check the expected numbers.

### Cell 1 — Setup: schemas for each layer
```python
from pyspark.sql import functions as F
from pyspark.sql import Window

for schema in ["bronze", "silver", "gold"]:
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS workspace.{schema}")

SOURCE_FILE = "/Volumes/workspace/default/raw/wine-prices.csv"
```

### Cell 2 — Bronze: raw strings + metadata, replaced per file
```python
bronze_schema = """row_idx STRING, name STRING, grape STRING, region STRING,
                   variety STRING, rating STRING, notes STRING, price STRING"""   # all STRING: nothing can fail to parse

bronze_df = (spark.read
    .option("header", True)
    .option("escape", '"')                   # Day 1's lesson
    .schema(bronze_schema)
    .csv(SOURCE_FILE)
    .withColumn("_source_file", F.col("_metadata.file_path"))
    .withColumn("_ingested_at", F.current_timestamp()))

(bronze_df.write
    .mode("overwrite")
    .option("replaceWhere", f"_source_file = '{SOURCE_FILE}'")   # replace only this file's rows
    .saveAsTable("workspace.bronze.wine_prices_raw"))

print(spark.table("workspace.bronze.wine_prices_raw").count())   # Expected: 32780
```
> **First run note:** on the very first run the table doesn't exist yet. If `replaceWhere` complains, run once with plain `mode("overwrite")` (no `replaceWhere`), then switch back. Check whether `_metadata.file_path` shows the path as `dbfs:/Volumes/...` or `/Volumes/...` in your workspace, and use that exact string in `SOURCE_FILE`.

### Cell 3 — Silver: types, cleaning, quality rules, quarantine, dedupe
**Your task:** write Silver from Bronze, following these rules. Try it yourself, then compare with the solution.
1. Cast `rating` to DOUBLE and `price` to DECIMAL(10,2) using **try_cast** (so bad values become NULL instead of failing the job).
2. Drop `row_idx` and `grape`. Trim `variety`; empty becomes `'Unknown'`.
3. Add `country` (last part of `region`) and `vintage` (from Day 3).
4. **Quality rules**: a row is *invalid* if `name` is NULL, `price` is NULL or ≤ 0, or `rating` is NULL or outside 80–100. Invalid rows go to `workspace.silver.wines_quarantine`, with a `_dq_reason` column.
5. **Deduplicate** valid rows: one row per `name`, keeping the highest `rating`, then the highest `price` as a tie-breaker.
6. Keep `_source_file` and `_ingested_at` for lineage.

<details markdown="1"><summary>Solution</summary>

```python
bronze = spark.table("workspace.bronze.wine_prices_raw")

typed = (bronze
  .withColumn("rating", F.expr("try_cast(rating AS DOUBLE)"))
  .withColumn("price",  F.expr("try_cast(price AS DECIMAL(10,2))"))
  .drop("row_idx", "grape")
  .withColumn("variety", F.when(F.trim("variety").isNull() | (F.trim("variety") == ""), "Unknown")
                          .otherwise(F.trim("variety")))
  .withColumn("country", F.trim(F.element_at(F.split("region", ","), -1)))
  .withColumn("vintage", F.expr("try_cast(nullif(regexp_extract(name, '(19|20)\\\\d{2}', 0), '') AS INT)")))

dq_reason = (F.when(F.col("name").isNull(), "missing name")
              .when(F.col("price").isNull() | (F.col("price") <= 0), "invalid price")
              .when(F.col("rating").isNull() | ~F.col("rating").between(80, 100), "invalid rating"))

checked = typed.withColumn("_dq_reason", dq_reason)

quarantine = checked.filter(F.col("_dq_reason").isNotNull())
valid      = checked.filter(F.col("_dq_reason").isNull()).drop("_dq_reason")

w = Window.partitionBy("name").orderBy(F.desc("rating"), F.desc("price"))
silver = (valid.withColumn("_rn", F.row_number().over(w))
               .filter("_rn = 1").drop("_rn"))

quarantine.write.mode("overwrite").saveAsTable("workspace.silver.wines_quarantine")
silver.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable("workspace.silver.wines")

print("quarantined:", spark.table("workspace.silver.wines_quarantine").count())   # Expected: 0 for this file
print("silver:", spark.table("workspace.silver.wines").count())                    # Expected: 32726
```
**Why 32,726?** Bronze has 32,780 rows; 51 names appear more than once (54 extra rows); 32,780 − 54 = 32,726.

**Why 0 quarantined?** This file is clean once read with the right escape. Prove the quarantine works: temporarily read Bronze *without* `escape='"'` and rerun Silver. You'll see **2,265** rows quarantined as "invalid price": the Day 1 bug, now caught automatically instead of silently.
</details>

### Cell 4 — Gold: two business tables
1. `gold.wine_stats_by_country_variety`: per country and variety, the number of wines, average rating and average price, for groups with **at least 50 wines**, ordered by average rating.
2. `gold.top_rated_wines`: wines rated **95+**, with name, country, variety, vintage, rating and price.

<details markdown="1"><summary>Solution + expected output</summary>

```python
silver = spark.table("workspace.silver.wines")

stats = (silver.groupBy("country", "variety")
  .agg(F.count("*").alias("wines"),
       F.round(F.avg("rating"), 2).alias("avg_rating"),
       F.round(F.avg("price"), 2).alias("avg_price"))
  .filter("wines >= 50")
  .orderBy(F.desc("avg_rating")))
stats.write.mode("overwrite").saveAsTable("workspace.gold.wine_stats_by_country_variety")

top = (silver.filter("rating >= 95")
  .select("name", "country", "variety", "vintage", "rating", "price"))
top.write.mode("overwrite").saveAsTable("workspace.gold.top_rated_wines")

print(spark.table("workspace.gold.wine_stats_by_country_variety").count())   # Expected: 38
print(spark.table("workspace.gold.top_rated_wines").count())                 # Expected: 2528
display(spark.table("workspace.gold.wine_stats_by_country_variety").limit(5))
```
Real output (top 5 by average rating):

| country | variety | wines | avg_rating | avg_price |
|---|---|---:|---:|---:|
| France | Collectible | 99 | 93.90 | 191.26 |
| Portugal | Collectible | 61 | 93.52 | 170.31 |
| France | Unknown | 60 | 92.65 | 171.08 |
| France | Sparkling & Champagne | 470 | 92.00 | 80.72 |
| France | Red Wine | 5460 | 91.97 | 83.37 |

Note "France / Unknown" ranks third: those 60 wines have no variety. Is that a useful insight or a data gap to fix upstream? Write a one-line note on it; that's the judgement interviewers ask about.
</details>

### Cell 5 — Prove idempotency (the most important cell today)
Run this check, then **re-run cells 2–4** and run the check again:
```python
def snapshot():
    return {t: spark.table(t).count() for t in [
        "workspace.bronze.wine_prices_raw", "workspace.silver.wines",
        "workspace.silver.wines_quarantine", "workspace.gold.wine_stats_by_country_variety",
        "workspace.gold.top_rated_wines"]}

print(snapshot())
```
**Expected both times:** `{bronze: 32780, silver: 32726, quarantine: 0, stats: 38, top: 2528}`. Identical results, so the pipeline is idempotent.

**Now see what non-idempotent looks like.** In a scratch cell, append Bronze again:
```python
bronze_df.write.mode("append").saveAsTable("workspace.bronze.wine_prices_raw")
print(spark.table("workspace.bronze.wine_prices_raw").count())   # 65560: every row twice
```
Rerun Silver: does deduplication hide the problem? *(Yes: Silver dedupes by name, so its count stays 32,726. But Bronze is now wrong, and any table without dedupe would double.)* Fix Bronze by rerunning Cell 2 with `replaceWhere`; the count returns to 32,780.

### Cell 6 — Write a 5-line README (in a Markdown cell)
Document: sources; each table and its grain; quality rules; how reruns are safe; one known data issue (e.g. "60 French wines have no variety"). Writing this now is practice for explaining projects in interviews.

---

## 🎯 Interview questions (10 min)

### 🟢 Easy

**E1. What are the Bronze, Silver and Gold layers?**
<details markdown="1"><summary>Model answer</summary>Bronze holds raw data as received, plus ingestion metadata, so it can be reprocessed. Silver holds cleaned, typed, deduplicated and validated entities: the trustworthy, reusable layer. Gold holds business-level tables (aggregates, KPIs, features) built for specific consumers like dashboards or ML. Each layer has a clear responsibility, which makes pipelines easier to debug, rebuild and govern.</details>

**E2. Why add `_ingested_at` and `_source_file` columns?**
<details markdown="1"><summary>Model answer</summary>Traceability and recovery: they show when and from which file every row arrived, which helps investigate bad data, reload or delete one file's rows precisely, and measure latency and freshness.</details>

### 🟡 Medium

**M1. How do you make a pipeline safe to rerun?**
<details markdown="1"><summary>Model answer</summary>Make every write idempotent: overwrite the exact slice being processed with `replaceWhere` (per date or per source file), or MERGE on a business key instead of appending. Deduplicate inputs before a MERGE. Rely on atomic commits (Delta), so a failed run leaves no partial data. Then *prove* it: run twice and compare counts and totals. In my wine pipeline, Bronze is replaced per source file, and Silver and Gold are rebuilt, so a second run produces identical counts.</details>

**M2. Why quarantine bad rows instead of dropping them?**
<details markdown="1"><summary>Model answer</summary>Dropped rows vanish without a trace, so totals are silently understated and nobody knows. Quarantined rows, with a reason column, can be counted, alerted on, investigated, fixed and replayed. It also gives a quality metric over time (quarantine rate). Dropping is acceptable only for data that's known to be useless.</details>

### 🔴 Hard

**H1. Your Silver step deduplicates, so appending Bronze twice didn't change Silver's count. Is the pipeline therefore fine?**
<details markdown="1"><summary>Model answer</summary>No. Deduplication *masks* the problem; it doesn't make the write idempotent. Bronze is now wrong (twice the rows), which wastes storage and compute, misleads anyone querying Bronze, and breaks any other consumer that doesn't dedupe (e.g. a row-count reconciliation or an audit). Deduplication can also pick a *different* surviving row on ties, making results non-deterministic. The fix belongs at the write: replace per file or slice, or MERGE. Deduplication handles genuine source duplicates, not our own reruns.</details>

### 🧩 Tricky scenario (a real interview question: RQ-002)

**T1. "Yesterday's pipeline failed halfway. You reran it this morning and revenue went up 40%. What went wrong, and how do you prevent it?"**
<details markdown="1"><summary>Model answer</summary>The write wasn't idempotent. The failed run had already committed part of the day's data (for example several small appends, or one append per batch), and the rerun appended the whole day again, so the rows from the failed run were counted twice. To fix the data: delete that day's rows and reload them once (or `replaceWhere` the date from source), or `RESTORE` the table to the version before the failed run and rerun once. Then recompute downstream aggregates. To prevent it: write with MERGE on `order_id`, or overwrite the date partition with `replaceWhere`, as one atomic commit; add a uniqueness check on `order_id` that fails the job; and reconcile daily revenue with the source system. You can see this exact failure reproduced in [drill 2](../../../01-data-engineering/interview-prep/drills/02_idempotency.py).
</details>

---

## 🎯 Interview drill+ (extra practice)
**How to use:** in today's 10-minute interview slot, do the questions above plus **any 3** from here. Finish the rest on Day 7 or in the Week 14 interview sprint. Say each answer out loud before opening it. In a real interview, *how you reason* scores as much as the final answer.

**What interviewers are really testing today:** pipeline design judgement: idempotency, backfills, data quality, testing and operations, not just whether you know the layer names.

### 🧩 Tricky scenarios
**S1. Finance changes a business rule and wants **6 months** of Silver and Gold recomputed. How do you do it safely?**
<details markdown="1"><summary>Model answer</summary>

Rebuild from **Bronze** (that's why it exists), in date-range chunks (e.g. one week at a time) using slice replaces (`replaceWhere` on the date range) so each chunk is idempotent and restartable. Version the rule in code, run on a copy or compare old vs new outputs (row counts, totals per day) before switching, notify consumers, and use Delta history to roll back if needed. Use jobs compute and run it off-peak.

</details>

**S2. Two dashboards show different 'monthly revenue' for the same month, and both teams say theirs is right. What do you do?**
<details markdown="1"><summary>Model answer</summary>

Usually not a bug but **two definitions** (gross vs net of returns, order date vs ship date, including tax or not). Get the definitions written down, agree one with the business owner, implement it **once** in a Gold table or a governed metric definition, and have both dashboards read that. In interviews, this shows you know data engineering is also about semantics, not just pipelines.

</details>

**S3. A vendor re-uploads a corrected file with the **same file name**. Your incremental loader skips it. Why, and what should happen?**
<details markdown="1"><summary>Model answer</summary>

Loaders that track processed files by **path** (including Auto Loader by default, where `cloudFiles.allowOverwrites` is false) treat a same-named file as already processed. Decide the contract: either the vendor uses new names/versions per upload (best), or you track files by path + modification time/checksum and **replace** the affected slice when a new version arrives (see SD-01).

</details>

**S4. Bronze has grown to 40 TB and the storage bill keeps climbing. Can you just delete old Bronze?**
<details markdown="1"><summary>Model answer</summary>

Not 'just'. Bronze is your replay source and may be needed for audits. Agree a **retention policy** with data owners and compliance (e.g. keep 13 months hot, archive older raw files to a cool/archive tier, delete beyond the legal requirement), then implement it with scheduled deletes + VACUUM. Also check for duplicated copies and compression (Delta vs raw CSV).

</details>

### 🔍 Spot the problem
**P1. Silver deduplicates with `df.dropDuplicates(['name'])`. Rerunning sometimes changes which price is kept. Why?**
<details markdown="1"><summary>Model answer</summary>

`dropDuplicates` keeps an **arbitrary** row per key; which one depends on partitioning and timing, so results aren't deterministic. Use a window with an explicit order: `row_number() OVER (PARTITION BY name ORDER BY rating DESC, price DESC, _ingested_at DESC)` and keep `rn = 1`. Deterministic tiebreakers = reproducible pipelines.

</details>

**P2. Quarantine rule: `price IS NULL OR price <= 0` after `try_cast(price AS DECIMAL(10,2))`. Suddenly 30% of rows are quarantined after a source change. The prices look fine in the raw file, e.g. `1,200.00`. What happened?**
<details markdown="1"><summary>Model answer</summary>

The source started formatting numbers with **thousands separators**; `try_cast('1,200.00' AS DECIMAL)` returns NULL, so valid rows hit the NULL rule. The quarantine did its job (nothing wrong reached Gold). Fix the parsing (strip separators per the agreed format, or use a locale-aware parse) and **reprocess the quarantined rows**.

</details>

### 🔗 Follow-up chain
**F1. L1: "How do you test a pipeline like this?" → L2: "What's the difference between unit tests and data quality checks?" → L3: "How would you prove idempotency automatically?"**
<details markdown="1"><summary>Model answer</summary>

**L1:** unit tests for transformation functions on small fixture DataFrames; integration tests running the pipeline end to end on a fixture dataset; data quality checks on every production run.
**L2:** unit tests check **your code** with known inputs before deployment (CI). Data quality checks check **the data** at runtime (nulls, ranges, uniqueness, reconciliation), because inputs change even when code doesn't.
**L3:** in CI, run the pipeline twice on the same fixture and assert the output tables are identical (row counts, per-key checksums, or `EXCEPT ALL` both ways returns nothing). Also run with one input duplicated to prove deduplication.

</details>

### ⚡ Rapid-fire (answer in one breath, then click)

**R1. Why keep Bronze as strings?**
<details markdown="1"><summary>Answer</summary>So no row is lost to a type error; typing and validation happen in Silver.</details>

**R2. Where should deduplication happen?**
<details markdown="1"><summary>Answer</summary>In Silver, with deterministic ordering, by the business key.</details>

**R3. Who is Gold for?**
<details markdown="1"><summary>Answer</summary>Consumers: BI, analysts, ML features, apps. Shaped for their questions, with agreed metric definitions.</details>

**R4. What is `_metadata.file_path`?**
<details markdown="1"><summary>Answer</summary>A hidden file-metadata column available when reading files; record it for lineage.</details>

**R5. Append-only Bronze + rerun: duplicates?**
<details markdown="1"><summary>Answer</summary>Yes, unless loads replace per file/slice or Silver deduplicates. That's why every layer needs an idempotency story.</details>

## 🏗️ System design (10 min): SD-01 part 6
Read **Saturday — BUILD A SLICE (~20 min)** of [SD-01: nightly sales from 400 stores](../../system-design/SD-01-retail-pos-nightly-batch.md#-saturday--build-a-slice-20-min-free-edition). Guess first, then read.

## 📌 Key takeaways
1. **Bronze = untouched + metadata**, **Silver = clean, typed, deduped, validated**, **Gold = business answers**.
2. Bronze as all-STRING means nothing is lost at ingestion; typing happens in Silver with `try_cast`, plus quarantine.
3. **Idempotency must be proven**: run twice, compare counts.
4. Deduplication in Silver **doesn't excuse** non-idempotent writes upstream.
5. A short README per pipeline is the habit that makes you good at explaining projects.

## ✅ Checklist
- [ ] Bronze 32,780 · Silver 32,726 · Quarantine 0 · Gold stats 38 · Top rated 2,528
- [ ] Ran the pipeline twice with identical counts
- [ ] Reproduced the append duplicate (65,560) and fixed it
- [ ] (Bonus) Showed quarantine catching 2,265 rows when `escape` is removed
- [ ] README cell written · [progress.csv](../../progress.csv)

## 🔗 Go deeper
- Concepts: [idempotency §10](../../../01-data-engineering/interview-prep/01-concepts-cheatsheet.md#10-failure-recovery), [data quality §8](../../../01-data-engineering/interview-prep/01-concepts-cheatsheet.md#8-data-quality) · Questions: [C1 explain your pipeline](../../../01-data-engineering/interview-prep/questions/C-pipeline-design.md), [C4 idempotency](../../../01-data-engineering/interview-prep/questions/C-pipeline-design.md), [I1 quality](../../../01-data-engineering/interview-prep/questions/I-data-quality.md)
- Course labs this mirrors: [Lab 4 (Bronze)](../../../01-data-engineering/databricks-course/labs/lab-4.md), [Lab 5 (Silver/Gold)](../../../01-data-engineering/databricks-course/labs/lab-5.md). You'll redo them the declarative way in Week 8.

**Tomorrow:** review the week, a mock interview, and two tricky scenarios. [Day 7 →](day-007-week-1-review-and-mock.md)
