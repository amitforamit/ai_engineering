# Day 4 — DataFrames II: aggregations, joins and Spark SQL

| | |
|---|---|
| **Phase · Week** | 1 · Week 1: Foundations |
| **Time** | 60 min |
| **You'll need** | `workspace.default.wines_clean` (Day 3); price update files in the `raw` volume |
| **By the end you can** | Aggregate with groupBy/agg · use all join types, including semi and anti · avoid fan-out, NULL-key and ambiguous-column bugs · move freely between Spark SQL and the DataFrame API |

[← Day 3](day-003-dataframes-reading-and-transforming.md) · [Syllabus](../../SYLLABUS.md) · [Day 5 →](day-005-delta-lake-fundamentals.md)

---

## 🔁 Warm-up (5 min)

**1. Why did an explicit schema with the default escape give NULL prices instead of an error?**
<details markdown="1"><summary>Answer</summary>PERMISSIVE mode (the default) turns values that can't be parsed into NULL instead of failing. The shifted text couldn't be cast to DECIMAL, so it silently became NULL.</details>

**2. What's the difference between `filter(col("x") != "A")` and `filter(~col("x").eqNullSafe("A"))`?**
<details markdown="1"><summary>Answer</summary>The first drops rows where `x` is NULL (`NULL != 'A'` is NULL, not true). The second keeps them, because null-safe equality treats NULL as a comparable value.</details>

**3. Name two reasons to prefer built-in functions over Python UDFs.**
<details markdown="1"><summary>Answer</summary>They run inside the optimised engine with no per-row Python serialisation, and the optimizer can understand and optimise them (e.g. push down filters). UDFs are a black box to Catalyst.</details>

---

## 📖 Learn (20 min)

### 1. Aggregations

**The pattern:** `groupBy(keys).agg(aggregations)`.

```python
from pyspark.sql import functions as F

by_variety = (wines.groupBy("variety")
                   .agg(F.count("*").alias("wines"),
                        F.round(F.avg("price"), 2).alias("avg_price"),
                        F.round(F.avg("rating"), 2).alias("avg_rating"),
                        F.max("price").alias("max_price"))
                   .orderBy(F.desc("wines")))
```
Real output (wine dataset):

| variety | wines | avg_price | avg_rating |
|---|---:|---:|---:|
| Red Wine | 23350 | 60.19 | 91.40 |
| White Wine | 7445 | 37.02 | 90.47 |
| Sparkling & Champagne | 850 | 62.43 | 91.36 |
| Pink and Rosé | 494 | 25.62 | 90.18 |
| **NULL** | 358 | 86.29 | 91.76 |
| Collectible | 218 | 168.05 | 93.63 |

**Things to notice:**
- **NULL forms its own group.** The 358 wines with no variety are grouped together. Decide whether that's right, or label them `'Unknown'` before grouping.
- **HAVING in DataFrames = a filter after agg:** `.agg(...).filter("wines >= 200")`.
- **`count("*")` vs `count("col")`:** rows vs non-NULL values, exactly as in SQL.
- **Exact vs approximate distinct counts:** `countDistinct("region")` gives **405** (exact; needs a big shuffle on large data). `approx_count_distinct("region")` gave **397** (HyperLogLog, within ~5% by default, much cheaper). On billions of rows, the approximate version is often the right engineering call. Say so in interviews.

**Useful aggregate functions:** `sum`, `avg`, `min`, `max`, `count`, `countDistinct`, `approx_count_distinct`, `collect_list` / `collect_set` (gather values into an array), `first` / `last` (non-deterministic without ordering), `percentile_approx`, `stddev`, `count_if` (SQL), `max_by(col, by)` (value of `col` at the max of `by`).

---

### 2. Join types: all of them, with when to use each

Take `updates` (5 price changes + 1 made-up wine) and `wines` (the catalogue):

| Join | Returns | Use when | Example result |
|---|---|---|---|
| `inner` | Matching rows from both sides | You only want matches | 5 rows |
| `left` (left outer) | All left rows; NULLs where no match | Keep every fact even if the dimension is missing | 6 rows; "Mystery Malbec" has NULL catalogue columns |
| `right` | All right rows | Rare; flip the tables and use left |  |
| `full` (full outer) | All rows from both | Reconciliation: find what's missing on *either* side |  |
| **`left_semi`** | Left rows that **have** a match; **left columns only; never duplicates** | "Updates for wines we sell" (filter by existence) | 5 rows |
| **`left_anti`** | Left rows with **no** match | Orphans, "never ordered", data-quality checks | 1 row: Mystery Malbec 2020 |
| `cross` | Every combination | Generating grids (dates × stores); dangerous on big data | |

```python
semi = updates.join(wines, updates.wine_name == wines.name, "left_semi")   # 5 rows
anti = updates.join(wines, updates.wine_name == wines.name, "left_anti")   # 1 row
```
**Why semi and anti joins matter:** they answer existence questions *without multiplying rows*. That leads to the most important join bug.

---

### 3. The three classic join bugs

#### Bug 1: Fan-out (duplicate keys multiply rows)
The catalogue has **51 names that appear more than once**. "Krug Vintage Brut 1990" appears 3 times (different ratings and prices):

| name | rating | price |
|---|---:|---:|
| Krug Vintage Brut 1990 | 98.0 | 559.19 |
| Krug Vintage Brut 1990 | 96.0 | 460.29 |
| Krug Vintage Brut 1990 | 96.0 | 520.67 |

Two sales orders of Krug (qty 2 and qty 1) joined to the catalogue by name produce **6 rows**, and `SUM(qty)` reports **9 bottles instead of 3**. Every row on one side is repeated once for each match on the other.

**Prevention:** before any join, check that the key is unique on the side that should be unique:
```python
wines.groupBy("name").count().filter("count > 1").count()   # 51, so not unique!
```
Then deduplicate (choose one row per key with a rule) or join on a truly unique key. Joining to a deduplicated catalogue gives 2 rows: correct.

#### Bug 2: NULL keys never match
`NULL = NULL` isn't true, so rows with a NULL join key never match in any join type. In a left join they survive with NULLs on the right side; in an inner join they vanish. If NULL keys are meaningful, use null-safe equality (`eqNullSafe` / `<=>`). More often they indicate a data problem to quarantine.

#### Bug 3: Ambiguous columns after a join
```python
j = updates.join(wines, updates.wine_name == wines.name)
j.select("price")     # AMBIGUOUS: both sides have "price"
```
**Fixes:** alias the DataFrames and qualify columns, rename before joining, or join on a shared column name using a list (`df1.join(df2, ["id"])`), which keeps a single `id` column.
```python
u, w = updates.alias("u"), wines.alias("w")
cmp = (u.join(w, F.col("u.wine_name") == F.col("w.name"))
        .select("u.wine_name", F.col("w.price").alias("old_price"), F.col("u.price").alias("new_price")))
```

---

### 4. Spark SQL and the DataFrame API are the same engine

Register a DataFrame as a temporary view and query it with SQL:
```python
wines.createOrReplaceTempView("wines_v")
top = spark.sql("""
  SELECT country, COUNT(*) AS wines, ROUND(AVG(price), 2) AS avg_price
  FROM wines_v GROUP BY country ORDER BY wines DESC LIMIT 5
""")
```
The SQL and the equivalent DataFrame code produce **identical physical plans** (verified):
```
HashAggregate(keys=[country], functions=[avg(...)])
+- Exchange hashpartitioning(country, 8)
   +- HashAggregate(keys=[country], functions=[partial_avg(...)])
      +- Project [price, trim(element_at(split(region, ','), -1)) AS country]
         +- FileScan csv [region, price] ... ReadSchema: struct<region:string,price:decimal(10,2)>
```
Both go through the same Catalyst optimizer, so **choose by readability**, not speed. Common practice: SQL for set-based logic and analysts' code; the DataFrame API when you need Python control flow, reusable functions or dynamic column lists. Notice also `ReadSchema: struct<region, price>`: only the 2 needed columns are read (column pruning).

| Concept | DataFrame API | SQL |
|---|---|---|
| Temp view (this session only) | `df.createOrReplaceTempView("v")` | `CREATE TEMP VIEW v AS …` |
| Permanent view (Unity Catalog) | — | `CREATE VIEW catalog.schema.v AS …` |
| Table | `df.write.saveAsTable("c.s.t")` | `CREATE TABLE c.s.t AS …` |
| Back to a DataFrame | `spark.table("c.s.t")` / `spark.sql(...)` | |

> **Deep dive:** `spark.sql()` accepts named parameters: `spark.sql("SELECT * FROM wines_v WHERE price > :p", args={"p": 100})`. That's safer than f-strings (no SQL injection) and keeps the plan cacheable.

---

## 🛠️ Hands-on (25 min)

Python notebook `day04_agg_joins`. Start with:
```python
from pyspark.sql import functions as F
wines = spark.table("workspace.default.wines_clean")
```

### Exercise 1 — Aggregations (7 min)
a) The variety summary above (wines, avg price, avg rating), with NULL variety shown as `'Unknown'`.
b) The top 5 **regions** by average rating, among regions with at least 200 wines.
c) The number of wines per `price_band`.

<details markdown="1"><summary>Solution + expected output</summary>

```python
# a
display(wines.withColumn("variety", F.coalesce("variety", F.lit("Unknown")))
             .groupBy("variety")
             .agg(F.count("*").alias("wines"), F.round(F.avg("price"), 2).alias("avg_price"),
                  F.round(F.avg("rating"), 2).alias("avg_rating"))
             .orderBy(F.desc("wines")))

# b
display(wines.groupBy("region")
             .agg(F.count("*").alias("wines"), F.round(F.avg("rating"), 2).alias("avg_rating"),
                  F.round(F.avg("price"), 2).alias("avg_price"))
             .filter("wines >= 200")
             .orderBy(F.desc("avg_rating")).limit(5))

# c
display(wines.groupBy("price_band").count().orderBy("price_band"))
```
(b), real output:

| region | wines | avg_rating | avg_price |
|---|---:|---:|---:|
| Pauillac, Bordeaux, France | 393 | 92.88 | 132.29 |
| Chateauneuf-du-Pape, Rhone, France | 812 | 92.61 | 98.78 |
| St. Emilion, Bordeaux, France | 610 | 92.58 | 113.60 |
| Pessac-Leognan, Bordeaux, France | 333 | 92.54 | 109.26 |
| St-Julien, Bordeaux, France | 242 | 92.48 | 103.08 |

(c): budget **10,626** · mid **19,729** · premium **2,425**.
</details>

### Exercise 2 — Joins with price updates (10 min)
```python
updates = (spark.read.option("header", True)
             .schema("wine_name STRING, price DECIMAL(10,2), effective_date DATE")
             .csv("/Volumes/workspace/default/raw/2024-01-1*.csv"))
mystery = spark.createDataFrame([("Mystery Malbec 2020", 19.99, "2024-01-16")],
                                "wine_name STRING, price DOUBLE, effective_date STRING") \
               .selectExpr("wine_name", "CAST(price AS DECIMAL(10,2)) AS price", "CAST(effective_date AS DATE) AS effective_date")
updates_all = updates.unionByName(mystery)
```
Tasks:
1. How many updates refer to wines in the catalogue? (semi join)
2. Which updates refer to unknown wines? (anti join)
3. Show old price, new price and % change for each matched update, with no ambiguous columns.

<details markdown="1"><summary>Solution + expected output</summary>

```python
print(updates_all.join(wines, updates_all.wine_name == wines.name, "left_semi").count())   # 5
display(updates_all.join(wines, updates_all.wine_name == wines.name, "left_anti"))         # Mystery Malbec 2020

u, w = updates.alias("u"), wines.alias("w")
display(u.join(w, F.col("u.wine_name") == F.col("w.name"))
         .select("u.wine_name", F.col("w.price").alias("old_price"), F.col("u.price").alias("new_price"),
                 "u.effective_date",
                 F.round((F.col("u.price") - F.col("w.price")) / F.col("w.price") * 100, 1).alias("pct_change"))
         .orderBy("wine_name", "effective_date"))
```
Real output:

| wine_name | old_price | new_price | effective_date | pct_change |
|---|---:|---:|---|---:|
| 1000 Stories … Batch Blue Carignan 2016 | 28.60 | 29.99 | 2024-01-15 | 4.9 |
| 1000 Stories … Batch Blue Carignan 2016 | 28.60 | 28.99 | 2024-01-16 | 1.4 |
| 1000 Stories … Gold Rush Red 2016 | 31.32 | 32.50 | 2024-01-15 | 3.8 |
| 14 Hands Cabernet Sauvignon 2015 | 9.46 | 13.49 | 2024-01-15 | 42.6 |
| 14 Hands Chardonnay 2011 | 39.88 | 10.99 | 2024-01-16 | **−72.4** |

🚩 A 72% price drop is suspicious. Is it a real clearance, a typo, or the wrong wine? A good pipeline would flag changes beyond a threshold (say ±30%) for review instead of applying them blindly. Remember this for the interview section.
</details>

### Exercise 3 — Reproduce and fix fan-out (5 min)
```python
sales = spark.createDataFrame([(1, "Krug Vintage Brut 1990", 2), (2, "Krug Vintage Brut 1990", 1)],
                              "order_id INT, wine_name STRING, qty INT")
bad = sales.join(wines, sales.wine_name == wines.name)
print("rows:", bad.count(), "| qty:", bad.agg(F.sum("qty")).first()[0])     # rows: 6 | qty: 9
```
Now fix it so the result has 2 rows and qty 3, keeping each wine's **highest-rated** catalogue row.

<details markdown="1"><summary>Solution</summary>

```python
from pyspark.sql import Window
w_best = Window.partitionBy("name").orderBy(F.desc("rating"), F.desc("price"))
wines_unique = (wines.withColumn("rn", F.row_number().over(w_best))
                     .filter("rn = 1").drop("rn"))

good = sales.join(wines_unique, sales.wine_name == wines_unique.name)
print("rows:", good.count(), "| qty:", good.agg(F.sum("qty")).first()[0])   # rows: 2 | qty: 3
```
This is the "keep the latest/best record per key" pattern. You'll use it constantly (it's Week 2's first topic, window functions). A tie-breaker in `orderBy` (`price`) makes the choice deterministic.
</details>

### Exercise 4 — SQL vs DataFrame plans (3 min)
Write the "top 5 countries by number of wines" query in SQL against a temp view **and** in the DataFrame API. Call `.explain()` on both and confirm the plans match.

---

## 🎯 Interview questions (10 min)

### 🟢 Easy

**E1. What's the difference between a left semi join and an inner join?**
<details markdown="1"><summary>Model answer</summary>An inner join returns columns from both tables and repeats a left row once per matching right row. A left semi join returns only the left table's columns, and each left row at most once, if any match exists. It's a filter by existence, like SQL's `WHERE EXISTS`. Use semi when you only need to know a match exists; it avoids fan-out and is often cheaper.</details>

**E2. How do you write HAVING with the DataFrame API?**
<details markdown="1"><summary>Model answer</summary>Filter after aggregating: `df.groupBy("region").agg(F.count("*").alias("n")).filter("n >= 200")`. The filter applies to the aggregated result, which is exactly what HAVING does.</details>

**E3. Is Spark SQL faster than the DataFrame API?**
<details markdown="1"><summary>Model answer</summary>No. Both compile to the same logical plan, are optimised by the same Catalyst optimizer and produce the same physical plan. Choose based on readability and team conventions. (A Python UDF *is* slower than built-ins in either API, but that's about UDFs, not SQL vs DataFrames.)</details>

### 🟡 Medium

**M1. After a join your revenue total doubled. What happened and how do you prevent it?**
<details markdown="1"><summary>Model answer</summary>Fan-out: the join key wasn't unique on the side assumed to be unique (e.g. a dimension with duplicate rows per key), so each fact row matched several rows and was repeated before summing. Diagnose with `groupBy(key).count().filter("count > 1")` on the dimension. Fix by deduplicating the dimension (`row_number` over the key with a deterministic order), joining on a truly unique key, or using a semi join when you only need existence. Prevent it with uniqueness tests on dimension keys in the pipeline.</details>

**M2. When would you use `approx_count_distinct` instead of `countDistinct`?**
<details markdown="1"><summary>Model answer</summary>When the data is large and a small error (~1–5%) is acceptable, such as dashboards of daily unique users or exploratory analysis. Exact distinct counts require shuffling all distinct values, which is expensive at billions of rows; HyperLogLog-based approximation uses small fixed memory per group. For financial or contractual numbers, use exact counts.</details>

**M3. How do you avoid ambiguous column errors after a join?**
<details markdown="1"><summary>Model answer</summary>Alias both DataFrames and refer to qualified columns (`F.col("u.price")`); or rename overlapping columns before the join; or, when keys share a name, join with a list (`df1.join(df2, ["id"])`) so only one `id` remains. Then select explicitly afterwards; don't carry `*` from both sides into the next step.</details>

### 🔴 Hard

**H1. Explain how Spark executes `groupBy("country").agg(avg("price"))`, including what's shuffled.**
<details markdown="1"><summary>Model answer</summary>Stage 1: each task scans its partition, reading only `region` and `price` (column pruning), computes `country`, and does a **partial aggregation**: per country, it keeps a running sum and count (avg is computed as sum/count). Shuffle: only those partial (sum, count) pairs per country per partition are written and sent, hash-partitioned by country. Stage 2: each task receives all partial results for its countries, merges sums and counts, and computes sum/count = avg. Because of the partial step, shuffle volume is roughly *partitions × distinct countries* rather than *all rows*. With AQE, the number of post-shuffle partitions may be coalesced automatically.</details>

**H2. Your full outer join for reconciliation is very slow on two 1-billion-row tables. What do you do?**
<details markdown="1"><summary>Model answer</summary>(1) Reduce the data first: reconcile only the needed columns (key + a hash of the compared columns), and only the affected partitions, like recent dates. (2) Compare aggregates first (counts and sums per day or partition) and join row-level only where the aggregates differ. (3) Check for skew on the join key (e.g. many NULL or default keys) and handle those separately. (4) Make sure both sides are laid out so the join is efficient: clustered on the key, or pre-aggregated. (5) Use anti joins in both directions instead of a full outer join when you only need "missing on each side". These steps often cut a billion-row join to a few million rows.</details>

### 🧩 Tricky scenario

**T1. A price update makes a wine 72% cheaper. Your pipeline applies it automatically and the e-commerce site starts selling a ₹3,300 wine for ₹900. How should the pipeline have handled it?**
<details markdown="1"><summary>Model answer</summary>Business-rule validation, not just technical validation. The record was valid (right types, no NULLs), so schema checks passed. Add a rule such as "a price change beyond ±30% versus the current price is held for review", and implement it in the Silver layer: compare each update with the current price (a join like today's Exercise 2), route suspicious changes to a quarantine/review table, apply the rest, and alert the owner. Use a "warn and hold" severity, since failing the whole pipeline would also block the legitimate updates. Record who approved overrides. In interviews, this shows you think about **business correctness**, not only technical correctness.</details>

---

## 🎯 Interview drill+ (extra practice)
**How to use:** in today's 10-minute interview slot, do the questions above plus **any 3** from here. Finish the rest on Day 7 or in the Week 14 interview sprint. Say each answer out loud before opening it. In a real interview, *how you reason* scores as much as the final answer.

**What interviewers are really testing today:** join and aggregation correctness: row multiplication, NULL semantics, left-join traps, and knowing what Spark does physically (shuffle vs broadcast).

### 🧩 Tricky scenarios
**S1. After adding `LEFT JOIN promotions p ON o.order_id = p.order_id WHERE p.channel = 'app'`, the order count dropped by 60%. A left join can't drop rows, so what happened?**
<details markdown="1"><summary>Model answer</summary>

The `WHERE` filter on the **right-side** column runs after the join; for orders with no promotion `p.channel` is NULL, and `NULL = 'app'` isn't true, so those rows are removed. The left join silently became an **inner join**. Move the condition into the join: `LEFT JOIN promotions p ON o.order_id = p.order_id AND p.channel = 'app'`.

</details>

**S2. Customer orders don't match customers even though the IDs 'look the same'. Where do you look?**
<details markdown="1"><summary>Model answer</summary>

Key hygiene: trailing/leading spaces, case differences, leading zeros (`00123` vs `123`), different types (string vs int), invisible characters. Find orphans with a **left anti join**, inspect `length(key)` and `hex(key)`, then normalise keys once in Silver (trim, upper, consistent type) so every downstream join uses the same form.

</details>

**S3. Some orders have a NULL `customer_id`. After an inner join to customers, total revenue is lower than the orders table total. Explain and fix.**
<details markdown="1"><summary>Model answer</summary>

`NULL = NULL` is not true in SQL, so NULL keys never match and those orders disappear from an inner join. Decide the business rule: keep them with a left join and an 'unknown customer' row, or map NULL to a surrogate 'unknown' key in Silver. Use `<=>` / `eqNullSafe` only if NULL should genuinely match NULL. Always reconcile totals before/after a join.

</details>

### 🔍 Predict the output
**P1. Left table keys: `1, 2, 2`. Right table keys: `2, 2, 3`. How many rows for inner, left, left semi and left anti joins on the key?**
<details markdown="1"><summary>Model answer</summary>

**Inner: 4** (each of the 2 left `2`s matches 2 right `2`s). **Left: 5** (the 4 matches + key `1` with NULLs). **Left semi: 2** (left rows that have at least one match; no multiplication). **Left anti: 1** (key `1`). Duplicates on both sides multiply: always check key uniqueness before joining.

</details>

**P2. A column `discount` has 1,000 rows, 300 of them NULL. What do `count('*')`, `count('discount')` and `avg('discount')` use?**
<details markdown="1"><summary>Model answer</summary>

`count('*')` = **1,000** (all rows). `count('discount')` = **700** (non-NULL only). `avg` = sum of the 700 / **700**, not / 1,000. If NULL means 'no discount = 0', you must `coalesce(discount, 0)` first, or the average is overstated.

</details>

**P3. Spot the problem: `orders.join(F.broadcast(transactions_5gb), 'id')`**
<details markdown="1"><summary>Model answer</summary>

Broadcasting copies the whole table to every executor (and builds it via the driver): with 5 GB you'll hit driver/executor memory limits or broadcast timeouts. Broadcast only genuinely small tables, or remove the hint and let AQE choose based on actual sizes.

</details>

### 🔗 Follow-up chain
**F1. L1: "How does a broadcast join work?" → L2: "When does Spark pick it on its own?" → L3: "The 'small' dimension grows from 20 MB to 2 GB next year. What breaks, and how do you design for it?"**
<details markdown="1"><summary>Model answer</summary>

**L1:** the small table is sent whole to every executor; each partition of the big table joins locally, so the big table is **not shuffled**.
**L2:** when the planner estimates a side is below `spark.sql.autoBroadcastJoinThreshold` (10 MB by default), or at runtime via AQE using actual shuffle sizes; also when you hint it.
**L3:** hard-coded broadcast hints start failing (memory, timeouts) or slow everything. Design: avoid hints unless measured, rely on AQE, keep table statistics current, monitor join strategy and run time, and test with production-sized data. If needed, switch to a sort-merge join with good file layout.

</details>

### ⚡ Rapid-fire (answer in one breath, then click)

**R1. `union` vs `unionByName`?**
<details markdown="1"><summary>Answer</summary>`union` matches columns by **position**; `unionByName` by **name** (with `allowMissingColumns=True` for differing schemas). Position-based unions silently mix columns.</details>

**R2. WHERE vs HAVING?**
<details markdown="1"><summary>Answer</summary>WHERE filters rows before aggregation; HAVING filters groups after.</details>

**R3. Default relative error of `approx_count_distinct`?**
<details markdown="1"><summary>Answer</summary>5% (rsd = 0.05), adjustable.</details>

**R4. What does a cross join produce?**
<details markdown="1"><summary>Answer</summary>Every combination: rows(left) × rows(right). Usually a bug unless intended.</details>

**R5. How to check a join didn't multiply rows?**
<details markdown="1"><summary>Answer</summary>Compare row counts and key uniqueness (`groupBy(key).count().filter('count > 1')`) on the side expected to be unique.</details>

## 🏗️ System design (10 min): SD-01 part 4
Read **Thursday — NUANCES: the tricky details** of [SD-01: nightly sales from 400 stores](../../system-design/SD-01-retail-pos-nightly-batch.md#-thursday--nuances-the-tricky-details-10-min). Guess first, then read.

## 📌 Key takeaways
1. `groupBy().agg()` does a **two-phase aggregation**; NULL keys form their own group.
2. **Semi and anti joins** answer "exists / doesn't exist" without multiplying rows.
3. Before joining, **check the key is unique** where it should be. Fan-out silently inflates totals.
4. NULL keys never match; ambiguous columns need aliases or renaming.
5. **SQL and DataFrames are the same engine.** Choose for readability.

## ✅ Checklist
- [ ] Variety, region and price-band aggregations done
- [ ] Semi and anti joins with the price updates
- [ ] Reproduced fan-out (6 rows, qty 9) and fixed it (2 rows, qty 3)
- [ ] Compared SQL and DataFrame plans
- [ ] Interview questions aloud · [progress.csv](../../progress.csv)

## 🔗 Go deeper
- [SQL patterns 5, 6 and 12 (anti, semi, fan-out)](../../../01-data-engineering/interview-prep/03-sql-patterns.md#pattern-12-the-fan-out-trap-inflated-totals-after-a-join) · Questions: [A6 INNER vs LEFT](../../../01-data-engineering/interview-prep/questions/A-sql.md), [E3 join strategies](../../../01-data-engineering/interview-prep/questions/E-spark.md)
- Your course material: `I:\Learning\Spark-Programming-In-Python-master\13-AggDemo`, `14-GroupingDemo`, `17-SparkJoinDemo`, `18-OuterJoinDemo`

**Tomorrow:** Delta Lake: what makes tables reliable, and how to change and time-travel them. [Day 5 →](day-005-delta-lake-fundamentals.md)
