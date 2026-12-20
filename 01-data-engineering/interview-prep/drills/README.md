# Drills

## ⭐ Interactive notebooks (recommended)

Open any `0N_*.ipynb` in VS Code (Jupyter extension), choose the kernel **Python (ai_engineering)** at the top right, run the first cell, then work through the exercises:

```sql
%%sql --check 1.3
SELECT ...            -- your answer; you get ✅ or ❌ with the rows that differ
```

| In a cell | What it does |
|---|---|
| `%%sql` + any SQL | Runs on the drill's DuckDB tables and shows the result as a table |
| `%%sql --check 1.3` | Grades your answer against the hidden solution (state exercises: runs your statement on a fresh table, often twice, to test idempotency) |
| `dk.hint("1.3")` | Next hint (call again for more) |
| `dk.solution("1.3")` | Model answer, why it works, the interview takeaway |
| `dk.tasks()` / `dk.progress()` | Status of this drill / all drills (saved in `drill-progress.json`) |
| `dk.reset()` | Rebuild the tables if you broke them |

| Notebook | Exercises |
|---|---|
| `01_sql_patterns.ipynb` | 14: ranking & ties, 2nd highest, self-join, duplicates, dedupe, anti joins, running totals, fan-out, gaps & islands, plus 4 challenges |
| `02_idempotency.ipynb` | 4: idempotent MERGE, atomic delete+insert (replaceWhere), uniqueness test, reconciliation |
| `03_scd2.ipynb` | 5: point-in-time join, current snapshot, as-of query, SCD2 close + insert steps |
| `04_late_data.ipynb` | 4: dedupe by event id, measuring lateness, lookback upsert, bitemporal "as of" |
| `05_data_quality.ipynb` | 6: uniqueness, quarantine list, accepted values, null rate, volume band, reconciliation |

The exercises live in `drill_tasks.py` (spoilers!) and the engine in `drillkit.py`. `course notebooks` recreates missing notebooks; `course notebooks --force` resets them (erases your answers).

## Script versions

These are small runnable exercises: one concept each, with self-checks. They need no cloud account.

```bash
:: from the repo root, using the project .venv (setup_env.bat installs duckdb>=1.4, needed for MERGE INTO)
course drills                                                   :: run all five
course python 01-data-engineering\interview-prep\drills\01_sql_patterns.py   :: run one
```

| Drill | Interview question it answers |
|---|---|
| `01_sql_patterns.py` | Top-N per group, 2nd highest, employee > manager, duplicates, anti join, running totals, fan-out, gaps & islands |
| `02_idempotency.py` | "A pipeline failed halfway, the rerun made revenue jump 40%. Why, and how do you prevent it?" |
| `03_scd2.py` | "Implement SCD Type 2" plus a point-in-time join |
| `04_late_data.py` | "How do you handle late-arriving data?" (naive vs rolling lookback, with dedupe) |
| `05_data_quality.py` | "Design a data-quality framework" plus reconciliation against the source |

Each file ends with **talking points** (what to say) and a **YOUR TURN** task (no answer given). Do the YOUR TURN tasks: being able to write the query without help is what gets tested.

**Same ideas in Databricks:** once a drill makes sense, rebuild it as a Lakeflow pipeline in your Free Edition workspace. Use `MERGE INTO` or `replaceWhere` for drill 2, `apply_changes` for drill 3, `withWatermark` for drill 4, and expectations for drill 5.
