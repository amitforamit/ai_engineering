"""Drill 2: idempotency. Recreates the "revenue jumped 40% after a rerun" interview question.

Scenario: a daily job loads one day of orders into a fact table. Yesterday it
crashed halfway through. This morning someone reran it. What happens?

Run:  python 02_idempotency.py
"""
import duckdb

con = duckdb.connect()
con.execute("""
CREATE TABLE source_orders AS
SELECT i AS order_id, DATE '2026-01-14' + (i % 2)::INT AS order_date, 100.0 AS amount
FROM range(1, 11) t(i);                -- 10 orders split over two days, 1,000 total
CREATE TABLE fact_orders (order_id INT, order_date DATE, amount DOUBLE);
""")

def revenue():
    return con.execute("SELECT COALESCE(SUM(amount),0) FROM fact_orders").fetchall()[0][0]

def reset():
    con.execute("DELETE FROM fact_orders")

# ---------------------------------------------------------------- 1. NOT idempotent
def load_append(day, crash_after=None):
    rows = con.execute("SELECT * FROM source_orders WHERE order_date = ? ORDER BY order_id",
                       [day]).fetchall()
    for n, r in enumerate(rows, 1):            # row-by-row, no transaction
        con.execute("INSERT INTO fact_orders VALUES (?, ?, ?)", r)
        if crash_after and n == crash_after:
            raise RuntimeError("cluster lost")

print("=== 1. Append-only load, crash, then rerun")
load_append('2026-01-14')                      # day 1 loads fine: 500
try:
    load_append('2026-01-15', crash_after=4)   # day 2 crashes after 4 of 5 rows
except RuntimeError as e:
    print("   run failed:", e, "| revenue now", revenue())
load_append('2026-01-15')                      # rerun appends all 5 again
print("   after rerun revenue =", revenue(), "(expected 1000)")
print("   -> +{:.0f}%: the 4 rows from the failed run are now duplicated".format(
      (revenue() / 1000 - 1) * 100))
assert revenue() == 1400

# ---------------------------------------------------------------- 2. Partition overwrite
def load_overwrite(day, crash_after=None):
    con.execute("BEGIN")                       # atomic: all or nothing
    try:
        con.execute("DELETE FROM fact_orders WHERE order_date = ?", [day])
        rows = con.execute("SELECT * FROM source_orders WHERE order_date = ?", [day]).fetchall()
        for n, r in enumerate(rows, 1):
            con.execute("INSERT INTO fact_orders VALUES (?, ?, ?)", r)
            if crash_after and n == crash_after:
                raise RuntimeError("cluster lost")
        con.execute("COMMIT")
    except Exception:
        con.execute("ROLLBACK")
        raise

print("\n=== 2. Overwrite the day's partition inside a transaction")
reset()
load_overwrite('2026-01-14')
try:
    load_overwrite('2026-01-15', crash_after=2)
except RuntimeError:
    print("   run failed | revenue now", revenue(), "(partial write rolled back)")
load_overwrite('2026-01-15')
load_overwrite('2026-01-15')                   # even a second rerun is safe
print("   after two reruns revenue =", revenue())
assert revenue() == 1000

# ---------------------------------------------------------------- 3. MERGE on a key
def load_merge(day):
    con.execute("""
    MERGE INTO fact_orders t
    USING (SELECT * FROM source_orders WHERE order_date = $day) s
    ON t.order_id = s.order_id
    WHEN MATCHED THEN UPDATE SET amount = s.amount, order_date = s.order_date
    WHEN NOT MATCHED THEN INSERT VALUES (s.order_id, s.order_date, s.amount)
    """, {"day": day})

print("\n=== 3. MERGE (upsert) on the business key")
reset()
for _ in range(3):                             # run the same load 3 times
    load_merge('2026-01-14')
    load_merge('2026-01-15')
print("   after 3 runs revenue =", revenue())
assert revenue() == 1000

print("""
Interview answer, in 4 lines:
  What went wrong: the job appended rows without a transaction, so the failed run left
  partial data and the rerun added the same rows again (duplicates, inflated revenue).
  Prevent it: make writes idempotent with MERGE on a business key, or atomically overwrite
  the affected date partition; add a uniqueness test on order_id and reconcile totals.
In Databricks: Delta writes are atomic per commit. Use MERGE INTO or
  df.write.mode("overwrite").option("replaceWhere", "order_date = '2026-01-15'").
""")
