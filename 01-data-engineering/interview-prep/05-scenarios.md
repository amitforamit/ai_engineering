# Scenario Questions (worked investigations)

Scenario questions test judgement, not definitions. Use one framework for all of them, and say the step names aloud. It shows structure under pressure.

> **Contain → Diagnose → Fix → Prevent → Communicate**
> Stop the damage spreading, find the root cause *with evidence*, repair the data, add a guardrail so it can't recur, and keep stakeholders informed throughout.

Each scenario below has: the situation, the investigation with actual queries, an example spoken answer, and what to say about prevention.

---

## Scenario 1: "The pipeline failed halfway. We reran it and revenue went up 40%."

**Situation:** yesterday's `fact_orders` load crashed. This morning someone reran it. The revenue dashboard is 40% higher than finance's system.

**Investigation:**
```sql
-- 1) Are there duplicate business keys for the affected date?
SELECT COUNT(*) AS rows_, COUNT(DISTINCT order_id) AS distinct_orders
FROM fact_orders WHERE order_date = '2026-01-15';
-- rows_ = 1,400   distinct_orders = 1,000   → 400 duplicated rows

-- 2) Which run wrote them? (Delta history)
DESCRIBE HISTORY fact_orders;
-- version 87  WRITE (append)  02:10  job run 5521  (failed run, partial)
-- version 88  WRITE (append)  08:40  job run 5530  (manual rerun)
```
**Root cause:** the job appended rows. The failed run left part of the data committed (several small appends rather than one atomic commit), and the rerun appended everything again. *This is exactly what [drill 2](drills/02_idempotency.py) reproduces.*

**Example spoken answer:**
> "I'd first stop the bleeding: pause downstream refreshes and flag the dashboard. Then I'd confirm the cause. Comparing `COUNT(*)` with `COUNT(DISTINCT order_id)` for that date shows the duplicates, and `DESCRIBE HISTORY` shows two append writes, one from the failed run and one from the rerun. To fix the data, I'd replace that date's partition from the source with `replaceWhere`, or `RESTORE` to the version before the failed run and rerun once. To prevent it, I'd make the write idempotent (a `MERGE` on `order_id`, or a partition overwrite), add a uniqueness test that fails the job, and reconcile daily totals against the source. Then I'd tell finance which numbers were wrong, for how long, and that it's fixed."

---

## Scenario 2: Hourly pipeline, downstream table has duplicates

**Situation:** "We have a pipeline that runs every hour, but the downstream table shows duplicate records. Walk through your debugging step by step."

**Step 1: Quantify and classify.**
```sql
SELECT order_id, COUNT(*) AS n,
       COUNT(DISTINCT md5(to_json(struct(*)))) AS distinct_versions
FROM silver_orders
GROUP BY order_id HAVING COUNT(*) > 1
ORDER BY n DESC LIMIT 20;
```
- `distinct_versions = 1` → **exact duplicates**: the same row loaded twice (go to step 2).
- `distinct_versions > 1` → **versions**: the same order with different status or amount, meaning "keep latest" logic is missing (step 3).

**Step 2: Exact duplicates.** Look at *when* they were loaded:
```sql
SELECT _ingested_at, _source_file, COUNT(*) FROM silver_orders
WHERE order_id IN (SELECT order_id FROM silver_orders GROUP BY order_id HAVING COUNT(*) > 1)
GROUP BY ALL ORDER BY 1;
```
- Same file loaded at two different times → a retry or rerun with append (the scenario 1 cause), or overlapping runs (an hourly run took 70 minutes, so the next one started before it finished).
- Different files with the same events → the source resends data (at-least-once delivery), so you need deduplication by event ID.
- Rows from the boundary of each hour → an incremental filter using `>=` on both ends, so boundary rows are reloaded every run.

**Step 3: Version duplicates.** The transformation appends every change instead of upserting. Fix it with `MERGE ... WHEN MATCHED AND s.updated_at > t.updated_at THEN UPDATE`.

**Step 4: Duplicates only after a join.** Check for fan-out: is the dimension key unique? (`SELECT key, COUNT(*) … HAVING COUNT(*) > 1`)

**Fix and prevent:** MERGE on the key; `max_concurrent_runs = 1`; watermark boundaries of `> last` and `<= current`; `dropDuplicatesWithinWatermark` for at-least-once sources; a `unique(order_id)` check that fails the run.

---

## Scenario 3: "A downstream system broke because of a schema change."

**Situation:** the BI team's dashboard errors with `column amount not found`.

**Investigation:**
```sql
DESCRIBE HISTORY gold.orders;       -- version 120: operation = CREATE OR REPLACE, by the dbt job at 03:00
DESCRIBE TABLE gold.orders;         -- amount is now called order_amount
```
**Example answer:**
> "Contain: I'd restore compatibility immediately with a view (`CREATE VIEW gold.orders_v1 AS SELECT *, order_amount AS amount FROM gold.orders`) and point the dashboard at it, or roll back the change. Diagnose: the table history shows the rename came from last night's deployment. Prevent: data contracts for Gold tables, checked in CI so a rename fails the pull request; consumers reading versioned views instead of physical tables; and a rule of additive-only changes, with breaking ones published as `v2` and a deprecation date for `v1`."

---

## Scenario 4: "The dashboard doesn't match the source system."

**Situation:** finance says January revenue is ₹4.21 Cr in the ERP, but the dashboard shows ₹4.18 Cr.

**Investigation, layer by layer:** find *where* the numbers start to differ.

| Check | Query idea | Finding (example) |
|---|---|---|
| Freshness | `MAX(order_ts)` in Gold | Up to date |
| Bronze vs source | Count and sum per day vs the ERP export | Bronze matches the ERP |
| Silver vs Bronze | Same per day | Silver short by 312 orders, all on 1 Jan |
| Why? | Rows dropped by expectations on that day | `valid_customer` dropped them: NULL `customer_id` |
| Also | Dates near midnight | Orders at 23:30 IST landed on the *next* day: a UTC conversion bug |

**Answer structure:** "I'd compare counts and sums at each layer against the source to find where the gap starts. Here, Silver dropped 312 orders with null customer IDs, and a UTC vs IST conversion shifted late-evening orders to the next day. The fix: quarantine instead of drop, convert the timezone once in Silver, and add a daily reconciliation job comparing Gold with the ERP. And I'd agree the metric definition with finance: does revenue include cancelled orders?"

*Real-world parallel:* a public project had all 60 dbt tests passing while an independent reconciliation found a timezone bug affecting **3,639 date/state combinations**.

---

## Scenario 5: "A batch job suddenly takes 3× longer."

**Investigation:** compare with the last good run (see [E8](questions/E-spark.md#e8-a-batch-job-is-taking-3-longer-than-expected-how-do-you-find-the-bottleneck-)).

**Example finding:**
```
Last good run:  35 min | read 52 GB | 4,100 files | BroadcastHashJoin(dim_product)
Slow run:      110 min | read 54 GB | 61,000 files | SortMergeJoin(dim_product)
```
Two causes: (1) a new upstream writer produces tiny files (4,100 → 61,000), and (2) `dim_product` grew past the 10 MB broadcast threshold, so the join switched to sort-merge.

**Fix:** `OPTIMIZE` the source (and ask the upstream team to enable optimized writes), add an explicit broadcast hint, then add a duration alert at 1.5× the median.

---

## Scenario 6: "Kafka messages are delayed."

**Investigation order:** consumer lag per partition → processing time vs trigger interval → partition skew → rebalances → broker and producer health. (Detailed in [H5](questions/H-streaming.md#h5-youre-getting-delayed-kafka-messages-whats-your-troubleshooting-approach-).)

**Example:**
```
partition  lag
0          120
1          95
...
7          1,840,000   ← one partition far behind
```
Partition 7 is hot: a single large merchant's events are keyed to it. Fix: a composite key that spreads that merchant's events across partitions (where per-merchant ordering isn't required), or a dedicated topic for that merchant.

---

## Scenario 7: "The pipeline fails during peak business hours."

**Example answer (timeline):**
> "**First 5 minutes:** acknowledge the alert, tell affected users the impact ('inventory is from 9 am, not live') and when the next update will be. **Next 15:** read the error; check whether a rerun is safe, meaning the job is idempotent. If yes, rerun and watch it. If not, fix forward or `RESTORE` the last good version. **Then:** verify row counts and totals against the source before announcing it's resolved. **Next day:** a blameless postmortem covering detection time, root cause, and the guardrail that stops it recurring, such as a schema-drift alert or retries for transient errors."

---

## Scenario 8: "Backfill 2 years of data without disturbing production."

**Plan:**
1. Separate job compute (production clusters keep their capacity).
2. Loop month by month with `replaceWhere`, so every chunk is safe to rerun.
3. A control table of chunk status, so the backfill resumes after failures.
4. Don't touch the last N days that production writes, which avoids conflicting commits.
5. Validate each month (old vs new counts and sums) before declaring it done. Or build into `fact_orders_v2` and swap a view.
6. Warn dashboard users that historical numbers are being restated.

---

## Scenario 9: "All data-quality tests pass, but the business says the numbers are wrong."

**Answer:**
> "Tests only check the rules we thought of. They can't tell us the *answer* is right. I'd do two things. First, an independent reconciliation: recompute the disputed KPIs straight from the source files in a separate code path (even a pandas script), and compare per day and per segment to find exactly where they differ. Second, check the definition with the business: what counts as revenue, which timezone defines 'a day', and whether returns and cancellations are included. Often the 'bug' is two teams using different definitions. Then I'd add that reconciliation as a permanent daily check."

---

## Scenario 10: "Late data keeps changing yesterday's numbers, and finance is upset."

**Answer:**
> "This is a policy question as much as a technical one. I'd agree a **restatement window** with finance: for example, daily numbers are provisional for 3 days and then frozen. Technically: a 3-day rolling lookback with idempotent writes keeps recent days correct; data arriving after day 3 goes into a corrections table that's reported separately; and a bitemporal history (`event_date` plus `loaded_at`) lets us show 'what we reported on date X' for audit. The dashboard marks provisional days clearly."

See [01 §7](01-concepts-cheatsheet.md#7-late-arriving-data-three-tools-for-three-problems) and [drill 4](drills/04_late_data.py).

---

### Practice method
Pick one scenario a day. Answer aloud using the five steps, recording yourself (2–3 minutes). Then check: did you name a **concrete query, command or setting** at each step? Vague answers ("I'd check the logs") score low; specific ones ("`DESCRIBE HISTORY` showed two appends") score high.
