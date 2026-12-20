# A. SQL ★★★

[← Question bank](../02-question-bank.md) · Patterns with real outputs: [03-sql-patterns.md](../03-sql-patterns.md) · Drill: [01_sql_patterns.py](../drills/01_sql_patterns.py)

Each answer has the same shape: **short answer** (what you'd say first), **explanation**, **example**, and **follow-ups** (what the interviewer asks next).

---

### A1. Write SQL to find the top 2 highest salaries per department. ★★★

**Short answer:** rank salaries within each department using a window function partitioned by department, then keep ranks 1 and 2. I'd use `DENSE_RANK` so tied salaries share a rank.

**Explanation:** `GROUP BY` can't do this, because it collapses each department into one row. A window function keeps every row and adds a rank calculated *within* its department. The filter has to happen in an outer query (or `QUALIFY`), because `WHERE` runs before window functions are computed.

**Example:**
```sql
WITH ranked AS (
  SELECT dept, name, salary,
         DENSE_RANK() OVER (PARTITION BY dept ORDER BY salary DESC) AS rnk
  FROM employees
)
SELECT dept, name, salary FROM ranked WHERE rnk <= 2;
```
With the sample data, Eng returns John (260k) and Asha (250k), Sales returns Karan and Priya, and HR returns only Dev (one employee). Full output and walkthrough: [pattern 1](../03-sql-patterns.md#pattern-1-top-n-per-group).

**Follow-ups:**
- *"Why DENSE_RANK and not ROW_NUMBER?"* `ROW_NUMBER` returns exactly two rows but breaks ties arbitrarily. `DENSE_RANK` returns all tied rows. Ask the interviewer which the business wants.
- *"Do it without window functions."* Use a correlated subquery: `WHERE (SELECT COUNT(DISTINCT e2.salary) FROM employees e2 WHERE e2.dept = e.dept AND e2.salary > e.salary) < 2`. It's slower (it runs once per row), but it shows you understand the logic.

---

### A2. Find the second-highest salary. ★★★

**Short answer:** `SELECT MAX(salary) FROM employees WHERE salary < (SELECT MAX(salary) FROM employees)`. For a general Nth, rank distinct salaries with `DENSE_RANK` and pick rank N.

**Explanation:** the subquery finds the top salary; the outer query takes the maximum of everything below it. That's the second-highest *distinct* value, even if several people share the top salary.

**Example:** salaries 260k, 250k, 180k, 180k, … → the inner query gives 260k, and the outer query takes the max below it: **250k**. For the 3rd highest:
```sql
SELECT DISTINCT salary FROM (
  SELECT salary, DENSE_RANK() OVER (ORDER BY salary DESC) AS rnk FROM employees
) WHERE rnk = 3;      -- 180000
```

**Follow-ups:**
- *"What if there's no second salary?"* The `MAX` version returns `NULL` (correct, and often what's expected). The `DENSE_RANK` version returns no rows. Wrap it in a scalar subquery to force a `NULL`.
- *"Why not `ORDER BY salary DESC LIMIT 1 OFFSET 1`?"* If two people share the top salary, `OFFSET 1` returns the top salary again. You'd need `SELECT DISTINCT salary` first.

---

### A3. Find employees who earn more than their direct manager. ★★

**Short answer:** self-join the employees table to itself on `employee.manager_id = manager.emp_id`, then compare the two salaries.

**Example:**
```sql
SELECT e.name AS employee, e.salary, m.name AS manager, m.salary AS manager_salary
FROM employees e
JOIN employees m ON e.manager_id = m.emp_id
WHERE e.salary > m.salary;
```
Result: John (260k) > Asha (250k), and Karan (160k) > Priya (150k).

**Explanation:** two aliases make one table act as two: `e` holds employee rows and `m` holds manager rows. An inner join automatically excludes people with no manager (`manager_id IS NULL`), which is correct here, since there's no one to compare them with.

**Follow-up:** *"Show each manager's highest-paid report."* Join the same way, then apply [pattern 1](../03-sql-patterns.md#pattern-1-top-n-per-group) partitioned by `m.emp_id`.

---

### A4. How do you detect duplicate records? How do you keep only one? ★★★

**Short answer:** to find them, `GROUP BY` the columns that should be unique and keep groups `HAVING COUNT(*) > 1`. To keep one, number the rows within each key using `ROW_NUMBER()`, ordered so the row to keep is first, and keep row 1.

**Example: finding them**
```sql
SELECT order_id, COUNT(*) AS copies
FROM bronze_orders
GROUP BY order_id
HAVING COUNT(*) > 1;
```
**Example: keeping the latest version of each order**
```sql
SELECT *
FROM bronze_orders
QUALIFY ROW_NUMBER() OVER (PARTITION BY order_id
                           ORDER BY updated_at DESC, ingested_at DESC) = 1;
```

**Explanation:** first clarify which kind of duplicate you have:
1. **Exact duplicates** (every column identical, e.g. the same file loaded twice): `SELECT DISTINCT` is enough.
2. **Versions of the same record** (same `order_id`, different status or amount): you need a rule for which version wins, usually the latest `updated_at`, with a second column as a tie-breaker.

**Follow-up:** *"How do you stop duplicates coming back?"* Fix the cause, not the symptom: idempotent loads (`MERGE` on `order_id`), deduplicating within each incoming batch before the MERGE, and a uniqueness test that fails the pipeline. See [I3](I-data-quality.md#i3-you-find-duplicates-in-a-production-dataset-how-do-you-handle-and-prevent-them-).

---

### A5. From a transactions table, find users who placed more than 20 critical orders every week for at least one month. ★

**Short answer:** three steps. (1) Count critical orders per user per week and keep weeks with more than 20. (2) Find runs of consecutive qualifying weeks with the gaps-and-islands trick. (3) Keep runs of 4 or more weeks.

**Example (verified in DuckDB):**
```sql
WITH weekly AS (                                   -- 1) qualifying weeks
  SELECT user_id, date_trunc('week', order_ts) AS wk, COUNT(*) AS n
  FROM orders
  WHERE priority = 'critical'
  GROUP BY user_id, date_trunc('week', order_ts)
  HAVING COUNT(*) > 20
),
islands AS (                                       -- 2) consecutive weeks share the same grp
  SELECT user_id, wk,
         wk - INTERVAL (7 * ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY wk)) DAY AS grp
  FROM weekly
)
SELECT user_id, MIN(wk) AS first_week, COUNT(*) AS consecutive_weeks   -- 3) runs of 4+ weeks
FROM islands
GROUP BY user_id, grp
HAVING COUNT(*) >= 4;
```
Test data: user u1 has 22 critical orders in each of 4 consecutive weeks. u2 has 25 a week but skips a week. u3 has only 10 a week. **Only u1 is returned.**

**Explanation of step 2:** if weeks are consecutive, subtracting `7 × row_number` days from each week gives the same date. Jan 5 − 7, Jan 12 − 14, Jan 19 − 21 and Jan 26 − 28 all equal Dec 29. A missing week breaks the run and changes the value, starting a new island.

**Follow-up:** *"What is a month: 4 weeks or a calendar month?"* Ask. For calendar months, group the qualifying weeks by `date_trunc('month', wk)` and require every week of that month to qualify.

---

### A6. Explain INNER JOIN vs LEFT JOIN with a real project example. ★★

**Short answer:** an INNER JOIN keeps only rows with a match on both sides. A LEFT JOIN keeps every row from the left table and fills the right side with `NULL` where there's no match.

**Example:** daily revenue from `orders` joined to `customers` for the customer's city.
```sql
-- INNER: orders whose customer is missing from customers silently disappear
SELECT o.order_id, o.amount, c.city
FROM orders o JOIN customers c ON o.customer_id = c.customer_id;

-- LEFT: every order is kept; a missing customer shows city = NULL
SELECT o.order_id, o.amount, c.city
FROM orders o LEFT JOIN customers c ON o.customer_id = c.customer_id;
```
In a real pipeline, a new customer's orders can arrive before the customer record (a *late-arriving dimension*). With an INNER join, revenue is understated without anyone noticing. With a LEFT join, total revenue stays right, and `COUNT(*) WHERE c.customer_id IS NULL` becomes a data-quality metric. (In a star schema, map these orders to an "unknown" customer key, −1.)

**Follow-up:** *"What's the row count of a LEFT JOIN?"* At least the number of left rows, and **more** if the right key isn't unique (fan-out; see [pattern 12](../03-sql-patterns.md#pattern-12-the-fan-out-trap-inflated-totals-after-a-join)).

---

### A7. How do you handle NULL values in SQL and PySpark? ★★

**Short answer:** first decide what the NULL *means* (unknown, not applicable, or missing because of a bug), then handle it explicitly: replace it with a default, filter it out, quarantine the row, or keep it and use NULL-safe comparisons.

**SQL tools:**
```sql
COALESCE(discount, 0)                -- default value
WHERE email IS NOT NULL              -- filter (never "= NULL")
a IS NOT DISTINCT FROM b             -- NULL-safe equality: NULL vs NULL is true
COUNT(col) / COUNT(*)                -- share of non-null values
NULLIF(quantity, 0)                  -- turns 0 into NULL (avoids divide-by-zero)
```
**PySpark tools:**
```python
from pyspark.sql import functions as F
df.fillna({"discount": 0, "country": "UNKNOWN"})       # defaults per column
df.dropna(subset=["customer_id"])                      # drop rows missing a key
df.withColumn("disc", F.coalesce("discount", F.lit(0)))
df1.join(df2, df1.k.eqNullSafe(df2.k))                 # NULL-safe join condition
```

**The business rule matters more than the syntax:**
- NULL **key** (`customer_id`): don't drop it silently. Quarantine it and alert, because the row can't be joined.
- NULL **measure** (`discount`): defaulting to 0 is usually safe. NULL `amount` is not: dropping or zeroing it changes revenue.
- NULL **attribute** (`middle_name`): often fine to keep as is.

**Follow-up:** *"Why did my `NOT IN` return nothing?"* The subquery contains a NULL. See [pattern 5](../03-sql-patterns.md#pattern-5-anti-join-rows-with-no-match).

---

### A8. What is indexing in SQL and how does it improve performance? ★

**Short answer:** an index is a separate sorted structure (usually a B-tree) that maps column values to row locations, so the database can jump to matching rows instead of scanning the whole table. Reads get faster; writes get slower, because every index must be updated too.

**Example:** `SELECT * FROM orders WHERE customer_id = 42` on 50 million rows. With no index, all 50M rows are scanned. With an index on `customer_id`, a B-tree lookup takes about 26 steps (log₂ 50M) and then reads only the matching rows.

**Lakehouse angle (say this; it shows modern knowledge):** Delta, Iceberg and Snowflake don't use classic B-tree indexes. They get the same effect through **data skipping**: min/max statistics per file, plus clustering (liquid clustering, Z-order) so each file holds a narrow range of values. Bloom filters help with point lookups on high-cardinality columns. See [04 §6](../04-spark-delta-performance.md#6-delta-file-layout-the-10000-files-to-return-10-rows-problem).

**Follow-up:** *"When would an index not help?"* For low-selectivity filters (`WHERE status = 'active'` matching 90% of rows, where a scan is cheaper), for functions applied to the column (`WHERE YEAR(order_date) = 2026`), and for small tables.

---

### A9. Running total, previous row, rank without gaps. ★★

**Short answer:**
- Running total: `SUM(amount) OVER (ORDER BY order_date ROWS UNBOUNDED PRECEDING)`
- Previous row: `LAG(amount) OVER (PARTITION BY customer_id ORDER BY order_date)`
- Rank without gaps: `DENSE_RANK() OVER (ORDER BY salary DESC)`

Worked examples with real outputs: patterns [7](../03-sql-patterns.md#pattern-7-running-totals-and-moving-averages), [8](../03-sql-patterns.md#pattern-8-compare-with-the-previous-or-next-row-lag--lead), and [the ranking comparison](../03-sql-patterns.md#ranking-functions-side-by-side).

**Follow-up:** *"Why are my running totals equal on two rows?"* The default frame is `RANGE`, which treats rows with the same `ORDER BY` value as one group. Use `ROWS` and add a tie-breaker column.
