# I. Data quality ★★★

[← Question bank](../02-question-bank.md) · Concepts: [01 §8](../01-concepts-cheatsheet.md#8-data-quality) · Drill: [05_data_quality.py](../drills/05_data_quality.py) · Tooling: `I:\Learning\GreatEx` (Great Expectations)

---

### I1. How do you ensure data quality and validation in pipelines? ★★★

**Short answer:** checks at every layer, each with a defined action. Validate the schema at ingestion. Check row-level rules in Silver (nulls, ranges, uniqueness, referential integrity), with warn, drop/quarantine or fail actions. Check table-level health (freshness, volume) after each load. And reconcile key totals against the source independently.

**Example layout:**

| Layer | Checks | Action on failure |
|---|---|---|
| Ingest / Bronze | File arrived? Schema as expected? Row count > 0? | Alert; rescue unknown columns |
| Silver | `order_id` unique and not null; `amount > 0`; `customer_id` exists; `status` in an allowed list | Fail / quarantine / warn, per rule |
| Gold | Revenue per day within ±3σ of the 28-day pattern; no duplicate keys | Hold the dashboard refresh; alert |
| Independent | Recompute 3–5 KPIs from source files via separate code; compare with Gold | Investigate any difference > 0.1% |

**In Lakeflow:**
```sql
CONSTRAINT unique_key   EXPECT (order_id IS NOT NULL)            ON VIOLATION FAIL UPDATE,
CONSTRAINT has_customer EXPECT (customer_id IS NOT NULL)         ON VIOLATION DROP ROW,
CONSTRAINT sane_amount  EXPECT (amount BETWEEN 0 AND 1000000)    -- warn only
```
Pipeline event logs record pass/fail counts per expectation, so you can chart quality over time.

**Key principle:** "Quarantine, don't silently drop." Dropped rows disappear from revenue with no trace. Quarantined rows can be fixed and replayed.

---

### I2. How would you design a data-quality framework that checks freshness, uniqueness, null rates and drift? ★★

**Short answer:** make it config-driven. A rules table defines (table, check type, threshold, severity), a runner executes the rules after each load and writes results to a results table, and severity decides the action. Dashboards and alerts read from the results table.

**Example rules (config, not code):**

| table | check | params | severity |
|---|---|---|---|
| silver.orders | unique | `order_id` | fail |
| silver.orders | null_rate | `customer_id < 0.5%` | fail |
| silver.orders | freshness | `max(order_ts) > now − 2h` | fail |
| silver.orders | volume_band | `rows within ±3σ of 28-day history` | warn |
| silver.orders | accepted_values | `status in (placed, shipped, delivered, cancelled, returned)` | warn |
| silver.orders | drift | `avg(amount) within ±20% of 28-day mean` | warn |

**What each check catches:**
- **Freshness:** the feed stopped (row-level tests pass on yesterday's data, so they can't see this).
- **Uniqueness:** reruns or join fan-out.
- **Null rate:** an upstream app release stopped sending a field. A 0.1% null rate is normal; 40% means something broke.
- **Volume band:** a partial load (half the files missing) or a duplicate load.
- **Drift:** a currency switched from INR to paise, or a unit changed. Values are valid but the distribution shifts.

[Drill 5](../drills/05_data_quality.py) implements a mini version: six rules, a runner, severity actions, and a reconciliation step. Its output:
```
rule              severity  failing  status
unique_order_id   fail            1  STOP PIPELINE
customer_not_null drop            1  QUARANTINE
amount_positive   warn            1  WARN
fk_customer       warn            1  WARN
freshness_1d      fail            0  PASS
volume_in_band    warn            0  PASS
```

**Tools to name:** Lakeflow expectations, dbt tests, Great Expectations / Soda, Databricks Lakehouse Monitoring.

---

### I3. You find duplicates in a production dataset. How do you handle and prevent them? ★★★

**Short answer:** contain (stop the spread to downstream tables and dashboards), measure the scope, fix the data, find the root cause, then add guardrails so it can't recur.

**Example:**
1. **Contain:** pause the Gold refresh and flag the dashboard as "under investigation".
2. **Scope:**
   ```sql
   SELECT order_date, COUNT(*) - COUNT(DISTINCT order_id) AS extra_rows
   FROM silver.orders GROUP BY order_date HAVING extra_rows > 0;
   ```
   This shows 3 dates affected, 18,204 extra rows.
3. **Fix:** rebuild those dates using `ROW_NUMBER()` deduplication (keep the latest `updated_at`) and `replaceWhere` for just those partitions. Then recompute Gold for those dates.
4. **Root cause:** check the run history. The job was retried after a timeout and the write was an append, which is non-idempotent (the most common cause). Other causes: an at-least-once source resending events, overlapping incremental windows (`>=` instead of `>`), or a join fan-out.
5. **Prevent:** switch the write to `MERGE` on `order_id`, add a `unique(order_id)` check with severity *fail*, and limit the job to 1 concurrent run.
6. **Communicate:** tell dashboard owners which numbers changed and why.

---

### I4. A pipeline runs every hour, but the downstream table shows duplicate records. Walk through your debugging approach step by step. ★★

A full worked answer is in [05-scenarios.md, scenario 2](../05-scenarios.md#scenario-2-hourly-pipeline-downstream-table-has-duplicates). In short: quantify the duplicates, tell *exact* duplicates (reruns, retries, at-least-once delivery) apart from *version* duplicates (missing "latest record" logic), check for overlapping incremental windows and join fan-out, then fix with MERGE, a concurrency limit and a uniqueness test.
