"""Exercises for the interactive drills (used by drillkit.py).

Each drill: title, setup SQL (rebuilds its tables), tasks.
Each task:
  kind      "result" (compare your query's result with the solution's) or
            "state"  (run your statement on a fresh setup, then compare the `verify` query)
  setup     SQL run before grading (optional; resets the tables the task touches)
  repeat    state tasks: run the statement this many times (proves idempotency)
  ordered   result must be in the same order (default False)
  hints, solution, explain, takeaway
Spoiler warning: the solutions are below. Try the exercise in the notebook first.
"""

# =============================================================================
# 01 · SQL patterns
# =============================================================================
_D01_SETUP = """
CREATE OR REPLACE TABLE emp AS SELECT * FROM (VALUES
  (1,'Asha', 'Eng',   250000, NULL),
  (2,'Ravi', 'Eng',   180000, 1),
  (3,'Meera','Eng',   180000, 1),
  (4,'John', 'Eng',   260000, 1),
  (5,'Priya','Sales', 150000, NULL),
  (6,'Karan','Sales', 160000, 5),
  (7,'Neha', 'Sales', 120000, 5),
  (8,'Dev',  'HR',     90000, NULL)
) t(id, name, dept, salary, manager_id);

CREATE OR REPLACE TABLE orders AS SELECT * FROM (VALUES
  (101, 1, DATE '2026-01-05', 500.0, 'critical'),
  (101, 1, DATE '2026-01-05', 500.0, 'critical'),
  (102, 2, DATE '2026-01-06', 120.0, 'normal'),
  (103, 1, DATE '2026-01-07', 300.0, 'critical'),
  (104, 3, DATE '2026-01-09',  80.0, 'normal'),
  (105, 9, DATE '2026-01-10', 999.0, 'normal')
) t(order_id, customer_id, order_date, amount, priority);

CREATE OR REPLACE TABLE customers AS SELECT * FROM (VALUES
  (1,'Acme'), (2,'Globex'), (3,'Initech'), (4,'Umbrella')
) t(customer_id, name);

-- 1.15: the NOT IN trap (from a real interview post)
CREATE OR REPLACE TABLE customers_np AS SELECT * FROM (VALUES (1,'Asha'), (2,'Ravi'), (3,'Meera')) t(id, name);
CREATE OR REPLACE TABLE orders_np AS SELECT * FROM (VALUES (101, 1), (102, NULL)) t(order_id, customer_id);

-- 1.16: review an AI-generated query
CREATE OR REPLACE TABLE sales AS SELECT * FROM (VALUES (1, 1, 100.0), (2, 1, 100.0), (3, 2, 50.0)) t(order_id, customer_id, amount);
CREATE OR REPLACE TABLE customer_addresses AS SELECT * FROM (VALUES
  (1, 'Acme', 'Pune'), (1, 'Acme', 'Mumbai'), (2, 'Globex', 'Delhi')) t(customer_id, name, city);

-- 1.17: latest record per customer, with ties and NULLs
CREATE OR REPLACE TABLE customer_updates AS SELECT * FROM (VALUES
  (1, 101, 'Pune',    DATE '2026-12-10'),
  (2, 101, 'Mumbai',  DATE '2026-12-15'),
  (3, 102, 'Delhi',   DATE '2026-12-12'),
  (4, 102, 'Chennai', DATE '2026-12-12'),
  (5, 103, 'Kochi',   NULL),
  (6, 103, 'Goa',     DATE '2026-12-01')
) t(record_id, customer_id, city, updated_at);

CREATE OR REPLACE TABLE weekly AS SELECT * FROM (VALUES
  ('u1', DATE '2026-01-05'), ('u1', DATE '2026-01-12'), ('u1', DATE '2026-01-19'),
  ('u1', DATE '2026-01-26'), ('u2', DATE '2026-01-05'), ('u2', DATE '2026-01-19'),
  ('u2', DATE '2026-01-26')
) t(user_id, week_start);
"""

D01 = {
    "title": "SQL patterns",
    "setup": _D01_SETUP,
    "tasks": {
        "1.1": {
            "title": "Top 2 salaries per department (ties share a rank)",
            "hints": ["You need a rank *within* each department: a window function with PARTITION BY dept.",
                      "ROW_NUMBER breaks ties arbitrarily; RANK skips numbers after ties; DENSE_RANK doesn't skip.",
                      "Rank in a CTE (or use QUALIFY), then keep rank <= 2."],
            "solution": """WITH r AS (
  SELECT dept, name, salary,
         DENSE_RANK() OVER (PARTITION BY dept ORDER BY salary DESC) AS rnk
  FROM emp)
SELECT dept, name, salary FROM r WHERE rnk <= 2""",
            "explain": "DENSE_RANK numbers salaries within each department; ties get the same rank and no rank is skipped, so 'top 2' means the two highest *distinct* salaries. HR has only one employee, so it returns one row.",
            "takeaway": "Always ask: 'what should happen with ties?' Then pick ROW_NUMBER, RANK or DENSE_RANK on purpose.",
        },
        "1.2": {
            "title": "Second-highest salary in the company (one value)",
            "hints": ["The second highest is the highest salary that is lower than the maximum.",
                      "A subquery gives you MAX(salary); filter salaries below it, then take MAX again."],
            "solution": "SELECT MAX(salary) AS second_highest FROM emp WHERE salary < (SELECT MAX(salary) FROM emp)",
            "explain": "Excluding the top value and taking the max of what's left handles ties at the top correctly. The DENSE_RANK version (rank = 2) generalises to the Nth highest.",
            "takeaway": "Mention what happens if there's no second value: MAX over no rows returns NULL, which is usually what you want.",
        },
        "1.3": {
            "title": "Employees earning more than their manager: employee, salary, manager",
            "hints": ["The manager is also a row in emp: join the table to itself.",
                      "Alias it twice (e for employee, m for manager) and join e.manager_id = m.id."],
            "solution": """SELECT e.name AS employee, e.salary, m.name AS manager
FROM emp e JOIN emp m ON e.manager_id = m.id
WHERE e.salary > m.salary""",
            "explain": "A self-join pairs each employee with their manager's row; the WHERE keeps pairs where the employee earns more. John (260k) beats Asha (250k); Karan (160k) beats Priya (150k).",
            "takeaway": "Self-joins model hierarchies one level deep. For many levels, use a recursive CTE.",
        },
        "1.4": {
            "title": "Find duplicate order_ids: order_id, n",
            "hints": ["Group by the key and count.", "Filter groups (not rows) with HAVING."],
            "solution": "SELECT order_id, COUNT(*) AS n FROM orders GROUP BY order_id HAVING COUNT(*) > 1",
            "explain": "GROUP BY collapses rows per order_id; HAVING filters after aggregation, so only keys appearing more than once remain.",
            "takeaway": "In pipelines, run this as a uniqueness test on every load of a table with a business key.",
        },
        "1.5": {
            "title": "Deduplicate: one row per order_id (all order columns)",
            "hints": ["Number the rows within each order_id with ROW_NUMBER().",
                      "Keep row number 1. DuckDB and Databricks support QUALIFY to filter on a window function directly."],
            "solution": """SELECT * FROM orders
QUALIFY ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY order_date DESC) = 1""",
            "explain": "ROW_NUMBER gives exactly one row number 1 per key. The ORDER BY decides which duplicate survives (here the latest). SELECT DISTINCT only works when duplicates are identical in every column.",
            "takeaway": "Always use a deterministic ORDER BY (e.g. latest updated_at, then a tiebreaker) so reruns keep the same row.",
        },
        "1.6": {
            "title": "Orphan orders: orders whose customer doesn't exist (all order columns)",
            "hints": ["This is an anti join: rows in A with no match in B.",
                      "LEFT JOIN customers, then keep rows where the customer side IS NULL (or use NOT EXISTS)."],
            "solution": """SELECT o.* FROM orders o
LEFT JOIN customers c ON o.customer_id = c.customer_id
WHERE c.customer_id IS NULL""",
            "explain": "The left join keeps every order; orders without a matching customer get NULLs on the customer side, and the WHERE keeps only those. Order 105 references customer 9.",
            "takeaway": "Orphans are a referential-integrity check. In a lakehouse there are no enforced foreign keys, so you test for them.",
        },
        "1.7": {
            "title": "Customers who never ordered (customer_id, name)",
            "hints": ["The mirror image of 1.6.", "Try NOT EXISTS with a correlated subquery."],
            "solution": """SELECT * FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id)""",
            "explain": "NOT EXISTS is true when the subquery finds no order for that customer. Umbrella (4) never ordered.",
            "takeaway": "Prefer NOT EXISTS over NOT IN: NOT IN returns nothing if the subquery contains a NULL.",
        },
        "1.8": {
            "title": "Running total over deduplicated orders: order_id, amount, running_total, diff_prev (order by date, id)",
            "ordered": True,
            "hints": ["Deduplicate first (SELECT DISTINCT * FROM orders works here because duplicates are identical).",
                      "SUM(amount) OVER (ORDER BY order_date, order_id ROWS UNBOUNDED PRECEDING) is a running total.",
                      "LAG(amount) OVER (ORDER BY …) gives the previous row's amount; subtract it. Add ORDER BY order_date, order_id at the end."],
            "solution": """SELECT order_id, amount,
       SUM(amount) OVER (ORDER BY order_date, order_id ROWS UNBOUNDED PRECEDING) AS running_total,
       amount - LAG(amount) OVER (ORDER BY order_date, order_id) AS diff_prev
FROM (SELECT DISTINCT * FROM orders)
ORDER BY order_date, order_id""",
            "explain": "Window functions compute over an ordered frame without collapsing rows. Deduplicating first stops the duplicate 500 from inflating the running total. The first row's diff_prev is NULL (no previous row).",
            "takeaway": "Say why ROWS UNBOUNDED PRECEDING: the default RANGE frame treats rows with equal ORDER BY values as one group.",
        },
        "1.9": {
            "title": "Fix the fan-out: correct revenue per customer name (name, revenue)",
            "hints": ["A plain join + SUM counts the duplicate order 101 twice (Acme shows 1,300).",
                      "Deduplicate orders before joining, then aggregate."],
            "solution": """SELECT c.name, SUM(o.amount) AS revenue
FROM customers c
JOIN (SELECT DISTINCT * FROM orders) o USING (customer_id)
GROUP BY c.name""",
            "explain": "Joining multiplies rows when keys repeat; aggregating afterwards sums the copies. Removing duplicates (or aggregating each side to the join grain first) gives Acme 800, Globex 120, Initech 80.",
            "takeaway": "Before any join, know the grain (one row per what?) of both sides. Reconcile totals before and after joins.",
        },
        "1.10": {
            "title": "Gaps & islands: users with 4+ consecutive weeks (user_id, run_start, weeks)",
            "hints": ["Consecutive weeks are 7 days apart. Number each user's weeks with ROW_NUMBER.",
                      "week_start minus (7 × row_number) days is constant within a consecutive run: use it as a group key.",
                      "Group by user and that key; keep groups with COUNT(*) >= 4."],
            "solution": """WITH g AS (
  SELECT user_id, week_start,
         week_start - INTERVAL (7 * ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY week_start)) DAY AS grp
  FROM weekly)
SELECT user_id, MIN(week_start) AS run_start, COUNT(*) AS weeks
FROM g GROUP BY user_id, grp HAVING COUNT(*) >= 4""",
            "explain": "Within a streak, the date and the row number grow together, so their difference stays constant; a gap changes it. u1 has 4 consecutive weeks; u2 has a gap after the first week.",
            "takeaway": "The 'date minus row_number' trick solves streaks, sessions and consecutive-login questions.",
        },
        "1.11": {
            "title": "Challenge: Nth highest salary per department, for N = 2 (dept, name, salary)",
            "hints": ["Same as 1.1, but keep exactly rank N.", "With DENSE_RANK, Ravi and Meera (180k) share rank 3 in Eng."],
            "solution": """SELECT dept, name, salary FROM (
  SELECT dept, name, salary, DENSE_RANK() OVER (PARTITION BY dept ORDER BY salary DESC) AS rnk FROM emp)
WHERE rnk = 2""",
            "explain": "Rank 2 in Eng is Asha (250k), in Sales Priya (150k). HR has no second salary, so it's absent. To make N a parameter, use a prepared statement or a variable (e.g. `SET VARIABLE n = 2` and `getvariable('n')` in DuckDB).",
            "takeaway": "Clarify 'Nth highest salary' vs 'Nth highest-paid person': it changes DENSE_RANK vs ROW_NUMBER.",
        },
        "1.12": {
            "title": "Challenge: days since the customer's previous order (customer_id, order_id, order_date, days_since_prev)",
            "hints": ["Deduplicate orders first.", "LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date)",
                      "Subtracting two DATEs in DuckDB gives the number of days."],
            "solution": """SELECT customer_id, order_id, order_date,
       order_date - LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS days_since_prev
FROM (SELECT DISTINCT * FROM orders)""",
            "explain": "LAG looks one row back within each customer's ordered orders. Customer 1's second order is 2 days after the first; first orders have NULL.",
            "takeaway": "In Spark SQL use datediff(order_date, lag(...)); date arithmetic differs between engines, so say which one you're using.",
        },
        "1.13": {
            "title": "Challenge: departments with average salary above the company average (dept, avg_salary)",
            "hints": ["Compute the company average in a subquery.", "GROUP BY dept with HAVING AVG(salary) > (subquery)."],
            "solution": """SELECT dept, AVG(salary) AS avg_salary FROM emp
GROUP BY dept HAVING AVG(salary) > (SELECT AVG(salary) FROM emp)""",
            "explain": "The company average is 173,750; only Eng (217,500) is above it.",
            "takeaway": "Average of averages ≠ overall average when groups differ in size; be explicit about which one the business wants.",
        },
        "1.15": {
            "title": "The NOT IN trap: customers who never ordered (name)",
            "prompt": "Tables `customers_np` (Asha, Ravi, Meera) and `orders_np` (order 101 → customer 1, order 102 → customer **NULL**). First run `SELECT name FROM customers_np WHERE id NOT IN (SELECT customer_id FROM orders_np)` in a free `%%sql` cell and see what comes back. Then write a query that returns the right answer.",
            "hints": ["`id NOT IN (1, NULL)` means `id <> 1 AND id <> NULL`. What is `2 <> NULL`?",
                      "Use NOT EXISTS with a correlated subquery, or filter NULLs out of the subquery."],
            "solution": """SELECT name FROM customers_np c
WHERE NOT EXISTS (SELECT 1 FROM orders_np o WHERE o.customer_id = c.id)""",
            "explain": "Comparing with NULL gives UNKNOWN, not TRUE, so with one NULL in the list `NOT IN` filters out every row and returns nothing, with no error. NOT EXISTS only looks for matching rows, so the NULL order simply matches nobody. Ravi and Meera never ordered.",
            "takeaway": "A real interview question. Default to NOT EXISTS (or a left anti join) for 'not in the other table'.",
        },
        "1.16": {
            "title": "Review AI-generated SQL: fix revenue per customer (name, revenue)",
            "prompt": "An AI assistant wrote this for 'revenue per customer':\n\n```sql\nSELECT c.name, SUM(DISTINCT s.amount) AS revenue\nFROM sales s JOIN customer_addresses c USING (customer_id)\nGROUP BY c.name\n```\n\nIt 'fixed' duplicate rows with `SUM(DISTINCT …)`. Run it, explain what's wrong, and write a correct query. (Acme has two addresses and two separate orders of 100.)",
            "hints": ["Why were there duplicates in the first place? Look at customer_addresses.",
                      "SUM(DISTINCT) removes duplicate *values*: two genuine orders of 100 become one.",
                      "Aggregate sales per customer first, then join to one row per customer."],
            "solution": """WITH s AS (SELECT customer_id, SUM(amount) AS revenue FROM sales GROUP BY customer_id)
SELECT c.name, s.revenue
FROM s JOIN (SELECT DISTINCT customer_id, name FROM customer_addresses) c USING (customer_id)""",
            "explain": "The join fans out because Acme has two address rows, so a plain SUM gives 400. SUM(DISTINCT) hides that by de-duplicating amounts, which wrongly merges two different 100 orders into 100. The fix is at the grain: aggregate sales to one row per customer, and join to one row per customer. Acme 200, Globex 50.",
            "takeaway": "'Fix the join, not the result.' In AI-era interviews you're asked to review generated SQL; DISTINCT added to hide duplicates is the classic smell.",
        },
        "1.17": {
            "title": "Latest record per customer with ties and NULLs (customer_id, record_id, city)",
            "prompt": "Table `customer_updates`. Rules: the latest `updated_at` wins; if two records share the timestamp, the higher `record_id` wins; a NULL `updated_at` counts as the oldest. Return exactly one row per customer.",
            "hints": ["ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY …) = 1",
                      "Order by updated_at DESC NULLS LAST, then record_id DESC as the tie-breaker."],
            "solution": """SELECT customer_id, record_id, city FROM customer_updates
QUALIFY ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY updated_at DESC NULLS LAST, record_id DESC) = 1""",
            "explain": "ROW_NUMBER guarantees exactly one row per customer. The explicit tie-breaker (record_id) makes the choice deterministic for 102 (Delhi and Chennai share 12 Dec → record 4, Chennai), and NULLS LAST makes Kochi's unknown date lose to Goa. A MAX(updated_at) join-back would return both 102 rows.",
            "takeaway": "Interviewers follow up with: ties? NULLs? MAX + join instead? Keep all tied rows? (Then DENSE_RANK or RANK = 1.)",
        },
        "1.14": {
            "title": "Challenge: every employee with their manager's name, NULL if none (employee, manager)",
            "hints": ["Same self-join as 1.3, but don't lose employees without a manager.", "Use a LEFT JOIN."],
            "solution": """SELECT e.name AS employee, m.name AS manager
FROM emp e LEFT JOIN emp m ON e.manager_id = m.id""",
            "explain": "A left join keeps all 8 employees; Asha, Priya and Dev have no manager, so manager is NULL.",
            "takeaway": "Inner vs left join is the most common source of 'missing rows' bugs; state which rows must survive.",
        },
    },
}

# =============================================================================
# 02 · Idempotency
# =============================================================================
_D02_SETUP = """
CREATE OR REPLACE TABLE source_orders AS
SELECT i::INT AS order_id, DATE '2026-01-14' + (i % 2)::INT AS order_date, 100.0 AS amount
FROM range(1, 11) t(i);
CREATE OR REPLACE TABLE fact_orders (order_id INT, order_date DATE, amount DOUBLE);
"""
# fact_orders after day 14 loaded fine and day 15 crashed after 4 of 5 rows
_D02_CRASHED = """
DELETE FROM fact_orders;
INSERT INTO fact_orders SELECT * FROM source_orders WHERE order_date = DATE '2026-01-14';
INSERT INTO fact_orders SELECT * FROM source_orders WHERE order_date = DATE '2026-01-15' AND order_id IN (1, 3, 5, 7);
"""
# ... and after someone re-ran the append job (duplicates, revenue 1,400)
_D02_DUPED = _D02_CRASHED + """
INSERT INTO fact_orders SELECT * FROM source_orders WHERE order_date = DATE '2026-01-15';
"""

# Incremental load with a watermark and control table (a real interview question, RQ-007)
_D02_INCR = """
CREATE OR REPLACE TABLE source_customers AS SELECT * FROM (VALUES
  (1, 'Asha',  'Pune',   TIMESTAMP '2026-01-05 08:00', FALSE),
  (2, 'Ravi',  'Noida',  TIMESTAMP '2026-01-10 10:00', FALSE),
  (3, 'Meera', 'Mumbai', TIMESTAMP '2026-01-11 09:00', TRUE),
  (4, 'Karan', 'Patna',  TIMESTAMP '2026-01-11 12:00', FALSE),
  (5, 'Neha',  'Gaya',   TIMESTAMP '2026-01-09 20:00', FALSE)
) t(id, name, city, last_updated, is_deleted);
CREATE OR REPLACE TABLE dim_customers (id INT, name TEXT, city TEXT, is_deleted BOOLEAN, last_updated TIMESTAMP);
INSERT INTO dim_customers VALUES
  (1, 'Asha',  'Pune',   FALSE, TIMESTAMP '2026-01-05 08:00'),
  (2, 'Ravi',  'Delhi',  FALSE, TIMESTAMP '2026-01-06 09:00'),
  (3, 'Meera', 'Mumbai', FALSE, TIMESTAMP '2026-01-08 11:00');
CREATE OR REPLACE TABLE etl_control (table_name TEXT, watermark TIMESTAMP);
INSERT INTO etl_control VALUES ('customers', TIMESTAMP '2026-01-10 00:00');
"""

D02 = {
    "title": "Idempotency",
    "setup": _D02_SETUP + _D02_INCR,
    "tasks": {
        "2.1": {
            "title": "Load day 2026-01-15 idempotently with MERGE (graded after running it twice)",
            "kind": "state", "setup": _D02_CRASHED, "repeat": 2,
            "verify": "SELECT COUNT(*) AS n_rows, COUNT(DISTINCT order_id) AS n_keys, SUM(amount) AS revenue FROM fact_orders",
            "hints": ["MERGE INTO fact_orders t USING (SELECT … FROM source_orders WHERE order_date = DATE '2026-01-15') s ON t.order_id = s.order_id",
                      "WHEN MATCHED THEN UPDATE SET … ; WHEN NOT MATCHED THEN INSERT VALUES (…)"],
            "solution": """MERGE INTO fact_orders t
USING (SELECT * FROM source_orders WHERE order_date = DATE '2026-01-15') s
ON t.order_id = s.order_id
WHEN MATCHED THEN UPDATE SET amount = s.amount, order_date = s.order_date
WHEN NOT MATCHED THEN INSERT VALUES (s.order_id, s.order_date, s.amount)""",
            "explain": "The 4 rows left by the crash match and are updated in place; the missing row is inserted. Running it again matches all 5 and changes nothing: 10 rows, 10 keys, revenue 1,000.",
            "takeaway": "MERGE on a business key is idempotent. In Databricks: MERGE INTO on a Delta table.",
        },
        "2.2": {
            "title": "Same result with delete-then-insert of the day in one transaction (the replaceWhere pattern)",
            "kind": "state", "setup": _D02_CRASHED, "repeat": 2,
            "verify": "SELECT COUNT(*) AS n_rows, COUNT(DISTINCT order_id) AS n_keys, SUM(amount) AS revenue FROM fact_orders",
            "hints": ["Wrap two statements in BEGIN; … COMMIT; so they succeed or fail together.",
                      "DELETE the day's rows, then INSERT them again from source_orders."],
            "solution": """BEGIN;
DELETE FROM fact_orders WHERE order_date = DATE '2026-01-15';
INSERT INTO fact_orders SELECT * FROM source_orders WHERE order_date = DATE '2026-01-15';
COMMIT;""",
            "explain": "Replacing the whole slice removes the partial rows from the failed run, and the transaction makes the swap atomic. Rerunning it replaces the same slice with the same data.",
            "takeaway": "Databricks equivalent: df.write.mode('overwrite').option('replaceWhere', \"order_date = '2026-01-15'\"), one atomic Delta commit.",
        },
        "2.3": {
            "title": "Detect the bug: duplicated order_ids in the fact table after the bad rerun (order_id, n)",
            "setup": _D02_DUPED,
            "hints": ["The same uniqueness test as drill 1.4, on fact_orders."],
            "solution": "SELECT order_id, COUNT(*) AS n FROM fact_orders GROUP BY order_id HAVING COUNT(*) > 1",
            "explain": "Orders 1, 3, 5 and 7 appear twice: the 4 rows written before the crash plus the full rerun.",
            "takeaway": "A uniqueness test after every load would have failed the pipeline before finance saw +40%.",
        },
        "2.5": {
            "title": "Incremental load: watermark + 1-day lookback + MERGE + soft deletes + control table (graded after 2 runs)",
            "kind": "state", "setup": _D02_INCR, "repeat": 2,
            "prompt": "Last successful load: watermark **2026-01-10 00:00** in `etl_control`. Since then in `source_customers`: Ravi moved (Noida), Meera was **deleted** in the source (`is_deleted`), Karan is new, and Neha's row arrived **late** with a timestamp *before* the watermark (2026-01-09 20:00). Write one transaction that (1) reads changed rows with a **1-day lookback** before the watermark, (2) MERGEs them into `dim_customers` (insert new, update changed, keep deletes as soft deletes), and (3) only then moves the watermark to the newest `last_updated` loaded.",
            "verify": """SELECT CAST(id AS TEXT) AS k, name, city, CAST(is_deleted AS TEXT) AS deleted FROM dim_customers
UNION ALL
SELECT 'watermark', NULL, CAST(watermark AS TEXT), NULL FROM etl_control
ORDER BY k""",
            "hints": ["Filter: last_updated > (SELECT watermark FROM etl_control WHERE table_name = 'customers') - INTERVAL 1 DAY",
                      "MERGE INTO dim_customers t USING (…) s ON t.id = s.id WHEN MATCHED THEN UPDATE SET … WHEN NOT MATCHED THEN INSERT VALUES (…)",
                      "Wrap MERGE + UPDATE etl_control in BEGIN; … COMMIT; so the watermark never moves unless the load committed."],
            "solution": """BEGIN;
MERGE INTO dim_customers t
USING (SELECT * FROM source_customers
       WHERE last_updated > (SELECT watermark FROM etl_control WHERE table_name = 'customers') - INTERVAL 1 DAY) s
ON t.id = s.id
WHEN MATCHED THEN UPDATE SET name = s.name, city = s.city, is_deleted = s.is_deleted, last_updated = s.last_updated
WHEN NOT MATCHED THEN INSERT VALUES (s.id, s.name, s.city, s.is_deleted, s.last_updated);
UPDATE etl_control SET watermark = (SELECT MAX(last_updated) FROM dim_customers) WHERE table_name = 'customers';
COMMIT;""",
            "explain": "Without the lookback, Neha (late, stamped 2026-01-09 20:00) would be missed forever. The MERGE makes reruns safe: the second run re-reads the last day and changes nothing. Meera stays in the table flagged is_deleted = true, so reports can exclude her and history is kept. Moving the watermark in the same transaction, after the MERGE, means a failed load never advances it. Result: 5 customers, watermark 2026-01-11 12:00.",
            "takeaway": "Interview answer in one breath: reliable change column → watermark in a control table → lookback for late rows → MERGE (idempotent) → handle deletes → advance the watermark only after success → monitor inserted/updated counts. Small tables? Just full-load them.",
        },
        "2.4": {
            "title": "Reconcile with the source: days whose totals differ (order_date, source_total, fact_total, diff)",
            "setup": _D02_DUPED,
            "hints": ["Aggregate each table by order_date separately, then join the two aggregates.",
                      "Keep only days where the totals differ; diff = fact_total - source_total."],
            "solution": """WITH s AS (SELECT order_date, SUM(amount) AS source_total FROM source_orders GROUP BY 1),
     f AS (SELECT order_date, SUM(amount) AS fact_total FROM fact_orders GROUP BY 1)
SELECT s.order_date, s.source_total, f.fact_total, f.fact_total - s.source_total AS diff
FROM s JOIN f USING (order_date)
WHERE f.fact_total <> s.source_total""",
            "explain": "Aggregating before joining avoids fan-out. Day 2026-01-15 shows 500 in the source vs 900 in the fact table: +400 (+40% overall).",
            "takeaway": "Reconciliation compares against an independent source of truth; your own tests can't catch everything.",
        },
    },
}

# =============================================================================
# 03 · SCD Type 2
# =============================================================================
_D03_SETUP = """
CREATE OR REPLACE TABLE dim_customer (
  sk INT, customer_id INT, name TEXT, city TEXT,
  valid_from DATE, valid_to DATE, is_current BOOLEAN, row_hash TEXT);
INSERT INTO dim_customer
SELECT sk, customer_id, name, city, valid_from, valid_to, is_current, md5(concat_ws('|', name, city))
FROM (VALUES
  (1, 1, 'Amit', 'Pune',      DATE '2026-01-01', DATE '2026-01-31', FALSE),
  (2, 2, 'Sara', 'Delhi',     DATE '2026-01-01', DATE '2026-02-28', FALSE),
  (3, 1, 'Amit', 'Bengaluru', DATE '2026-02-01', DATE '9999-12-31', TRUE),
  (4, 3, 'Ravi', 'Patna',     DATE '2026-02-01', DATE '9999-12-31', TRUE),
  (5, 2, 'Sara', 'Mumbai',    DATE '2026-03-01', DATE '9999-12-31', TRUE)
) t(sk, customer_id, name, city, valid_from, valid_to, is_current);

CREATE OR REPLACE TABLE fact_sales AS SELECT * FROM (VALUES
  (1, DATE '2026-01-20', 100), (1, DATE '2026-02-15', 200), (2, DATE '2026-03-10', 50)
) t(customer_id, sale_date, amount);

-- the April batch: Amit and Sara unchanged, Ravi moved to Gaya
CREATE OR REPLACE TABLE stg AS SELECT * FROM (VALUES
  (1, 'Amit', 'Bengaluru'), (2, 'Sara', 'Mumbai'), (3, 'Ravi', 'Gaya')
) t(customer_id, name, city);
CREATE OR REPLACE SEQUENCE sk_seq START 6;
"""
_D03_STEP1_DONE = _D03_SETUP + """
UPDATE dim_customer SET valid_to = DATE '2026-03-31', is_current = FALSE WHERE sk = 4;
"""

D03 = {
    "title": "SCD Type 2",
    "setup": _D03_SETUP,
    "tasks": {
        "3.1": {
            "title": "Point-in-time join: each sale with the city at the time of sale (sale_date, customer_id, city, amount)",
            "hints": ["Join fact_sales to dim_customer on customer_id …",
                      "… AND sale_date BETWEEN valid_from AND valid_to."],
            "solution": """SELECT f.sale_date, f.customer_id, d.city, f.amount
FROM fact_sales f JOIN dim_customer d
  ON f.customer_id = d.customer_id
 AND f.sale_date BETWEEN d.valid_from AND d.valid_to""",
            "explain": "The date-range condition picks the one version valid on the sale date: January's sale is Pune, February's Bengaluru, Sara's March sale Mumbai.",
            "takeaway": "This join is *why* SCD2 exists. With Type 1 every sale would show today's city.",
        },
        "3.2": {
            "title": "Current snapshot (what a Type 1 table would show): customer_id, name, city",
            "hints": ["Filter on the current flag."],
            "solution": "SELECT customer_id, name, city FROM dim_customer WHERE is_current",
            "explain": "Exactly one current row per customer. Many teams expose this as a view for users who only need 'now'.",
            "takeaway": "Test the invariant: COUNT(*) WHERE is_current per customer_id must be 1.",
        },
        "3.3": {
            "title": "As-of query: where did each customer live on 2026-02-15? (customer_id, city)",
            "hints": ["Same range condition as 3.1, with a fixed date."],
            "solution": """SELECT customer_id, city FROM dim_customer
WHERE DATE '2026-02-15' BETWEEN valid_from AND valid_to""",
            "explain": "Amit was in Bengaluru, Sara still in Delhi (she moved on 1 March), Ravi in Patna.",
            "takeaway": "Half-open ranges (valid_from <= d < valid_to) avoid off-by-one issues; here valid_to is inclusive, so the next version starts the day after.",
        },
        "3.4": {
            "title": "Load step 1: close current rows whose name or city changed in stg (load date 2026-04-01)",
            "kind": "state", "repeat": 2,
            "setup": _D03_SETUP,
            "verify": "SELECT sk, customer_id, city, valid_to, is_current FROM dim_customer ORDER BY sk",
            "hints": ["UPDATE dim_customer d SET valid_to = …, is_current = FALSE FROM stg s WHERE …",
                      "Only current rows (d.is_current) for the same customer whose hash differs: d.row_hash <> md5(concat_ws('|', s.name, s.city)).",
                      "valid_to = the day before the load date: DATE '2026-04-01' - 1."],
            "solution": """UPDATE dim_customer d
SET valid_to = DATE '2026-04-01' - 1, is_current = FALSE
FROM stg s
WHERE d.customer_id = s.customer_id
  AND d.is_current
  AND d.row_hash <> md5(concat_ws('|', s.name, s.city))""",
            "explain": "Only Ravi's current row (sk 4) changes: valid_to becomes 2026-03-31 and it stops being current. Comparing a hash avoids comparing every column. Running it again changes nothing, because the row is no longer current.",
            "takeaway": "Close and insert must be one transaction (or one MERGE in Delta), or a crash in between leaves a customer with no current row.",
        },
        "3.5": {
            "title": "Load step 2: insert new current versions (graded after running twice)",
            "kind": "state", "repeat": 2,
            "setup": _D03_STEP1_DONE,
            "verify": "SELECT customer_id, name, city, valid_from, valid_to, is_current FROM dim_customer ORDER BY customer_id, valid_from",
            "hints": ["Insert from stg every customer that has *no current row* any more (NOT EXISTS …).",
                      "New row: nextval('sk_seq'), the stg values, valid_from DATE '2026-04-01', valid_to DATE '9999-12-31', TRUE, and its md5 hash."],
            "solution": """INSERT INTO dim_customer
SELECT nextval('sk_seq'), s.customer_id, s.name, s.city, DATE '2026-04-01', DATE '9999-12-31', TRUE,
       md5(concat_ws('|', s.name, s.city))
FROM stg s
WHERE NOT EXISTS (SELECT 1 FROM dim_customer d WHERE d.customer_id = s.customer_id AND d.is_current)""",
            "explain": "After step 1, Ravi has no current row, so only he gets a new version (Gaya, from 2026-04-01). The NOT EXISTS makes the second run insert nothing: idempotent.",
            "takeaway": "Lakeflow does all of this with AUTO CDC (apply_changes) and stored_as_scd_type=2; know the manual version to explain it.",
        },
    },
}

# =============================================================================
# 04 · Late-arriving data
# =============================================================================
_D04_SETUP = """
CREATE OR REPLACE TABLE events AS SELECT * FROM (VALUES
  (1, DATE '2026-01-05', DATE '2026-01-05', 10),
  (2, DATE '2026-01-05', DATE '2026-01-05', 20),
  (3, DATE '2026-01-06', DATE '2026-01-06', 30),
  (4, DATE '2026-01-05', DATE '2026-01-06', 40),
  (5, DATE '2026-01-07', DATE '2026-01-07', 50),
  (4, DATE '2026-01-05', DATE '2026-01-07', 40)
) t(event_id, event_date, arrived_date, amount);
CREATE OR REPLACE TABLE daily_totals (event_date DATE PRIMARY KEY, total INT);
"""
# what a naive "newest day only" job left behind on 6 Jan
_D04_STALE = """
DELETE FROM daily_totals;
INSERT INTO daily_totals VALUES (DATE '2026-01-05', 30), (DATE '2026-01-06', 30);
"""

D04 = {
    "title": "Late-arriving data",
    "setup": _D04_SETUP,
    "tasks": {
        "4.1": {
            "title": "True daily totals, deduplicated by event_id (event_date, total)",
            "hints": ["Event 4 arrived twice. Deduplicate before summing.",
                      "SELECT DISTINCT event_id, event_date, amount (not arrived_date, which differs between copies)."],
            "solution": """SELECT event_date, SUM(amount) AS total
FROM (SELECT DISTINCT event_id, event_date, amount FROM events)
GROUP BY event_date""",
            "explain": "Monday is 10 + 20 + 40 = 70 (the late event counted once), Tuesday 30, Wednesday 50.",
            "takeaway": "Dedupe on the event's identity, not on the whole row: arrival metadata makes copies look different.",
        },
        "4.2": {
            "title": "How late is late? Events whose first arrival was after their event date (event_id, days_late)",
            "hints": ["Group by event_id and event_date; MIN(arrived_date) is the first arrival.",
                      "days_late = MIN(arrived_date) - event_date; keep > 0."],
            "solution": """SELECT event_id, MIN(arrived_date) - event_date AS days_late
FROM events GROUP BY event_id, event_date
HAVING MIN(arrived_date) - event_date > 0""",
            "explain": "Only event 4 was late, by 1 day. On real data, compute a high percentile of lateness to choose the lookback window.",
            "takeaway": "Choose the lookback (or the streaming watermark) from measured lateness, not a guess.",
        },
        "4.3": {
            "title": "Repair recent history: upsert the last 2 days before 2026-01-07 into daily_totals (graded after 2 runs)",
            "kind": "state", "repeat": 2, "setup": _D04_STALE,
            "verify": "SELECT event_date, total FROM daily_totals ORDER BY event_date",
            "hints": ["Recompute totals for event_date BETWEEN DATE '2026-01-07' - 2 AND DATE '2026-01-07' from deduplicated events.",
                      "INSERT OR REPLACE INTO daily_totals SELECT … replaces rows with the same primary key (or DELETE that range, then INSERT)."],
            "solution": """INSERT OR REPLACE INTO daily_totals
SELECT event_date, SUM(amount)
FROM (SELECT DISTINCT event_id, event_date, amount FROM events)
WHERE event_date BETWEEN DATE '2026-01-07' - 2 AND DATE '2026-01-07'
GROUP BY event_date""",
            "explain": "The stale Monday total (30) is replaced by 70, Tuesday stays 30, Wednesday is added as 50. Because it's an upsert of a recomputed range, rerunning it gives the same table.",
            "takeaway": "Lookback + idempotent upsert = late data handled. Streaming equivalent: watermark + windowed aggregation.",
        },
        "4.4": {
            "title": "Bitemporal: what did we know about Monday (01-05) as of each day? (as_of, monday_total)",
            "ordered": True,
            "hints": ["Use each event's *first* arrival date (MIN(arrived_date) per event).",
                      "Build the list of as_of dates with VALUES, join events that had arrived by then, and sum Monday's amounts.",
                      "Order by as_of."],
            "solution": """WITH e AS (
  SELECT event_id, event_date, amount, MIN(arrived_date) AS first_arrived
  FROM events GROUP BY event_id, event_date, amount)
SELECT a.as_of, SUM(e.amount) AS monday_total
FROM (VALUES (DATE '2026-01-05'), (DATE '2026-01-06'), (DATE '2026-01-07')) a(as_of)
JOIN e ON e.first_arrived <= a.as_of AND e.event_date = DATE '2026-01-05'
GROUP BY a.as_of
ORDER BY a.as_of""",
            "explain": "On Monday we knew 30; from Tuesday on, 70. Keeping both event time and arrival time lets you answer 'what did we report back then?', which auditors and finance ask.",
            "takeaway": "Bitemporal = valid time (when it happened) + transaction time (when we learned it). Delta time travel gives you the second for free.",
        },
    },
}

# =============================================================================
# 05 · Data quality
# =============================================================================
_D05_SETUP = """
CREATE OR REPLACE TABLE silver_orders AS SELECT * FROM (VALUES
  (1, 10,   DATE '2026-01-05', 120.0, 'Pune'),
  (2, 11,   DATE '2026-01-05',  80.0, 'Delhi'),
  (2, 11,   DATE '2026-01-05',  80.0, 'Delhi'),
  (3, NULL, DATE '2026-01-06',  45.0, 'Pune'),
  (4, 12,   DATE '2026-01-06',  -5.0, 'Mumbai'),
  (5, 99,   DATE '2026-01-06', 300.0, 'Patna')
) t(order_id, customer_id, order_date, amount, city);
CREATE OR REPLACE TABLE dim_customer AS SELECT * FROM (VALUES (10),(11),(12)) t(customer_id);
CREATE OR REPLACE TABLE source_totals AS SELECT 5 AS row_count, 540.0 AS amount_sum;
CREATE OR REPLACE TABLE volume_history AS SELECT * FROM (VALUES (6),(7),(6),(5),(7)) t(daily_rows);
"""

D05 = {
    "title": "Data quality",
    "setup": _D05_SETUP,
    "tasks": {
        "5.1": {
            "title": "Uniqueness rule: number of extra rows for order_id (one value: failing)",
            "hints": ["COUNT(*) minus COUNT(DISTINCT order_id)."],
            "solution": "SELECT COUNT(*) - COUNT(DISTINCT order_id) AS failing FROM silver_orders",
            "explain": "6 rows but 5 distinct keys: 1 failing row. A rule returns the number of failing rows; 0 means pass.",
            "takeaway": "Express every rule as 'count of failing rows' so one framework can run, store and alert on all of them.",
        },
        "5.2": {
            "title": "Quarantine list: rows that fail a row-level rule (order_id, failed_rule)",
            "hints": ["Three rules: customer_not_null (customer_id IS NULL), amount_positive (amount <= 0), fk_customer (customer not in dim_customer).",
                      "One SELECT per rule with a literal rule name, combined with UNION ALL.",
                      "For fk_customer, ignore NULL customers (they're caught by the first rule)."],
            "solution": """SELECT order_id, 'customer_not_null' AS failed_rule FROM silver_orders WHERE customer_id IS NULL
UNION ALL
SELECT order_id, 'amount_positive' FROM silver_orders WHERE amount <= 0
UNION ALL
SELECT order_id, 'fk_customer' FROM silver_orders o
WHERE customer_id IS NOT NULL
  AND NOT EXISTS (SELECT 1 FROM dim_customer d WHERE d.customer_id = o.customer_id)""",
            "explain": "Order 3 has no customer, order 4 a negative amount, order 5 an unknown customer (99). Recording *which* rule failed makes the quarantine table actionable.",
            "takeaway": "Lakeflow expectations do this declaratively: expect (warn), expect_or_drop (drop), expect_or_fail (stop).",
        },
        "5.3": {
            "title": "YOUR TURN rule: accepted values for city (Pune, Delhi, Mumbai): number of failing rows",
            "hints": ["COUNT(*) WHERE city NOT IN (…)", "Think about NULL cities: should they fail? (None here.)"],
            "solution": "SELECT COUNT(*) AS failing FROM silver_orders WHERE city NOT IN ('Pune', 'Delhi', 'Mumbai')",
            "explain": "Patna isn't in the accepted list: 1 failing row. NULL city would *not* be caught by NOT IN (it evaluates to NULL), so add OR city IS NULL if NULL must fail.",
            "takeaway": "Accepted-values lists live in config or a reference table, not hard-coded in many queries.",
        },
        "5.4": {
            "title": "YOUR TURN rule: null rate of customer_id in %, 1 decimal, and whether it's under 5% (null_pct, passes)",
            "hints": ["COUNT(*) FILTER (WHERE customer_id IS NULL) * 100.0 / COUNT(*)", "ROUND(…, 1); passes = null_pct < 5."],
            "solution": """SELECT ROUND(COUNT(*) FILTER (WHERE customer_id IS NULL) * 100.0 / COUNT(*), 1) AS null_pct,
       COUNT(*) FILTER (WHERE customer_id IS NULL) * 100.0 / COUNT(*) < 5 AS passes
FROM silver_orders""",
            "explain": "1 of 6 rows is NULL: 16.7%, so it fails a 5% threshold. Thresholds suit columns where a few NULLs are acceptable; keys need zero.",
            "takeaway": "Track null rates over time; a sudden jump (0% → 100%) usually means an upstream schema change.",
        },
        "5.5": {
            "title": "Volume check: today's rows vs mean ± 2 std dev of history (rows_today, lower, upper, in_band)",
            "hints": ["Today's rows: (SELECT COUNT(*) FROM silver_orders).",
                      "From volume_history: AVG(daily_rows) ± 2 * STDDEV(daily_rows); round lower/upper to 2 decimals."],
            "solution": """SELECT (SELECT COUNT(*) FROM silver_orders) AS rows_today,
       ROUND(AVG(daily_rows) - 2 * STDDEV(daily_rows), 2) AS lower,
       ROUND(AVG(daily_rows) + 2 * STDDEV(daily_rows), 2) AS upper,
       (SELECT COUNT(*) FROM silver_orders) BETWEEN AVG(daily_rows) - 2 * STDDEV(daily_rows)
                                                AND AVG(daily_rows) + 2 * STDDEV(daily_rows) AS in_band
FROM volume_history""",
            "explain": "History averages 6.2 rows with a standard deviation of about 0.84, so the band is 4.53 to 7.87; 6 rows today is inside it.",
            "takeaway": "Volume and freshness checks catch *missing* data, which row-level rules can't see.",
        },
        "5.6": {
            "title": "Reconcile with the source: source_rows, silver_keys, source_amount, silver_amount, amount_diff",
            "hints": ["source_totals has one row with the source system's numbers.",
                      "Silver keys: COUNT(DISTINCT order_id). Silver amount: SUM over deduplicated rows (SELECT DISTINCT *)."],
            "solution": """SELECT s.row_count AS source_rows,
       (SELECT COUNT(DISTINCT order_id) FROM silver_orders) AS silver_keys,
       s.amount_sum AS source_amount,
       (SELECT SUM(amount) FROM (SELECT DISTINCT * FROM silver_orders)) AS silver_amount,
       (SELECT SUM(amount) FROM (SELECT DISTINCT * FROM silver_orders)) - s.amount_sum AS amount_diff
FROM source_totals s""",
            "explain": "After removing the duplicate, Silver matches the source: 5 keys and 540 on both sides. Rules found 4 problem rows, yet totals reconcile: quality rules and reconciliation answer different questions.",
            "takeaway": "Tests check your rules; reconciliation checks the truth. A pipeline can pass every test and still be wrong.",
        },
    },
}

DRILLS = {"01": D01, "02": D02, "03": D03, "04": D04, "05": D05}
