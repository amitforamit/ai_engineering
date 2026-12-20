# Scenario Questions

Scenario questions test judgement, not definitions. Use one framework for all of them:

> **Contain → Diagnose → Fix → Prevent → Communicate**
> Stop the damage spreading, find the root cause with evidence, repair the data, add a guardrail so it can't recur, and keep stakeholders informed throughout.

---

## 1. "The pipeline failed halfway. We reran it and revenue went up 40%."
**Root cause:** non-idempotent writes. The failed run appended part of the data (no atomic commit), and the rerun appended everything again, so those rows were double-counted.
**Contain:** pause downstream refreshes and flag the dashboard as stale.
**Diagnose:** `GROUP BY order_id HAVING COUNT(*) > 1` for that date, and compare totals with the source.
**Fix:** dedupe, or overwrite the affected partition from source.
**Prevent:** MERGE on a business key, or `replaceWhere` partition overwrite; a uniqueness test on order_id; reconciliation against source totals.
*Run it: `drills/02_idempotency.py`.*

## 2. "An hourly pipeline. The downstream table has duplicates. Debug it step by step."
1. **Quantify:** which keys, which hours, how many? Exact duplicates or different versions of the same row?
2. **Exact duplicates** → reruns or retries, or an at-least-once source → check the run history for overlapping or retried runs.
3. **Same key, different values** → missing "latest record" logic (needs `ROW_NUMBER` by `updated_at`).
4. **Only after a join** → fan-out from a non-unique dimension key.
5. **Overlapping incremental windows** → a watermark of `>=` instead of `>`, or late data processed twice.
6. **Fix:** MERGE on the key, a concurrency limit of 1, dedupe by event ID, and a uniqueness test that fails the run.

## 3. "A downstream system broke because of a schema change."
Contain: roll back or pin the consumer to the previous schema or view. Diagnose: diff the schemas (column added, renamed, or type changed?). Fix: an additive change with a default value, or a compatibility view. Prevent: a data contract checked in CI, Auto Loader `rescue` mode, schema-drift alerts, versioned interfaces.

## 4. "Dashboard numbers don't match the source system."
Check, in order: **freshness** (is the latest load present?) → **filters and definitions** (timezone, "active customer", returns or cancellations) → **row counts at each layer** (bronze → silver → gold: where do they diverge?) → **join fan-out or drops** → **rounding and currency**. Real example: a UTC vs local-time conversion moved orders to the wrong date for 3,639 date/state combinations, even though every test passed.

## 5. "A batch job suddenly takes 3x longer."
Compare with the last good run: input volume, number of files (small files from a new upstream writer?), skew from a new hot key, plan changes (`EXPLAIN`, statistics), spill, cluster changes or spot-instance loss, a new dependency. See `04` §9.

## 6. "Kafka messages are delayed."
Consumer lag per partition → is processing slower than arrival (micro-batch duration > trigger)? → partition skew → consumer rebalances → broker health or throttling → scale consumers up to the partition count, or add partitions.

## 7. "The pipeline fails during peak business hours."
Communicate first: impact, workaround, ETA. Is a rerun safe (idempotent)? If yes, rerun and monitor; if not, fix forward or restore (Delta `RESTORE`). Afterwards, do a blameless postmortem covering detection time, the root cause, and the guardrail you added.

## 8. "Backfill 2 years of data without disturbing production."
Separate job or compute → process partition by partition, idempotently → limit concurrency and run off-peak → write to a staging table, validate counts and sums, then swap or merge → track progress in a control table so it can resume.

## 9. "All data-quality tests pass, but the business says the numbers are wrong."
Tests only check what you thought of. Add an **independent reconciliation**: recompute key KPIs from source files in a separate code path and compare them with gold. Also review the metric definitions with the business. This is the most valuable lesson in the Olist project post.

## 10. "Late data keeps changing yesterday's numbers and finance is upset."
Agree a **restatement policy**: numbers are provisional for N days and then frozen. Implement it with a lookback window of N days plus a correction log, and keep a bitemporal history so you can show "what we reported as of date X".

---

### Practice method
Pick one scenario a day. Say your answer out loud using the five-step framework and record yourself (2–3 minutes). Then check whether you named a concrete tool or command at each step.
