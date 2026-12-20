# Drills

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
