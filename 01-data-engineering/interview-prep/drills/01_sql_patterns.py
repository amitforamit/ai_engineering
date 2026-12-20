"""Drill 1: the SQL patterns asked in almost every data engineering SQL round.

Run:  pip install duckdb   then   python 01_sql_patterns.py
Each exercise prints a model answer. Try writing your own query first
(set SHOW_ANSWERS = False), then compare.
"""
import duckdb

SHOW_ANSWERS = True
con = duckdb.connect()

con.execute("""
CREATE TABLE emp AS SELECT * FROM (VALUES
  (1,'Asha', 'Eng',   250000, NULL),
  (2,'Ravi', 'Eng',   180000, 1),
  (3,'Meera','Eng',   180000, 1),
  (4,'John', 'Eng',   260000, 1),
  (5,'Priya','Sales', 150000, NULL),
  (6,'Karan','Sales', 160000, 5),
  (7,'Neha', 'Sales', 120000, 5),
  (8,'Dev',  'HR',     90000, NULL)
) t(id, name, dept, salary, manager_id);

CREATE TABLE orders AS SELECT * FROM (VALUES
  (101, 1, DATE '2026-01-05', 500.0, 'critical'),
  (101, 1, DATE '2026-01-05', 500.0, 'critical'),   -- exact duplicate
  (102, 2, DATE '2026-01-06', 120.0, 'normal'),
  (103, 1, DATE '2026-01-07', 300.0, 'critical'),
  (104, 3, DATE '2026-01-09',  80.0, 'normal'),
  (105, 9, DATE '2026-01-10', 999.0, 'normal')       -- customer 9 doesn't exist
) t(order_id, customer_id, order_date, amount, priority);

CREATE TABLE customers AS SELECT * FROM (VALUES
  (1,'Acme'), (2,'Globex'), (3,'Initech'), (4,'Umbrella')
) t(customer_id, name);
""")

def ex(title, sql):
    print(f"\n=== {title}")
    if SHOW_ANSWERS:
        print(sql.strip())
        print(con.sql(sql))

ex("1. Top 2 salaries per department (ties share a rank)", """
WITH r AS (
  SELECT dept, name, salary,
         DENSE_RANK() OVER (PARTITION BY dept ORDER BY salary DESC) AS rnk
  FROM emp)
SELECT * FROM r WHERE rnk <= 2 ORDER BY dept, rnk
""")

ex("2. Second-highest salary overall", """
SELECT MAX(salary) AS second_highest
FROM emp WHERE salary < (SELECT MAX(salary) FROM emp)
""")

ex("3. Employees earning more than their manager (self-join)", """
SELECT e.name AS employee, e.salary, m.name AS manager, m.salary AS mgr_salary
FROM emp e JOIN emp m ON e.manager_id = m.id
WHERE e.salary > m.salary
""")

ex("4a. Find duplicates", """
SELECT order_id, COUNT(*) AS n FROM orders GROUP BY order_id HAVING COUNT(*) > 1
""")

ex("4b. Keep one row per key (dedupe)", """
SELECT * FROM orders
QUALIFY ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY order_date DESC) = 1
ORDER BY order_id
""")

ex("5. Anti join: orders with no matching customer (orphans)", """
SELECT o.* FROM orders o
LEFT JOIN customers c ON o.customer_id = c.customer_id
WHERE c.customer_id IS NULL
""")

ex("6. Customers who never ordered (NOT EXISTS)", """
SELECT * FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id)
""")

ex("7. Running total and previous-row difference", """
SELECT order_date, amount,
       SUM(amount) OVER (ORDER BY order_date, order_id
                         ROWS UNBOUNDED PRECEDING) AS running_total,
       amount - LAG(amount) OVER (ORDER BY order_date, order_id) AS diff_prev
FROM (SELECT DISTINCT * FROM orders) ORDER BY order_date
""")

ex("8. Fan-out trap: why totals inflate after a join", """
-- the duplicate order row doubles revenue for customer 1
SELECT c.name, SUM(o.amount) AS revenue_wrong
FROM customers c JOIN orders o USING (customer_id) GROUP BY c.name ORDER BY c.name
""")

# Gaps and islands: users with >= N consecutive qualifying weeks
con.execute("""
CREATE TABLE weekly AS SELECT * FROM (VALUES
  ('u1', DATE '2026-01-05'), ('u1', DATE '2026-01-12'), ('u1', DATE '2026-01-19'),
  ('u1', DATE '2026-01-26'), ('u2', DATE '2026-01-05'), ('u2', DATE '2026-01-19'),
  ('u2', DATE '2026-01-26')
) t(user_id, week_start)  -- weeks where the user had > 20 critical orders
""")
ex("9. Gaps & islands: users qualifying 4+ consecutive weeks", """
WITH g AS (
  SELECT user_id, week_start,
         week_start - INTERVAL (7 * ROW_NUMBER() OVER
                (PARTITION BY user_id ORDER BY week_start)) DAY AS grp
  FROM weekly)
SELECT user_id, MIN(week_start) AS run_start, COUNT(*) AS weeks
FROM g GROUP BY user_id, grp HAVING COUNT(*) >= 4
""")

# Self-checks so you know the answers are right
def one(sql):
    return con.execute(sql).fetchall()[0][0]

assert one("""WITH r AS (SELECT dept,salary,DENSE_RANK() OVER (PARTITION BY dept
  ORDER BY salary DESC) rnk FROM emp) SELECT COUNT(*) FROM r WHERE rnk<=2""") == 5
assert one("SELECT MAX(salary) FROM emp WHERE salary<(SELECT MAX(salary) FROM emp)") == 250000
assert one("SELECT COUNT(*) FROM emp e JOIN emp m ON e.manager_id=m.id WHERE e.salary>m.salary") == 2
print("\nAll self-checks passed.")
print("""
YOUR TURN (no answers given):
 a) Nth highest salary per dept, as a reusable query with N as a parameter.
 b) For each customer, the days between consecutive orders (LAG on order_date).
 c) Department(s) whose average salary is above the company average.
 d) Rewrite exercise 3 so employees whose manager is missing still appear.
""")
