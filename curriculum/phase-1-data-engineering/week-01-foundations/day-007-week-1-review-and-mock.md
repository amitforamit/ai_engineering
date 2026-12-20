# Day 7 — Week 1 review + mock interview

| | |
|---|---|
| **Phase · Week** | 1 · Week 1: Foundations |
| **Time** | 60 min (Quiz 15 · Tricky scenarios 15 · Mock interview 20 · Reflection 10) |
| **Covers** | Days 1–6: lakehouse and Databricks, Spark execution, reading and transforming, aggregations and joins, Delta Lake, medallion and idempotency |

[← Day 6](day-006-mini-project-medallion-v0.md) · [Syllabus](../../SYLLABUS.md) · Next week: Spark SQL, semi-structured data and tricky types (Day 8)

**How to use today:** do everything *without notes* first. Mark each answer ✅ (correct and confident), 🟡 (partly) or ❌. Every 🟡/❌ goes in the reflection table at the end, and you revisit that day's lesson section.

---

## Part 1 — Rapid quiz (15 min, ~1 min each)

**Q1. Name three things a lakehouse provides that a plain data lake doesn't.**
<details markdown="1"><summary>Answer</summary>ACID transactions; UPDATE/DELETE/MERGE; schema enforcement and evolution; time travel; governance (fine-grained permissions, lineage); performance features (statistics, data skipping). Any three. *(Day 1)*</details>

**Q2. Write the full name of a table called `orders` in schema `silver` of catalog `prod`. What's a volume path for a file `x.csv` in volume `landing` of the same schema?**
<details markdown="1"><summary>Answer</summary>`prod.silver.orders` · `/Volumes/prod/silver/landing/x.csv`. *(Day 1)*</details>

**Q3. You drop a managed table and an external table. What happens to the data files in each case?**
<details markdown="1"><summary>Answer</summary>Managed: files are deleted (recoverable with UNDROP within the retention window). External: only metadata is removed; files stay at their location. *(Day 1)*</details>

**Q4. Data has 4 partitions; the cluster has 64 cores. How many cores work on a `filter`?**
<details markdown="1"><summary>Answer</summary>4: one task per partition. The other 60 cores sit idle. Parallelism is limited by partition count. *(Day 2)*</details>

**Q5. Which of these are actions: `filter`, `count`, `withColumn`, `write.saveAsTable`, `groupBy().agg()`, `show`?**
<details markdown="1"><summary>Answer</summary>`count`, `write.saveAsTable`, `show`. The others are lazy transformations. *(Day 2)*</details>

**Q6. In `explain()` output, what does `Exchange` mean, and why are there two `HashAggregate` steps around it?**
<details markdown="1"><summary>Answer</summary>`Exchange` = a shuffle (rows redistributed by key; a stage boundary). Two HashAggregates = two-phase aggregation: partial aggregates per partition before the shuffle, and a final merge after it, which shrinks the data that's shuffled. *(Day 2)*</details>

**Q7. Why can a misspelled column name fail several cells later on serverless?**
<details markdown="1"><summary>Answer</summary>Serverless uses Spark Connect, which defers analysis (name resolution) until an action executes the plan. *(Day 2)*</details>

**Q8. Which CSV option fixes doubled quotes (`""`) inside quoted fields, and what was the symptom in the wine data?**
<details markdown="1"><summary>Answer</summary>`escape='"'`. Symptom: on 2,265 rows, columns shifted and note text landed in `price`, so `price` was inferred as STRING (or became NULL under an explicit schema), with no error raised. *(Days 1 and 3)*</details>

**Q9. PERMISSIVE vs DROPMALFORMED vs FAILFAST: which for Bronze, and why?**
<details markdown="1"><summary>Answer</summary>PERMISSIVE, with a corrupt-record or rescued-data column: nothing is lost, and bad rows can be counted and fixed. DROPMALFORMED loses data silently; FAILFAST stops the whole load. *(Day 3)*</details>

**Q10. `filter(col("variety") != "Red Wine")`: which rows disappear unexpectedly?**
<details markdown="1"><summary>Answer</summary>Rows where `variety` is NULL, because `NULL != 'Red Wine'` is NULL, not true. *(Day 3)*</details>

**Q11. What's the difference between `left_semi` and `inner` joins in output columns and row counts?**
<details markdown="1"><summary>Answer</summary>Semi: left columns only, each left row at most once (existence filter). Inner: columns from both sides, and a left row repeated once per match. *(Day 4)*</details>

**Q12. Two orders for a wine joined to a catalogue that lists the wine 3 times: how many rows, and what's the bug called?**
<details markdown="1"><summary>Answer</summary>6 rows: fan-out from a non-unique join key. Deduplicate the catalogue or join on a unique key. *(Day 4)*</details>

**Q13. Explain how Delta makes a multi-file write atomic.**
<details markdown="1"><summary>Answer</summary>Data files are written first (invisible), then a single commit JSON is written to `_delta_log` with the next version number. Readers only see files referenced by committed versions, so a crash before the commit leaves no visible partial data. *(Day 5)*</details>

**Q14. You need to undo an UPDATE that ran without a WHERE clause. Which commands, in order?**
<details markdown="1"><summary>Answer</summary>`DESCRIBE HISTORY t` (find the bad version) → `SELECT … FROM t VERSION AS OF n-1` (verify) → check for later legitimate writes → `RESTORE TABLE t TO VERSION AS OF n-1` → rerun downstream jobs. *(Day 5)*</details>

**Q15. Which write patterns are idempotent: append, overwrite, overwrite + replaceWhere, MERGE?**
<details markdown="1"><summary>Answer</summary>Overwrite (for full rebuilds), overwrite + replaceWhere (for a slice), and MERGE on a business key. Append is not idempotent. *(Days 5–6)*</details>

**Score:** ___ / 15. Aim for 12+. Below 10? Re-read the 📖 sections of the days where you missed questions before starting Week 2.

---

## Part 2 — Tricky scenarios (15 min)

Spend about 5 minutes on each: write bullet points before revealing.

### Scenario A: "The new export"
The wine supplier moves to a new export tool. The next morning:
- Bronze row count is normal (32,790).
- Silver quarantine jumps from 0 to **1,140** rows, all "invalid rating".
- Two new columns appear in the file: `sku` and `currency`.
- Gold dashboards look normal, but finance asks why *Collectible* wines' average price jumped 8%.

What happened, and what do you do?

<details markdown="1"><summary>Model answer</summary>

**Hypotheses, ranked:**
1. **Format change in `rating`:** the new tool may write ratings as `"91/100"` or with a decimal comma (`"91,0"`). `try_cast` turns those into NULL, which the quality rule then quarantines. Check: `SELECT rating FROM bronze … WHERE try_cast(rating AS DOUBLE) IS NULL LIMIT 20`.
2. **The new columns shifted positions.** If the reader maps columns *by position* using an explicit schema (as our Bronze does), adding `sku` and `currency` in the middle of the file shifts every later column. That could also explain the price change: a different column is now being read as `price`. Check the header against the schema.
3. **Currency:** a new `currency` column suggests some prices may now be in EUR or GBP. Averages mixing currencies would explain the 8% shift in *Collectible* wines (many are French imports).

**Actions:**
- **Contain:** hold the Gold refresh (or mark the dashboards as stale), since quarantine growth means Silver is incomplete.
- **Diagnose** with the queries above; compare the old and new file headers.
- **Fix:** read by **header name**, not position (or update the schema to include `sku` and `currency`); parse the new rating format explicitly; convert prices to one currency using a rates table (or filter to the expected currency) before aggregating.
- **Reprocess:** rerun Silver and Gold from Bronze. Because the pipeline is idempotent, a rerun is safe.
- **Prevent:** a schema-drift check (alert when the header changes); a quarantine-rate alert (e.g. > 1%); a data contract with the supplier (agreed columns, formats, change notice).
</details>

### Scenario B: "The double run"
A scheduler bug triggers your daily pipeline twice, 2 minutes apart, and the runs overlap. Afterwards:
- Bronze has the day's rows twice.
- A later MERGE into another table fails with *"multiple source rows matched the same target row"*.

Explain both symptoms and fix the design.

<details markdown="1"><summary>Model answer</summary>

- **Bronze doubled:** the Bronze write used `append`, not per-file `replaceWhere`, so both runs added the same file's rows.
- **MERGE failure:** the MERGE reads that day's Bronze rows as its source. With every key now appearing twice in the source, Delta refuses: each target row may match at most one source row.

**Fixes:**
1. Make Bronze idempotent: `overwrite` + `replaceWhere _source_file = …` (or a per-date slice).
2. Deduplicate the MERGE source anyway (`row_number` per key, latest first). Real sources can send duplicates too.
3. Prevent overlap: set the job's **max concurrent runs = 1**, so a second trigger waits or is skipped.
4. Add a uniqueness check on Bronze per file or day that alerts before downstream steps run.
5. Clean up: replace the day's Bronze slice once, rerun the MERGE, and verify counts.

Interview framing: "contain → diagnose → fix → prevent".
</details>

---

## Part 2b — Extra cross-topic scenarios (do any time this week, or in Week 14)
These mix several days' topics, which is how real interviews ask.

**X1. "Our daily load finishes in 10 minutes but the dashboard sometimes shows yesterday's numbers until noon." Where could the delay be, end to end?**
<details markdown="1"><summary>Model answer</summary>

Walk the chain: (1) source files arriving late (check arrival times vs the schedule); (2) the job triggered by time, not by data arrival, so it ran before files were complete; (3) Gold refresh depends on a different schedule; (4) the BI tool caches results or refreshes on its own schedule; (5) the dashboard reads a different table than the one you load. Fix: data-driven triggers (file arrival / table update triggers), a freshness column shown on the dashboard, and an alert when Gold's latest date is stale.

</details>

**X2. A MERGE that took 5 minutes now takes 50 minutes. Data volume grew only 20%. Give your top hypotheses.**
<details markdown="1"><summary>Model answer</summary>

(1) **Small files** in the target, so MERGE scans/rewrites far more files: OPTIMIZE / auto compaction. (2) The MERGE condition doesn't let Delta prune files (no date or clustering-key predicate), so it rewrites the whole table: add a partition/cluster filter on the target. (3) **Duplicate keys** in the source causing larger rewrites, or failures and retries. (4) Skew on a hot key. (5) A broadcast that no longer fits, so the plan changed: compare `explain`/query profiles before vs after. Measure: files read/rewritten in `DESCRIBE HISTORY` operation metrics.

</details>

**X3. You're asked in an interview: "Design the first version of a data platform for a 50-person startup on Databricks." What do you say in 2 minutes?**
<details markdown="1"><summary>Model answer</summary>

Start from users and questions, then keep it simple: Unity Catalog with `dev` and `prod` catalogs; ingestion into Bronze (Auto Loader for files, a managed connector for SaaS sources), Silver with quality rules and quarantine, Gold for the 5–10 core metrics agreed with the business; jobs on serverless compute, orchestrated with Lakeflow Jobs; code in Git with CI deploying Declarative Automation Bundles (formerly Asset Bundles); dashboards in Databricks SQL; budgets/tags for cost; group-based grants. Explicitly *not* yet: streaming, complex frameworks, many tools. Say what would trigger each upgrade (latency needs, team growth, data volume).

</details>


## Part 3 — Mock interview (20 min)

**Rules:** set a timer. Answer each question **aloud** in at most 2 minutes, ideally recording yourself on your phone. Then reveal the model answer and score yourself with the rubric.

**Rubric (0–2 each, so max 6 per question):**
- **Correctness:** 0 wrong · 1 partly right · 2 right and precise
- **Structure:** 0 rambling · 1 some order · 2 clear (short answer → explanation → example)
- **Evidence:** 0 none · 1 a generic example · 2 a concrete example from your own hands-on work (e.g. "in my wine pipeline…")

| # | Level | Question |
|---|---|---|
| 1 | 🟢 | What is a lakehouse, and why did it replace the lake + warehouse setup? |
| 2 | 🟢 | Explain transformations vs actions with an example. |
| 3 | 🟡 | Walk me through what happens when you run `df.groupBy("country").count().show()`. |
| 4 | 🟡 | How do you handle corrupt or malformed records when ingesting files? |
| 5 | 🟡 | Your join produced more rows than the left table. Why, and how do you fix it? |
| 6 | 🟡 | What is Delta Lake's transaction log and what does it enable? |
| 7 | 🔴 | Two jobs write to the same Delta table at the same time. What happens? |
| 8 | 🔴 | Explain the DROPMALFORMED count-vs-collect discrepancy. |
| 9 | 🧩 | A pipeline failed halfway and the rerun inflated revenue by 40%. Diagnose and prevent. |
| 10 | 🧩 | Walk me through a pipeline you've built: design, quality and reruns. |

<details markdown="1"><summary>Model answers 1–5</summary>

1. **Lakehouse:** one copy of data in open formats in object storage, plus a transactional table format (Delta) giving ACID, MERGE, schema enforcement, time travel and governance. It replaced copying data between a lake (cheap, flexible, unreliable) and a warehouse (reliable, expensive, structured-only), which caused duplicated cost, inconsistent numbers and two permission models. *(Day 1 E1/M3)*
2. **Transformations vs actions:** transformations are lazy descriptions (`filter`, `withColumn`, `join`); actions trigger execution (`count`, `show`, `write`). Example: in my Day 2 notebook, defining the transformations took 0.18 s, while the `count()` took about 1.8 s because that's when the work ran. Each action re-runs the plan. *(Day 2)*
3. **groupBy → count → show:** the driver builds the plan; Catalyst optimises it; stage 1 scans the partitions and computes partial counts per country; an Exchange shuffles those partial counts by country; stage 2 merges them into final counts; `show` brings the first 20 rows to the driver. With AQE, the shuffle partitions may be coalesced. *(Day 2 M2/H1)*
4. **Malformed records:** an explicit schema; PERMISSIVE mode with a corrupt-record column (or rescued data with Auto Loader / read_files) in Bronze; `try_cast` in Silver; rows failing rules go to a quarantine table with a reason; alert on quarantine rate; never validate with `count()` alone. My example: the wine file's escape issue showed up as 2,265 quarantined "invalid price" rows. *(Days 3, 6)*
5. **More rows after a join:** fan-out, because the right side's key isn't unique. Check with `groupBy(key).count().filter("count > 1")`. Fix: deduplicate the right side with `row_number` and a deterministic order, join on a unique key, or use a semi join if only existence matters. Example: Krug appears 3 times in the catalogue, so 2 orders became 6 rows and quantity tripled. *(Day 4)*
</details>

<details markdown="1"><summary>Model answers 6–10</summary>

6. **Transaction log:** `_delta_log` holds ordered JSON commits of add/remove file actions, plus checkpoints. It enables atomic commits, isolated reads of a consistent version, optimistic concurrency, time travel and restore, schema enforcement (the schema is stored in the log), and file statistics for data skipping. *(Day 5)*
7. **Concurrent writers:** optimistic concurrency. Both try to commit the next version; the loser checks for conflicts. Blind appends are retried automatically; overlapping modifications fail with a concurrent-modification exception. Mitigations: writers touch disjoint data (partition predicates), a concurrency limit of 1 for conflicting jobs, retries. *(Day 5 H2)*
8. **DROPMALFORMED discrepancy:** column pruning. `count()` needs no columns, so fields aren't parsed and malformed values aren't detected; `collect()` parses every column, detects the bad row and drops it. Don't validate parsing with `count()`. *(Day 3 H1)*
9. **Revenue +40%:** a non-idempotent append. Partial data was committed by the failed run, and the rerun appended the day again. Fix the data with replaceWhere from source or RESTORE plus a single rerun. Prevent with MERGE on `order_id` or a partition overwrite, a uniqueness test, and reconciliation with the source. *(Day 6 T1, RQ-002)*
10. **Your pipeline (wine medallion v0):** Bronze holds raw strings with `_source_file` and `_ingested_at`, replaced per file with `replaceWhere`. Silver uses `try_cast` typing, cleaning, quality rules into a quarantine table with reasons, and deduplication by name (highest rating, then price): 32,780 → 32,726 rows. Gold has country × variety stats (38 rows) and top-rated wines (2,528). Reruns produce identical counts (proven). A known issue I found: an escape bug that would silently corrupt 2,265 prices, now caught by quarantine. *(Day 6)*
</details>

**Mock score:** ___ / 60. 45+ is ready to move on; 35–44, revisit the weakest areas; below 35, repeat the hands-on of your weakest day.

---

## Part 4 — Reflection and log (10 min)

### Weak spots table
| Question / topic | What I got wrong or was unsure about | Day to revisit | Re-checked? |
|---|---|---|---|
| | | | |
| | | | |

### Real interview questions this week
Did you see or hear any interview questions this week? Share them in chat. They'll be answered in the [interview-question-log.md](../../interview-question-log.md) and added to the matching day. This week's mapped questions: **RQ-002** (Day 6).

### Week 1 log
Update [progress.csv](../../progress.csv) for days 1–7 (status, minutes, confidence 1–5, notes).

### 🏗️ System design: defend SD-01 (10 min)
Do the timed mock in [SD-01 → Sunday: defend it](../../system-design/SD-01-retail-pos-nightly-batch.md#-sunday--defend-it-mock-design-interview-10-min-during-day-7) without looking at the notes, then self-score out of 10.

### ☁️ Azure setup (once this week, ~30 min)
If you haven't yet, do [Azure Lab A0: workspace setup and budget guardrails](../../azure-labs/A0-azure-setup-and-budget-guardrails.md): a $10 budget with alerts, a cost-safe cluster policy, tags, your spend query, and the teardown checklist. Your first real Azure lab (Spark UI) is on Day 16.

### Looking ahead
Week 2 builds the transformation fluency every coding round tests: **window functions** (top-N, latest record, running totals), **nested JSON**, **timestamps and time zones** (where the famous "3,639 rows" bug lives), **UDFs vs built-ins**, and **file formats**, ending with a messy-feed mini-project.
