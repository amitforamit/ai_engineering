"""Drill 5: a tiny config-driven data-quality framework, plus an independent reconciliation.

Answers: "Design a framework that checks freshness, uniqueness, null rates and drift."
The same ideas map onto DLT/Lakeflow expectations: warn, drop and fail.

Run:  python 05_data_quality.py
"""
import duckdb

con = duckdb.connect()
con.execute("""
CREATE TABLE silver_orders AS SELECT * FROM (VALUES
  (1, 10,   DATE '2026-01-05', 120.0, 'Pune'),
  (2, 11,   DATE '2026-01-05',  80.0, 'Delhi'),
  (2, 11,   DATE '2026-01-05',  80.0, 'Delhi'),     -- duplicate key
  (3, NULL, DATE '2026-01-06',  45.0, 'Pune'),      -- null customer
  (4, 12,   DATE '2026-01-06',  -5.0, 'Mumbai'),    -- negative amount
  (5, 99,   DATE '2026-01-06', 300.0, 'Patna')      -- orphan customer
) t(order_id, customer_id, order_date, amount, city);
CREATE TABLE dim_customer AS SELECT * FROM (VALUES (10),(11),(12)) t(customer_id);
CREATE TABLE source_totals AS SELECT 5 AS row_count, 540.0 AS amount_sum;  -- from the source system
CREATE TABLE volume_history AS SELECT * FROM (VALUES (6),(7),(6),(5),(7)) t(daily_rows);
""")

# One row per rule. Adding a check means adding config, not code.
RULES = [
    # name, severity, SQL that returns the number of FAILING rows (0 = pass)
    ("unique_order_id",  "fail", "SELECT COUNT(*) - COUNT(DISTINCT order_id) FROM silver_orders"),
    ("customer_not_null","drop", "SELECT COUNT(*) FROM silver_orders WHERE customer_id IS NULL"),
    ("amount_positive",  "warn", "SELECT COUNT(*) FROM silver_orders WHERE amount <= 0"),
    ("fk_customer",      "warn", """SELECT COUNT(*) FROM silver_orders o WHERE customer_id IS NOT NULL
                                    AND NOT EXISTS (SELECT 1 FROM dim_customer d
                                                    WHERE d.customer_id = o.customer_id)"""),
    ("freshness_1d",     "fail", "SELECT CASE WHEN MAX(order_date) >= DATE '2026-01-06' THEN 0 ELSE 1 END FROM silver_orders"),
    ("volume_in_band",   "warn", """SELECT CASE WHEN (SELECT COUNT(*) FROM silver_orders)
                                    BETWEEN AVG(daily_rows) - 2*STDDEV(daily_rows)
                                        AND AVG(daily_rows) + 2*STDDEV(daily_rows) THEN 0 ELSE 1 END
                                    FROM volume_history"""),
]

print(f"{'rule':<18}{'severity':<9}{'failing':>8}  status")
results = []
for name, sev, sql in RULES:
    bad = con.execute(sql).fetchall()[0][0]
    status = "PASS" if bad == 0 else {"fail": "STOP PIPELINE", "drop": "QUARANTINE", "warn": "WARN"}[sev]
    results.append((name, sev, bad, status))
    print(f"{name:<18}{sev:<9}{bad:>8}  {status}")

# Independent reconciliation: compare against the source, not against our own tests
print("\n=== Reconciliation vs source system")
print(con.sql("""
SELECT s.row_count  AS source_rows,
       (SELECT COUNT(DISTINCT order_id) FROM silver_orders) AS silver_keys,
       s.amount_sum AS source_amount,
       (SELECT SUM(amount) FROM (SELECT DISTINCT * FROM silver_orders)) AS silver_amount
FROM source_totals s"""))

assert [r[2] for r in results][:4] == [1, 1, 1, 1]
print("All self-checks passed.")
print("""
Talking points:
 - Severity decides the action: fail (stop), drop/quarantine (route bad rows to a
   quarantine table for review), warn (log and alert). These are DLT's three expectation modes.
 - Store results in a quality table so you can trend them and alert on regressions.
 - Freshness and volume catch *missing* data, which row-level tests can't see.
 - Tests passing doesn't prove the numbers are right. Reconcile against the source:
   one public project had 60/60 dbt tests passing while a timezone bug broke 3,639 rows.
YOUR TURN: add a 'city' accepted-values rule and a null-rate threshold (e.g. <5%).
""")
