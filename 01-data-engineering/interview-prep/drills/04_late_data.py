"""Drill 4: late-arriving data. Rolling lookback vs process-newest-day-only.

A Monday event arrives on Tuesday after the daily cutoff. Which approach gets
Monday's numbers right, and without double counting?

Run:  python 04_late_data.py
"""
import duckdb

con = duckdb.connect()
con.execute("""
CREATE TABLE events (event_id INT, event_date DATE, arrived_date DATE, amount INT);
CREATE TABLE daily_naive (event_date DATE, total INT);
CREATE TABLE daily_lookback (event_date DATE PRIMARY KEY, total INT);
""")

arrivals = {   # what lands in storage each day: (event_id, event_date, amount)
    "2026-01-05": [(1, "2026-01-05", 10), (2, "2026-01-05", 20)],
    "2026-01-06": [(3, "2026-01-06", 30), (4, "2026-01-05", 40)],   # id 4 is late (Monday)
    "2026-01-07": [(5, "2026-01-07", 50), (4, "2026-01-05", 40)],   # id 4 re-sent (duplicate)
}

def naive(run_date):
    # only aggregates events dated *today*, so late rows are never counted
    con.execute("""INSERT INTO daily_naive SELECT event_date, SUM(amount) FROM events
                   WHERE event_date = ? GROUP BY event_date""", [run_date])

def lookback(run_date, days=2):
    # recompute the last N days from deduplicated events and upsert them (idempotent)
    con.execute("""
    INSERT OR REPLACE INTO daily_lookback
    SELECT event_date, SUM(amount) FROM (
        SELECT DISTINCT event_id, event_date, amount FROM events)   -- dedupe by event_id
    WHERE event_date BETWEEN ?::DATE - ? AND ?::DATE
    GROUP BY event_date""", [run_date, days, run_date])

for run_date, rows in arrivals.items():
    con.executemany("INSERT INTO events VALUES (?, ?, ?, ?)",
                    [(i, d, run_date, a) for i, d, a in rows])
    naive(run_date)
    lookback(run_date)

truth = con.sql("""SELECT event_date, SUM(amount) total FROM
                   (SELECT DISTINCT event_id, event_date, amount FROM events)
                   GROUP BY 1 ORDER BY 1""")
for title, rel in [("Truth (deduplicated)", truth),
                   ("Naive: newest day only", con.sql("SELECT * FROM daily_naive ORDER BY 1")),
                   ("Rolling 2-day lookback + dedupe", con.sql("SELECT * FROM daily_lookback ORDER BY 1"))]:
    print("===", title)
    print(rel)

assert con.execute("SELECT total FROM daily_naive WHERE event_date='2026-01-05'").fetchall()[0][0] == 30
assert con.execute("SELECT total FROM daily_lookback WHERE event_date='2026-01-05'").fetchall()[0][0] == 70
print("All self-checks passed: naive misses the late 40; lookback recovers it once.")
print("""
Talking points:
 - Lookback repairs recent history; pick N from how late data really arrives
   (measure arrived_date - event_date, and use something like its 99th percentile).
 - It only works if writes are idempotent (upsert by date) and events are deduped by ID.
 - Streaming equivalent: withWatermark('event_time', '2 days') + window aggregation.
 - Data later than N days: route it to a correction job, or use a bitemporal model.
 - Bitemporal: keep event_date (valid time) AND arrived_date (transaction time) so you can
   answer "what did we report for Monday as of Tuesday?" Try that query yourself with
   WHERE arrived_date <= '2026-01-06'.
""")
