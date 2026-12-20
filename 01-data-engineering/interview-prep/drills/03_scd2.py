"""Drill 3: SCD Type 1 vs Type 2, built by hand. This is what `apply_changes(stored_as_scd_type=2)` does for you.

Business case: customers move cities. Finance wants each sale attributed to the
city the customer lived in *at the time of the sale*. That needs Type 2.

Run:  python 03_scd2.py
"""
import duckdb

con = duckdb.connect()
con.execute("""
CREATE TABLE dim_customer_scd1 (customer_id INT PRIMARY KEY, name TEXT, city TEXT);
CREATE TABLE dim_customer_scd2 (
  sk INT, customer_id INT, name TEXT, city TEXT,
  valid_from DATE, valid_to DATE, is_current BOOLEAN, row_hash TEXT);
CREATE SEQUENCE sk_seq START 1;
""")

batches = {
    "2026-01-01": [(1, "Amit", "Pune"), (2, "Sara", "Delhi")],
    "2026-02-01": [(1, "Amit", "Bengaluru"), (2, "Sara", "Delhi"), (3, "Ravi", "Patna")],
    "2026-03-01": [(1, "Amit", "Bengaluru"), (2, "Sara", "Mumbai")],
}

def scd1(rows):
    for r in rows:   # overwrite in place, so history is lost
        con.execute("""INSERT INTO dim_customer_scd1 VALUES (?,?,?)
                       ON CONFLICT (customer_id) DO UPDATE SET name=excluded.name, city=excluded.city""", r)

def scd2(rows, load_date):
    con.execute("CREATE OR REPLACE TEMP TABLE stg (customer_id INT, name TEXT, city TEXT)")
    con.executemany("INSERT INTO stg VALUES (?,?,?)", rows)
    con.execute("BEGIN")
    # 1) close current rows whose tracked attributes changed (compare a hash, not every column)
    con.execute("""
      UPDATE dim_customer_scd2 d SET valid_to = ?::DATE - 1, is_current = FALSE
      FROM stg s
      WHERE d.customer_id = s.customer_id AND d.is_current
        AND d.row_hash <> md5(concat_ws('|', s.name, s.city))""", [load_date])
    # 2) insert new versions: brand-new keys + keys we just closed
    con.execute("""
      INSERT INTO dim_customer_scd2
      SELECT nextval('sk_seq'), s.customer_id, s.name, s.city, ?::DATE, DATE '9999-12-31', TRUE,
             md5(concat_ws('|', s.name, s.city))
      FROM stg s
      WHERE NOT EXISTS (SELECT 1 FROM dim_customer_scd2 d
                        WHERE d.customer_id = s.customer_id AND d.is_current)""", [load_date])
    con.execute("COMMIT")

for day, rows in batches.items():
    scd1(rows)
    scd2(rows, day)
    scd2(rows, day)          # rerun the same batch: idempotent, so no new versions appear

print("=== SCD Type 1 (latest only)")
print(con.sql("SELECT * FROM dim_customer_scd1 ORDER BY customer_id"))
print("=== SCD Type 2 (full history)")
print(con.sql("""SELECT sk, customer_id, name, city, valid_from, valid_to, is_current
                 FROM dim_customer_scd2 ORDER BY customer_id, valid_from"""))

# Point-in-time join: the reason SCD2 exists
con.execute("""CREATE TABLE fact_sales AS SELECT * FROM (VALUES
  (1, DATE '2026-01-20', 100), (1, DATE '2026-02-15', 200), (2, DATE '2026-03-10', 50)
) t(customer_id, sale_date, amount)""")
print("=== Sales attributed to the city at the time of sale")
print(con.sql("""
SELECT f.sale_date, f.customer_id, d.city, f.amount
FROM fact_sales f JOIN dim_customer_scd2 d
  ON f.customer_id = d.customer_id
 AND f.sale_date BETWEEN d.valid_from AND d.valid_to
ORDER BY f.sale_date"""))

assert con.execute("SELECT COUNT(*) FROM dim_customer_scd2").fetchall()[0][0] == 5
assert con.execute("SELECT COUNT(*) FROM dim_customer_scd2 WHERE is_current").fetchall()[0][0] == 3
assert con.execute("""SELECT city FROM fact_sales f JOIN dim_customer_scd2 d ON f.customer_id=d.customer_id
  AND f.sale_date BETWEEN d.valid_from AND d.valid_to WHERE f.sale_date='2026-01-20'""").fetchall()[0][0] == "Pune"
print("All self-checks passed.")
print("""
Talking points:
 - Compare a hash of the tracked columns to detect change cheaply.
 - Close-then-insert inside one transaction (Delta: one MERGE using a staged 'union' trick).
 - Rerunning a batch creates no new versions, so it's idempotent.
 - Out-of-order updates: order by a sequence column (Lakeflow: sequence_by).
 - Deleted customers: either close the row (soft delete) or add an is_deleted flag.
YOUR TURN: add a 2026-04-01 batch where Ravi changes name only. Should that create a
new version? Decide which columns are 'tracked' (Type 2) vs overwrite-only (Type 1).
""")
