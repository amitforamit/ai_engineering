# The 12 SQL Patterns (with worked examples)

Almost every SQL round question is one of these 12 patterns, or two of them combined. For each pattern this guide gives:

- **When you'll see it:** the wording in the question that signals the pattern
- **The idea:** why the technique works, in plain words
- **Worked example:** a query run against the sample tables below, with its **real output** (every query here was executed in DuckDB)
- **Step by step:** what the database does, row by row
- **Pitfalls and variants:** what interviewers probe next, plus the PySpark equivalent

Runnable versions are in [`drills/01_sql_patterns.py`](drills/01_sql_patterns.py). The syntax works in Databricks SQL, DuckDB and most warehouses (`QUALIFY` is supported by Databricks, DuckDB, Snowflake and BigQuery; in Postgres or SQL Server, use a CTE instead).

---

## Sample tables used throughout

**employees**

| emp_id | name | dept | salary | manager_id |
|---:|---|---|---:|---:|
| 1 | Asha | Eng | 250000 | NULL |
| 2 | Ravi | Eng | 180000 | 1 |
| 3 | Meera | Eng | 180000 | 1 |
| 4 | John | Eng | 260000 | 1 |
| 5 | Priya | Sales | 150000 | NULL |
| 6 | Karan | Sales | 160000 | 5 |
| 7 | Neha | Sales | 120000 | 5 |
| 8 | Dev | HR | 90000 | NULL |

**customers**

| customer_id | name | city |
|---:|---|---|
| 1 | Acme | Pune |
| 2 | Globex | Delhi |
| 3 | Initech | Pune |
| 4 | Umbrella | Mumbai |

**orders**

| order_id | customer_id | order_date | amount | status |
|---:|---:|---|---:|---|
| 101 | 1 | 2026-01-05 | 500 | delivered |
| 102 | 2 | 2026-01-05 | 120 | cancelled |
| 103 | 1 | 2026-01-07 | 300 | delivered |
| 104 | 3 | 2026-01-08 | 80 | delivered |
| 105 | 1 | 2026-01-10 | 200 | returned |
| 106 | 2 | 2026-01-12 | 450 | delivered |

**logins**: (`u1`: Jan 1, 2, 3, 5) and (`u2`: Jan 1, 3, 4)

---

## Before the patterns: how SQL actually runs

SQL is written in one order but executed in another. Knowing the execution order explains most "why doesn't this work?" errors:

```
FROM / JOIN → WHERE → GROUP BY → HAVING → window functions → SELECT → DISTINCT → ORDER BY → LIMIT
```

**Example of why this matters:** you can't write `WHERE rnk <= 2` when `rnk` is a window function computed in the same `SELECT`, because `WHERE` runs *before* window functions exist. That's why patterns 1, 4 and 11 use a CTE or `QUALIFY` (a filter that runs *after* window functions).

### Window functions in 30 seconds
A window function computes a value for each row using a "window" of related rows, **without collapsing the rows** (unlike `GROUP BY`).

```sql
function() OVER (PARTITION BY <group columns> ORDER BY <sort columns> <frame>)
```

- `PARTITION BY dept`: restart the calculation for each department (like GROUP BY, but rows are kept).
- `ORDER BY salary DESC`: the order inside each partition (needed for ranking, running totals, LAG/LEAD).
- Frame (`ROWS BETWEEN 2 PRECEDING AND CURRENT ROW`): which rows around the current one to include (needed for moving averages).

---

## Pattern 1: Top-N per group

**When you'll see it:** "top 2 salaries per department", "latest order per customer", "best-selling product per category".

**The idea:** rank rows *within each group*, then keep ranks ≤ N. `PARTITION BY` creates the groups; `ORDER BY` decides what "top" means.

**Worked example:** top 2 salaries per department.
```sql
WITH ranked AS (
  SELECT dept, name, salary,
         DENSE_RANK() OVER (PARTITION BY dept ORDER BY salary DESC) AS rnk
  FROM employees
)
SELECT dept, name, salary, rnk
FROM ranked
WHERE rnk <= 2
ORDER BY dept, rnk;
```

| dept | name | salary | rnk |
|---|---|---:|---:|
| Eng | John | 260000 | 1 |
| Eng | Asha | 250000 | 2 |
| HR | Dev | 90000 | 1 |
| Sales | Karan | 160000 | 1 |
| Sales | Priya | 150000 | 2 |

**Step by step:**
1. `PARTITION BY dept` splits the rows into three groups: Eng (4 rows), Sales (3), HR (1).
2. Inside Eng, rows are sorted by salary descending: John 260k → Asha 250k → Ravi 180k → Meera 180k.
3. `DENSE_RANK` assigns 1, 2, 3, 3 (Ravi and Meera tie).
4. The outer `WHERE rnk <= 2` keeps John and Asha. HR has only one employee, so it returns just one row.

**Pitfalls and follow-ups:**
- *"What if two people tie for 2nd place?"* With `DENSE_RANK`, both appear (you may get more than N rows). With `ROW_NUMBER`, exactly N rows come back, but which tied row wins is arbitrary unless you add a tie-breaker (`ORDER BY salary DESC, emp_id`). **Say which you chose and why.**
- *"Latest order per customer"* is the same pattern with `ROW_NUMBER() ... ORDER BY order_date DESC` and `= 1` (see pattern 4).
- Shorter form with `QUALIFY`: `SELECT ... FROM employees QUALIFY DENSE_RANK() OVER (...) <= 2`.

**PySpark:**
```python
from pyspark.sql import Window, functions as F
w = Window.partitionBy("dept").orderBy(F.col("salary").desc())
top2 = employees.withColumn("rnk", F.dense_rank().over(w)).filter("rnk <= 2")
```

---

## Pattern 2: Nth highest value

**When you'll see it:** "second-highest salary", "3rd most expensive product".

**The idea:** either exclude the maximum and take the maximum of what's left (2nd only), or rank distinct values and pick rank N (any N).

**Worked example A:** second-highest salary (classic version).
```sql
SELECT MAX(salary) AS second_highest
FROM employees
WHERE salary < (SELECT MAX(salary) FROM employees);
```

| second_highest |
|---:|
| 250000 |

The inner query finds the maximum (260000). The outer query looks only at salaries below it and takes the maximum of those: 250000.

**Worked example B:** any N (here N = 3).
```sql
SELECT DISTINCT salary AS third_highest
FROM (SELECT salary, DENSE_RANK() OVER (ORDER BY salary DESC) AS rnk FROM employees)
WHERE rnk = 3;
```

| third_highest |
|---:|
| 180000 |

`DENSE_RANK` gives 260k → 1, 250k → 2, 180k → 3 (twice, for Ravi and Meera), and so on. `DISTINCT` collapses the two 180k rows into one answer.

**Pitfalls:**
- If there's no Nth value (e.g. only one distinct salary), version A returns `NULL` and version B returns no rows. Interviewers often ask you to *return NULL explicitly*: wrap B as `SELECT (SELECT ... ) AS third_highest`.
- Using `RANK` instead of `DENSE_RANK` can skip numbers after ties, so "rank 3" might not exist.
- `ORDER BY salary DESC LIMIT 1 OFFSET 1` only works if salaries are distinct. Mention this.

---

## Pattern 3: Self-join

**When you'll see it:** "employees who earn more than their manager", "pairs of customers in the same city", "compare each row with a related row in the same table".

**The idea:** join the table to itself using two aliases, as if there were two copies: one for the employee, one for the manager.

**Worked example:**
```sql
SELECT e.name AS employee, e.salary, m.name AS manager, m.salary AS manager_salary
FROM employees e
JOIN employees m ON e.manager_id = m.emp_id
WHERE e.salary > m.salary;
```

| employee | salary | manager | manager_salary |
|---|---:|---|---:|
| John | 260000 | Asha | 250000 |
| Karan | 160000 | Priya | 150000 |

**Step by step:**
1. `e` is "the employee" and `m` is "the manager". For each employee row, the join finds the row whose `emp_id` equals the employee's `manager_id`.
2. Asha, Priya and Dev have `manager_id = NULL`, so the inner join drops them (they have no manager to compare against).
3. The `WHERE` keeps pairs where the employee earns more.

**Follow-ups:**
- *"Include employees without a manager"*: use `LEFT JOIN` and move the comparison into a `CASE` expression, or the `WHERE` will remove the NULL rows again.
- *"Customer pairs in the same city"*: `FROM customers a JOIN customers b ON a.city = b.city AND a.customer_id < b.customer_id`. The `<` avoids pairing a row with itself and avoids duplicates such as (Acme, Initech) and (Initech, Acme).

---

## Pattern 4: Find and remove duplicates

**When you'll see it:** "find duplicate records", "keep only the latest version of each record", "dedupe the staging table".

**The idea:**
- *Find:* group by the column(s) that should be unique and keep groups with `COUNT(*) > 1`.
- *Remove:* number the rows inside each key with `ROW_NUMBER`, ordered so the row you want to keep gets number 1, then keep only number 1.

**Worked example A:** find duplicate salary values.
```sql
SELECT salary, COUNT(*) AS n
FROM employees
GROUP BY salary
HAVING COUNT(*) > 1;
```

| salary | n |
|---:|---:|
| 180000 | 2 |

**Worked example B:** keep only each customer's latest order.
```sql
SELECT customer_id, order_id, order_date, amount
FROM orders
QUALIFY ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date DESC) = 1
ORDER BY customer_id;
```

| customer_id | order_id | order_date | amount |
|---:|---:|---|---:|
| 1 | 105 | 2026-01-10 | 200 |
| 2 | 106 | 2026-01-12 | 450 |
| 3 | 104 | 2026-01-08 | 80 |

Customer 1 has three orders (Jan 5, 7, 10). Ordering by date descending numbers Jan 10 as 1, so it's kept.

**Pitfalls:**
- Decide what "duplicate" means: *exact* duplicates (every column equal, so `SELECT DISTINCT` works) or *same business key, different versions* (needs `ROW_NUMBER` with a clear "latest" rule).
- Always add a tie-breaker if two versions can share the same timestamp: `ORDER BY updated_at DESC, ingestion_time DESC`.
- In a pipeline, deduplicating once isn't enough. Prevent duplicates with idempotent writes (`MERGE`); see [drill 2](drills/02_idempotency.py).

**PySpark:** `df.dropDuplicates(["order_id"])` for exact keys (which row survives is arbitrary), or the `ROW_NUMBER` window approach for "keep latest".

---

## Pattern 5: Anti join (rows with no match)

**When you'll see it:** "customers who never ordered", "orders whose customer doesn't exist (orphans)", "products never sold".

**The idea:** a `LEFT JOIN` keeps every left row. Where no match exists, the right side's columns are `NULL`. Filtering on that `NULL` leaves exactly the unmatched rows.

**Worked example:** customers with no orders.
```sql
SELECT c.customer_id, c.name
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE o.order_id IS NULL;
```

| customer_id | name |
|---:|---|
| 4 | Umbrella |

**Equivalent with `NOT EXISTS`** (often clearer, and safe with NULLs):
```sql
SELECT * FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id);
```

**The `NOT IN` trap (interviewers love this one):**
```sql
SELECT COUNT(*) AS rows_returned
FROM customers
WHERE customer_id NOT IN (SELECT manager_id FROM employees);
```

| rows_returned |
|---:|
| 0 |

Zero rows, even though customers 2, 3 and 4 aren't managers. Why? `manager_id` contains `NULL`. `x NOT IN (1, 5, NULL)` means `x <> 1 AND x <> 5 AND x <> NULL`, and `x <> NULL` is *unknown*, so the whole condition is never true. **Use `NOT EXISTS`**, or filter NULLs out of the subquery.

**Data engineering use:** orphan detection is a standard data-quality check (referential integrity). See `fk_customer` in [drill 5](drills/05_data_quality.py).

---

## Pattern 6: Semi join (rows that have at least one match)

**When you'll see it:** "customers who placed at least one order".

**The idea:** `EXISTS` asks "is there at least one matching row?". It returns each left row **once**, however many matches there are. A regular `JOIN` returns the left row once *per match*.

**Worked example:**
```sql
SELECT c.customer_id, c.name
FROM customers c
WHERE EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id);
```

| customer_id | name |
|---:|---|
| 1 | Acme |
| 2 | Globex |
| 3 | Initech |

**Compare with a plain JOIN**, which repeats each customer once per order:

| customer_id | name |
|---:|---|
| 1 | Acme |
| 1 | Acme |
| 1 | Acme |
| 2 | Globex |
| 2 | Globex |
| 3 | Initech |

Fixing this with `SELECT DISTINCT` works, but it hides the intent and costs an extra sort. `EXISTS` (Spark: `join(..., how="left_semi")`) says what you mean.

---

## Pattern 7: Running totals and moving averages

**When you'll see it:** "cumulative revenue", "7-day moving average", "running count".

**The idea:** an aggregate used as a window function, with a *frame* that says which rows to include: everything up to the current row (running total), or the last N rows (moving average).

**Worked example:**
```sql
SELECT order_date, amount,
       SUM(amount) OVER (ORDER BY order_date ROWS UNBOUNDED PRECEDING) AS running_total,
       ROUND(AVG(amount) OVER (ORDER BY order_date
                               ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 1) AS moving_avg_3
FROM orders
ORDER BY order_date, order_id;
```

| order_date | amount | running_total | moving_avg_3 |
|---|---:|---:|---:|
| 2026-01-05 | 500 | 500 | 500.0 |
| 2026-01-05 | 120 | 620 | 310.0 |
| 2026-01-07 | 300 | 920 | 306.7 |
| 2026-01-08 | 80 | 1000 | 166.7 |
| 2026-01-10 | 200 | 1200 | 193.3 |
| 2026-01-12 | 450 | 1650 | 243.3 |

**Step by step:** row 3's running total is 500 + 120 + 300 = 920. Its moving average covers itself and the 2 rows before it: (500 + 120 + 300) / 3 = 306.7. Row 1 has no earlier rows, so its average is just 500.

**Pitfalls:**
- `ROWS` counts physical rows; `RANGE` groups rows with equal `ORDER BY` values. Two orders on Jan 5 get the *same* running total under the default `RANGE` frame. Be explicit.
- "7-day" moving average with missing days: `ROWS 6 PRECEDING` means 7 *rows*, not 7 *days*. For calendar days, use `RANGE BETWEEN INTERVAL 6 DAYS PRECEDING AND CURRENT ROW`, or join to a calendar table first.
- Ties in `ORDER BY` make results non-deterministic. Add a tie-breaker (`order_id`).

---

## Pattern 8: Compare with the previous or next row (LAG / LEAD)

**When you'll see it:** "days between consecutive orders", "change vs yesterday", "detect status changes".

**The idea:** `LAG(col)` reads the value from the previous row in the window; `LEAD(col)` reads the next one. No self-join needed.

**Worked example:** days since each customer's previous order.
```sql
SELECT customer_id, order_date,
       LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date) AS prev_order,
       order_date - LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date) AS days_since_prev
FROM orders
ORDER BY customer_id, order_date;
```

| customer_id | order_date | prev_order | days_since_prev |
|---:|---|---|---:|
| 1 | 2026-01-05 | NULL | NULL |
| 1 | 2026-01-07 | 2026-01-05 | 2 |
| 1 | 2026-01-10 | 2026-01-07 | 3 |
| 2 | 2026-01-05 | NULL | NULL |
| 2 | 2026-01-12 | 2026-01-05 | 7 |
| 3 | 2026-01-08 | NULL | NULL |

The first order of each customer has no previous row, so it's `NULL`. Use `LAG(col, 1, default)` to supply a default instead.

**Data engineering use:** detecting changes for SCD2. A row starts a new version when `LAG(city) <> city`.

---

## Pattern 9: Conditional aggregation (pivot)

**When you'll see it:** "count of each status per day as columns", "revenue by quarter in one row per product".

**The idea:** inside a single `GROUP BY`, wrap the value in `CASE WHEN` so each column counts only the rows matching its condition.

**Worked example:**
```sql
SELECT order_date,
       SUM(CASE WHEN status = 'delivered' THEN 1 ELSE 0 END) AS delivered,
       SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled,
       SUM(CASE WHEN status = 'returned'  THEN 1 ELSE 0 END) AS returned
FROM orders
GROUP BY order_date
ORDER BY order_date;
```

| order_date | delivered | cancelled | returned |
|---|---:|---:|---:|
| 2026-01-05 | 1 | 1 | 0 |
| 2026-01-07 | 1 | 0 | 0 |
| 2026-01-08 | 1 | 0 | 0 |
| 2026-01-10 | 0 | 0 | 1 |
| 2026-01-12 | 1 | 0 | 0 |

Shorter forms: `COUNT_IF(status = 'delivered')` (Databricks, DuckDB), `COUNT(*) FILTER (WHERE status = 'delivered')` (Postgres, DuckDB), or the `PIVOT` clause. Use `SUM(CASE WHEN ... THEN amount END)` to pivot amounts instead of counts.

---

## Pattern 10: Gaps and islands (consecutive streaks)

**When you'll see it:** "users who logged in 3 consecutive days", "longest streak", "users with more than 20 orders every week for a month".

**The idea:** for consecutive dates, `date − row_number` gives the **same value** for every row in an unbroken run. Group by that value and each group is one streak ("island").

**Worked example:**
```sql
WITH g AS (
  SELECT user_id, login_date,
         login_date - INTERVAL (ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date)) DAY AS grp
  FROM logins
)
SELECT user_id, MIN(login_date) AS streak_start, MAX(login_date) AS streak_end, COUNT(*) AS days
FROM g
GROUP BY user_id, grp
ORDER BY user_id, streak_start;
```

| user_id | streak_start | streak_end | days |
|---|---|---|---:|
| u1 | 2026-01-01 | 2026-01-03 | 3 |
| u1 | 2026-01-05 | 2026-01-05 | 1 |
| u2 | 2026-01-01 | 2026-01-01 | 1 |
| u2 | 2026-01-03 | 2026-01-04 | 2 |

**Step by step for u1:**

| login_date | row_number | date − row_number |
|---|---:|---|
| Jan 1 | 1 | Dec 31 |
| Jan 2 | 2 | Dec 31 |
| Jan 3 | 3 | Dec 31 |
| Jan 5 | 4 | **Jan 1** (gap, so a new island) |

Then add `HAVING COUNT(*) >= 3` to answer "users with 3+ consecutive days" (only u1).

**Pitfall:** deduplicate first. Two logins on the same day would break the arithmetic, so start from `SELECT DISTINCT user_id, login_date`. For weekly streaks, use `date_trunc('week', ...)` and subtract `7 * row_number` days (as in drill 1, exercise 9).

---

## Pattern 11: Compare each row with an aggregate

**When you'll see it:** "employees earning above their department average", "orders bigger than the customer's average order".

**The idea:** compute the aggregate as a window function, so every row still exists and carries its group's average. Then filter.

**Worked example:**
```sql
SELECT name, dept, salary,
       ROUND(AVG(salary) OVER (PARTITION BY dept)) AS dept_avg
FROM employees
QUALIFY salary > AVG(salary) OVER (PARTITION BY dept)
ORDER BY dept;
```

| name | dept | salary | dept_avg |
|---|---|---:|---:|
| Asha | Eng | 250000 | 217500 |
| John | Eng | 260000 | 217500 |
| Priya | Sales | 150000 | 143333 |
| Karan | Sales | 160000 | 143333 |

The Eng average is (250 + 180 + 180 + 260) / 4 = 217.5k, so Asha and John qualify. Dev is the only HR employee, and nobody beats their own average.

**Alternative** (works everywhere): compute `SELECT dept, AVG(salary) AS avg_sal FROM employees GROUP BY dept` in a CTE, join it back, and filter.

---

## Pattern 12: The fan-out trap (inflated totals after a join)

**When you'll see it:** "the revenue on the dashboard is higher than in the source", or as a hidden bug inside another question.

**The idea:** joining to a table where the join key is **not unique** duplicates rows on the other side. Any `SUM` over those duplicated rows is inflated.

**Worked example:** a `customer_tags` table where customer 1 has two tags (`vip`, `b2b`) and customer 2 has one.
```sql
SELECT c.name, SUM(o.amount) AS revenue
FROM customers c
JOIN orders o        ON o.customer_id = c.customer_id
JOIN customer_tags t ON t.customer_id = c.customer_id
GROUP BY c.name ORDER BY c.name;
```

| name | revenue |
|---|---:|
| Acme | **2000** |
| Globex | 570 |

Acme's real revenue is 500 + 300 + 200 = 1000. Each of its 3 orders was repeated once per tag (2 tags), giving 2000.

**How to detect it:** check the join key is unique *before* summing:
```sql
SELECT customer_id, COUNT(*) AS n FROM customer_tags GROUP BY customer_id HAVING COUNT(*) > 1;
```

| customer_id | n |
|---:|---:|
| 1 | 2 |

**Fix:** use the tags table only as a filter (semi join), or pre-aggregate it to one row per customer before joining:
```sql
SELECT c.name, SUM(o.amount) AS revenue
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
WHERE c.customer_id IN (SELECT customer_id FROM customer_tags)
GROUP BY c.name ORDER BY c.name;
```

| name | revenue |
|---|---:|
| Acme | 1000 |
| Globex | 570 |

**Interview tip:** whenever you write a join followed by `SUM`, say aloud: *"I'm assuming `customer_id` is unique in this table; I'd verify that first."* It signals production experience.

---

## Ranking functions side by side

Real output for the Eng department:

| name | salary | ROW_NUMBER | RANK | DENSE_RANK |
|---|---:|---:|---:|---:|
| John | 260000 | 1 | 1 | 1 |
| Asha | 250000 | 2 | 2 | 2 |
| Ravi | 180000 | 3 | 3 | 3 |
| Meera | 180000 | 4 | 3 | 3 |

If a fifth person earned 170000, they'd get `ROW_NUMBER` 5, `RANK` **5** (the tie "uses up" rank 4), and `DENSE_RANK` **4** (no gaps).

| Use | Function |
|---|---|
| Exactly one row per group (dedupe, latest record) | `ROW_NUMBER` + a tie-breaker |
| Competition-style ranking ("1, 2, 2, 4") | `RANK` |
| Nth distinct value, top-N salary *levels* | `DENSE_RANK` |

---

## NULL rules that catch people out

| Expression | Result | Why |
|---|---|---|
| `NULL = NULL` | unknown (not true) | NULL means "unknown"; two unknowns aren't known to be equal |
| `col IS NULL` | true/false | The correct way to test for NULL |
| `a IS NOT DISTINCT FROM b` | true when both are NULL | NULL-safe equality (Spark: `eqNullSafe`, `<=>`) |
| `COUNT(*)` vs `COUNT(col)` | rows vs non-NULL values | Quick null-rate check: `1 - COUNT(col) / COUNT(*)` |
| `AVG(col)` | ignores NULLs | Average of 10, NULL, 20 is 15, not 10 |
| `x NOT IN (… NULL …)` | never true | See pattern 5; use `NOT EXISTS` |
| `NULL` in `GROUP BY` | forms its own group | All NULL keys land in one group, a common source of skew in Spark |

---

## How to answer a SQL question in an interview

1. **Restate it with the grain:** "So you want one row per department with its top 2 salaries."
2. **Ask about edge cases:** ties, NULLs, empty groups, duplicate rows.
3. **Write it in steps:** one CTE per step, with readable names (`ranked`, `daily_totals`).
4. **Walk through 2–3 rows by hand**, exactly like the step-by-step sections above.
5. **Mention performance:** filter early, check join-key uniqueness, cluster or index on partition and join keys.

## Practice
- [LeetCode SQL 50](https://leetcode.com/studyplan/top-sql-50/): covers all 12 patterns.
- [DataLemur](https://datalemur.com/): real company questions.
- During weeks 5–6, solve 2 a day and time yourself (target: under 10 minutes for medium questions). For each one, write down *which pattern* it was. That's the skill being trained.
