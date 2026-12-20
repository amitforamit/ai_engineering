"""Generate the interactive drill notebooks from drill_tasks.py.

    course python tools/make_drill_notebooks.py

Writes 01-data-engineering/interview-prep/drills/<NN>_<name>.ipynb. Existing notebooks are NOT
overwritten (they may contain your answers): new exercises are appended to them instead.
--force recreates them from scratch (erases answers).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

DRILLS_DIR = Path(__file__).resolve().parent.parent / "01-data-engineering" / "interview-prep" / "drills"
sys.path.insert(0, str(DRILLS_DIR))
from drill_tasks import DRILLS  # noqa: E402

NAMES = {"01": "01_sql_patterns", "02": "02_idempotency", "03": "03_scd2", "04": "04_late_data", "05": "05_data_quality"}

INTRO = {
    "01": """The SQL patterns asked in almost every data-engineering SQL round: ranking, self-joins, duplicates, anti joins, window functions, fan-out and gaps & islands. Four tables: `emp`, `orders` (with a planted duplicate and an orphan), `customers` and `weekly`.""",
    "02": """**Interview question:** *"Yesterday's pipeline failed halfway. Someone reran it this morning and revenue went up 40%. What went wrong, and how do you prevent it?"*

`source_orders` has 10 orders of 100 each over two days (1,000 total). `fact_orders` is the table the daily job loads. The demo below reproduces the bug; then you write the fixes.""",
    "03": """**Business case:** customers move cities, and finance wants each sale attributed to the city the customer lived in **at the time of the sale**. That needs SCD Type 2: keep every version with `valid_from` / `valid_to` / `is_current`.

`dim_customer` already holds history from January to March; `stg` holds the April batch (Ravi moved to Gaya); `fact_sales` has three sales.""",
    "04": """A Monday event (id 4) arrived on Tuesday, and was sent again on Wednesday. Which approach gets Monday right, **without double counting**?

`events` has `event_date` (when it happened) and `arrived_date` (when it reached us). `daily_totals` is the reporting table.""",
    "05": """**Interview question:** *"Design a framework that checks uniqueness, nulls, referential integrity, freshness and volume."* Each rule is a query that returns the number of **failing** rows (0 = pass); the severity (warn / drop / fail) decides the action.

`silver_orders` has a duplicate, a NULL customer, a negative amount and an orphan customer planted in it.""",
}

PEEK = {
    "01": ["SELECT * FROM emp", "SELECT * FROM orders", "SELECT * FROM customers"],
    "02": ["SELECT * FROM source_orders ORDER BY order_id"],
    "03": ["SELECT sk, customer_id, name, city, valid_from, valid_to, is_current FROM dim_customer ORDER BY sk",
           "SELECT * FROM stg"],
    "04": ["SELECT * FROM events ORDER BY arrived_date, event_id"],
    "05": ["SELECT * FROM silver_orders"],
}

DEMO = {
    "02": ("**Demo: the bug.** An append-only load with no transaction: day 14 loads, day 15 crashes after 4 of 5 rows, then someone reruns day 15.",
           """con = dk.con
con.execute("DELETE FROM fact_orders")
con.execute("INSERT INTO fact_orders SELECT * FROM source_orders WHERE order_date = DATE '2026-01-14'")
# day 15 crashes after writing 4 of its 5 rows
con.execute("INSERT INTO fact_orders SELECT * FROM source_orders WHERE order_date = DATE '2026-01-15' AND order_id IN (1, 3, 5, 7)")
print("after the failed run:", con.execute("SELECT SUM(amount) FROM fact_orders").fetchall()[0][0])
# the rerun appends all 5 rows again
con.execute("INSERT INTO fact_orders SELECT * FROM source_orders WHERE order_date = DATE '2026-01-15'")
print("after the rerun:     ", con.execute("SELECT SUM(amount) FROM fact_orders").fetchall()[0][0], "(expected 1000.0, so +40%)")"""),
    "04": ("**Demo: the naive job** only aggregates events dated *today*, so Monday's late event is never counted.",
           """print(dk.sql("SELECT event_date, SUM(amount) AS naive_total FROM events WHERE arrived_date = event_date GROUP BY 1 ORDER BY 1"))
print("Monday should be 70 (10 + 20 + the late 40), but the naive job reported 30.")"""),
}

OUTRO = {
    "01": """## Talking points
- Ties: say which of `ROW_NUMBER` / `RANK` / `DENSE_RANK` you chose and why.
- Prefer `NOT EXISTS` to `NOT IN` (NULL trap). Know the grain before every join (fan-out).
- Window frames: `ROWS UNBOUNDED PRECEDING` for running totals.
- Gaps & islands: date minus row number is constant within a streak.""",
    "02": """## Talking points
- **What went wrong:** the job appended rows without a transaction; the failed run left partial data and the rerun added the same rows again.
- **Prevent it:** idempotent writes (MERGE on a business key, or atomically replace the affected slice); a uniqueness test after every load; reconcile totals with the source.
- **In Databricks:** Delta commits are atomic. Use `MERGE INTO` or `replaceWhere`.""",
    "03": """## Talking points
- Hash the tracked columns to detect change cheaply.
- Close-then-insert in one transaction (one MERGE in Delta); reruns create no new versions.
- Out-of-order updates: order by a sequence column (Lakeflow: `sequence_by`). Deletes: close the row or add `is_deleted`.

**YOUR TURN (discussion):** a batch where Ravi changes only his *name*. Should that create a new version? Decide which columns are tracked (Type 2) and which are overwrite-only (Type 1), and how your hash would change.""",
    "04": """## Talking points
- Lookback repairs recent history; choose N from measured lateness (e.g. a high percentile).
- Only works with idempotent writes (upsert by date) and dedupe by event ID.
- Streaming equivalent: `withWatermark('event_time', '2 days')` + window aggregation.
- Data later than N days: a correction job, or a bitemporal model (exercise 4.4).""",
    "05": """## Talking points
- Severity decides the action: fail (stop), drop/quarantine, warn. These are Lakeflow's expectation modes.
- Store rule results in a table to trend and alert on regressions.
- Freshness and volume catch *missing* data; row-level rules can't.
- Tests passing doesn't prove the numbers are right: reconcile against the source.""",
}


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip().splitlines(keepends=True)}


def code(text):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
            "source": text.strip().splitlines(keepends=True)}


def build(did: str) -> dict:
    d = DRILLS[did]
    cells = [md(f"""# Drill {did}: {d['title']} (interactive)

{INTRO[did]}

**How to use this notebook** (VS Code: pick the kernel **Python (ai_engineering)** at the top right):
1. Run the setup cell below (Shift+Enter).
2. For each exercise, replace `-- write your query here` with your SQL and run the cell. You'll see ✅ or ❌ with what differs.
3. Stuck? In any cell run `dk.hint("{did[1]}.1")` (call again for more hints) or `dk.solution("{did[1]}.1")`.
4. Free practice: any cell starting with `%%sql` runs SQL on the same tables. `dk.reset()` rebuilds them if you break something.

Progress is saved in `drill-progress.json`: see `dk.progress()` at the bottom."""),
             code(f'import drillkit as dk\ndk.start("{did}")'),
             md("## Look at the data")]
    for q in PEEK[did]:
        cells.append(code(f"%%sql\n{q}"))
    if did in DEMO:
        cells += [md(DEMO[did][0]), code(DEMO[did][1])]
    for tid, t in d["tasks"].items():
        cells += task_cells(tid, t)
    cells += [md(OUTRO[did]), code("dk.tasks()      # this drill's exercises and status\ndk.progress()   # all drills")]
    return {"cells": cells, "metadata": {
        "kernelspec": {"display_name": "Python (ai_engineering)", "language": "python", "name": "ai-engineering"},
        "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}


def task_cells(tid: str, t: dict) -> list:
    if True:
        kind = "Write a statement that changes the table; it's graded on the table's state afterwards" + \
               (f", after running it {t['repeat']} times (that's the idempotency test)." if t.get("repeat", 1) > 1 else ".") \
               if t.get("kind") == "state" else "Write a query; it's graded on its result" + \
               (" (row order matters)." if t.get("ordered") else " (row order doesn't matter).")
        prompt = f"\n\n{t['prompt']}" if t.get("prompt") else ""
        return [md(f"## {tid} · {t['title']}{prompt}\n\n{kind}\n\nStuck? `dk.hint(\"{tid}\")` · Answer: `dk.solution(\"{tid}\")`"),
                code(f"%%sql --check {tid}\n-- write your query here\n")]


def add_missing(path: Path, did: str) -> int:
    """Append cells for exercises that a notebook doesn't have yet, keeping the user's answers."""
    nb = json.loads(path.read_text(encoding="utf-8"))
    have = set()
    for c in nb["cells"]:
        m = re.match(r"%%sql --check (\S+)", "".join(c.get("source", [])))
        if c["cell_type"] == "code" and m:
            have.add(m.group(1))
    new = [(tid, t) for tid, t in DRILLS[did]["tasks"].items() if tid not in have]
    if not new:
        return 0
    at = next((i for i, c in enumerate(nb["cells"])
               if c["cell_type"] == "markdown" and "".join(c["source"]).startswith("## Talking points")), len(nb["cells"]) - 1)
    cells = [md("## ✨ New exercises")]
    for tid, t in new:
        cells += task_cells(tid, t)
    nb["cells"][at:at] = cells
    path.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return len(new)


def main() -> int:
    force = "--force" in sys.argv
    for did, name in NAMES.items():
        path = DRILLS_DIR / f"{name}.ipynb"
        if path.exists() and not force:
            n = add_missing(path, did)
            print(f"update {path.name}: added {n} new exercise(s), your answers kept" if n else f"ok     {path.name} (up to date)")
            continue
        path.write_text(json.dumps(build(did), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"wrote  {path.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
