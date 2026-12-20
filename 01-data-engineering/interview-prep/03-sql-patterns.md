# The 12 SQL Patterns

Almost every SQL round question is one of these patterns, or two of them combined. Learn to recognise which pattern a question needs, then write it from memory. Runnable versions are in `drills/01_sql_patterns.py`.

| # | Pattern | Cue in the question | Core syntax |
|---|---|---|---|
| 1 | Top-N per group | "top 2 per department", "latest per customer" | `DENSE_RANK()/ROW_NUMBER() OVER (PARTITION BY g ORDER BY x DESC)` + filter (`QUALIFY` in Databricks/DuckDB) |
| 2 | Nth highest | "second-highest salary" | `DENSE_RANK() = N`, or `MAX(x) WHERE x < (SELECT MAX(x))` |
| 3 | Self-join | "earns more than manager", "same city pairs" | `FROM t a JOIN t b ON a.manager_id = b.id` |
| 4 | Find / remove duplicates | "detect duplicates", "keep latest" | `GROUP BY key HAVING COUNT(*) > 1`; `ROW_NUMBER() = 1` |
| 5 | Anti join | "never ordered", "orphan rows" | `LEFT JOIN ... WHERE b.key IS NULL` / `NOT EXISTS` |
| 6 | Semi join | "customers who ordered at least once" | `WHERE EXISTS (...)` (doesn't multiply rows the way JOIN does) |
| 7 | Running / moving aggregates | "cumulative", "7-day average" | `SUM() OVER (ORDER BY d ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)` |
| 8 | Row-to-row comparison | "change vs previous", "days between orders" | `LAG()` / `LEAD()` |
| 9 | Conditional aggregation / pivot | "count of each status per day" | `SUM(CASE WHEN status='x' THEN 1 ELSE 0 END)` or `COUNT_IF` |
| 10 | Gaps and islands | "consecutive days/weeks", "streaks" | `date - ROW_NUMBER() * interval` gives a group ID |
| 11 | Compare with an aggregate | "above department average" | window `AVG() OVER (PARTITION BY dept)`, or join to a grouped CTE |
| 12 | Fan-out check | "totals look too high after join" | check uniqueness of the join key *before* summing |

## Ranking functions, side by side
Salaries 300, 250, 250, 200:

| salary | ROW_NUMBER | RANK | DENSE_RANK |
|---|---|---|---|
| 300 | 1 | 1 | 1 |
| 250 | 2 | 2 | 2 |
| 250 | 3 | 2 | 2 |
| 200 | 4 | **4** | **3** |

Say out loud which one you chose and why. Interviewers are checking that you thought about ties.

## Order of execution (explains most "why doesn't this work" errors)
`FROM/JOIN → WHERE → GROUP BY → HAVING → window functions → SELECT → DISTINCT → ORDER BY → LIMIT`

So you can't filter on a window function in `WHERE`. Use a CTE or `QUALIFY`.

## NULL rules
- `NULL = NULL` is unknown, not true → use `IS NULL` / `IS NOT DISTINCT FROM`
- `COUNT(*)` counts rows; `COUNT(col)` skips NULLs
- `NOT IN (subquery with a NULL)` returns no rows, so prefer `NOT EXISTS`
- `AVG` ignores NULLs, which may or may not be what the business means

## How to answer in the interview
1. Restate the question with the grain ("one row per department").
2. Ask about ties, NULLs and empty results.
3. Write a CTE per step, with readable names.
4. Walk through a 3-row example by hand.
5. Mention performance: indexes or clustering on the partition and join keys, and filtering early.

## Practice
- LeetCode SQL 50 (free): covers all 12 patterns.
- DataLemur: real company questions.
- Do 2 a day during weeks 5–6 and time yourself: about 10 minutes for medium questions.
