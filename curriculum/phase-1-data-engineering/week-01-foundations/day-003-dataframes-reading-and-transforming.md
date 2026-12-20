# Day 3 — DataFrames I: reading and transforming data

| | |
|---|---|
| **Phase · Week** | 1 · Week 1: Foundations |
| **Time** | 60 min |
| **You'll need** | Free Edition; files in `/Volumes/workspace/default/raw/` from Day 1 |
| **By the end you can** | Read files with the right options · choose inferred vs explicit schemas · handle malformed records · transform columns with built-in functions · handle NULLs and ANSI casting errors |

[← Day 2](day-002-how-spark-works.md) · [Syllabus](../../SYLLABUS.md) · [Day 4 →](day-004-aggregations-joins-spark-sql.md)

---

## 🔁 Warm-up (5 min)

**1. You define 10 transformations, then call `count()` and `show()`. How many times is the data read?**
<details markdown="1"><summary>Answer</summary>Twice. Each action re-executes the full plan from the source, unless results are written out or cached.</details>

**2. What does `Exchange hashpartitioning(country, 200)` in a plan mean?**
<details markdown="1"><summary>Answer</summary>A shuffle: rows are redistributed across 200 partitions by a hash of `country`, so all rows for the same country end up in the same partition. It marks a stage boundary.</details>

**3. On serverless, a typo in a column name didn't fail in the cell where you wrote it. Why?**
<details markdown="1"><summary>Answer</summary>Serverless uses Spark Connect, which defers analysis (resolving names) to execution time. The error appears when an action runs.</details>

---

## 📖 Learn (20 min)

### 1. The reader API

Every file read follows the same pattern:

```python
df = (spark.read
        .format("csv")                 # csv | json | parquet | delta | text | ...
        .option("header", True)        # format-specific options
        .schema(my_schema)             # optional but recommended
        .load("/Volumes/workspace/default/raw/wine-prices.csv"))
```
Shortcuts: `spark.read.csv(path, header=True)`, `spark.read.json(path)`, `spark.read.parquet(path)`, and `spark.table("catalog.schema.table")` for tables. In SQL: `read_files(...)` (Day 1).

**The CSV options you'll actually need:**

| Option | Default | When to change it | Example |
|---|---|---|---|
| `header` | false | File has a header row | `True` |
| `sep` / `delimiter` | `,` | Pipe- or tab-separated files | `"\|"`, `"\t"` |
| `quote` | `"` | Rarely | |
| `escape` | `\` | **RFC 4180 files** that escape quotes by doubling them (`""`). Most exports from Excel and databases | `'"'` (the Day 1 bug) |
| `multiLine` | false | Quoted fields contain line breaks | `True` |
| `nullValue` | `""` | Source writes NULL as `NA`, `\N`, `null` | `"NA"` |
| `dateFormat` / `timestampFormat` | ISO | Dates like `15/01/2024` | `"dd/MM/yyyy"` |
| `mode` | PERMISSIVE | How to treat malformed rows (§3) | `"FAILFAST"` |
| `encoding` | UTF-8 | Legacy files | `"ISO-8859-1"` |

**JSON:** one object per line by default; set `multiLine=True` for a single pretty-printed JSON document or array. **Parquet / Delta:** self-describing, so the schema comes with the file and no parsing options are needed.

---

### 2. Schema: inferred vs explicit

**What:** a schema is the list of column names and types. Spark can **infer** it by sampling the data, or you can **declare** it.

**Inference is convenient but risky:**
- **Cost:** for CSV/JSON, `inferSchema` reads the data an extra time just to guess types. On large files that doubles the read.
- **Wrong guesses:** a zip code `00501` becomes integer `501`; a column that's numeric except for one bad row becomes STRING; an ID that looks numeric gets inferred as INT but later exceeds the INT range.
- **Unstable:** a new file with different values can produce a *different* schema tomorrow, and downstream code breaks.

**Rule:** infer while exploring; declare explicit schemas in production pipelines.

**Two ways to declare a schema:**
```python
# 1) DDL string: short, readable
schema_ddl = """row_idx INT, name STRING, grape STRING, region STRING,
                variety STRING, rating DOUBLE, notes STRING, price DECIMAL(10,2)"""

# 2) StructType: verbose, but programmatic (useful for generated or nested schemas)
from pyspark.sql import types as T
schema = T.StructType([
    T.StructField("row_idx", T.IntegerType()),
    T.StructField("name",    T.StringType()),
    T.StructField("grape",   T.StringType()),
    T.StructField("region",  T.StringType()),
    T.StructField("variety", T.StringType()),
    T.StructField("rating",  T.DoubleType()),
    T.StructField("notes",   T.StringType()),
    T.StructField("price",   T.DecimalType(10, 2)),
])
```
Real output, comparing what inference chose with the explicit schema (with the default escape setting):

| Column | `inferSchema=True` | Explicit |
|---|---|---|
| `_c0` / `row_idx` | integer (unnamed header, so `_c0`) | INT, renamed |
| `rating` | double | DOUBLE |
| `price` | **string** (because of the 2,265 shifted rows) | DECIMAL(10,2) |

> **Why DECIMAL for money?** `DOUBLE` is binary floating point: `0.1 + 0.2 = 0.30000000000000004`. Summing millions of prices as DOUBLE drifts by cents. `DECIMAL(10,2)` stores exact values. Interviewers notice this detail.

**But an explicit schema doesn't fix bad parsing on its own.** With the explicit schema and the *default* escape, the 2,266 shifted rows don't error: their `price` just becomes **NULL**. The schema turned a visible problem (a STRING column) into a silent one (NULLs). Explicit schemas must be paired with bad-record handling and checks.

---

### 3. Malformed records: PERMISSIVE, DROPMALFORMED, FAILFAST

Given this file:
```
name,price
A,10.5
B,abc
C,12
```
with schema `name STRING, price DOUBLE`, the `mode` option decides what happens to row B:

| Mode | Behaviour | Result (real output) | Use when |
|---|---|---|---|
| `PERMISSIVE` (default) | Keep the row; unparseable fields become NULL; optionally store the raw line in a corrupt-record column | 3 rows; B has `price = NULL`, `_corrupt_record = "B,abc"` | Bronze ingestion: keep everything, flag problems |
| `DROPMALFORMED` | Silently drop bad rows | 2 rows (A and C) | Rarely: silent data loss |
| `FAILFAST` | Throw an error on the first bad row | Job fails: `MALFORMED_RECORD_IN_PARSING` | Strict contracts, where bad data must stop the pipeline |

To capture the bad lines in PERMISSIVE mode, add the column to the schema:
```python
bad = (spark.read.option("header", True)
         .schema("name STRING, price DOUBLE, _corrupt_record STRING")
         .option("mode", "PERMISSIVE")
         .option("columnNameOfCorruptRecord", "_corrupt_record")
         .csv(path))
```
Real output:
```
+----+-----+---------------+
|name|price|_corrupt_record|
+----+-----+---------------+
|   A| 10.5|           NULL|
|   B| NULL|          B,abc|
|   C| 12.0|           NULL|
+----+-----+---------------+
```

**Databricks alternatives:** `badRecordsPath` writes bad records to files; Auto Loader and `read_files` support a **rescued data column** (`_rescued_data`), which collects values that don't fit the schema, so nothing is lost. You'll use that in Week 6.

> **🧩 A trap worth knowing:** with `DROPMALFORMED`, running `df.count()` returned **3**, but `df.collect()` returned **2** rows (both measured). Why? For `count()`, Spark doesn't need any column values, so it skips parsing the columns entirely (column pruning), and the malformed row is never detected. Lesson: never trust `count()` to validate parsing. Check actual values.

---

### 4. Column transformations: the core toolkit

```python
from pyspark.sql import functions as F
```

| Task | Function | Example |
|---|---|---|
| Pick or rename columns | `select`, `alias`, `withColumnRenamed` | `df.select("name", F.col("price").alias("usd_price"))` |
| Add or replace a column | `withColumn`, `withColumns` (several at once) | `df.withColumn("price_inr", F.col("price") * 83)` |
| Remove columns | `drop` | `df.drop("grape", "row_idx")` |
| Filter rows | `filter` / `where` | `df.filter((F.col("rating") >= 95) & (F.col("price") < 50))` |
| Conditional logic | `when` / `otherwise` | `F.when(F.col("price") > 100, "premium").otherwise("standard")` |
| Change type | `cast`, `try_cast` (SQL) | `F.col("rating").cast("int")` |
| String cleanup | `trim`, `lower`, `upper`, `regexp_replace` | `F.trim("variety")` |
| Extract with a pattern | `regexp_extract` | `F.regexp_extract("name", r"(19\|20)\d{2}", 0)` |
| Split strings | `split`, `element_at` (−1 = last) | `F.element_at(F.split("region", ","), -1)` |
| Constants | `lit` | `F.lit("wine-prices.csv")` |
| SQL expressions inside Python | `F.expr`, `selectExpr` | `df.selectExpr("price * 83 AS price_inr")` |

**Why built-in functions?** They run inside Spark's optimised engine (JVM / Photon). A Python function wrapped as a UDF sends every row to a Python process and back, which is often 10× slower. Always look for a built-in first (Week 2, Day 11).

> **Common mistakes:** using Python's `and` / `or` instead of `&` / `|` in conditions, and forgetting the brackets: `(F.col("a") > 1) & (F.col("b") < 5)`. Without brackets, Python's operator precedence produces a confusing error.

---

### 5. NULLs and ANSI mode

**NULL handling:**
```python
df.filter(F.col("variety").isNull())                  # never == None
df.withColumn("variety", F.coalesce("variety", F.lit("Unknown")))
df.fillna({"variety": "Unknown"})                     # same, for several columns
df.dropna(subset=["name", "price"])                   # drop rows missing key fields
```
Remember: `NULL = NULL` is not true. Comparisons with NULL return NULL, and `filter` drops rows where the condition is NULL. So `filter(F.col("variety") != "Red Wine")` **also drops rows where variety is NULL**. A classic bug.

**ANSI mode (on by default in Databricks SQL and serverless):** invalid operations raise errors instead of quietly returning NULL.
```sql
SELECT CAST('abc' AS INT);
-- [CAST_INVALID_INPUT] The value 'abc' of the type "STRING" cannot be cast to "INT"
-- because it is malformed ... Use `try_cast` to tolerate malformed input and return NULL instead.

SELECT try_cast('abc' AS INT);   -- NULL
```
Use `try_cast` (SQL) when you *expect* some bad values and want NULLs to check afterwards. Let errors happen when bad values mean the pipeline must stop.

---

## 🛠️ Hands-on (25 min)

Python notebook `day03_read_transform`.

### Step 1 — Reproduce the silent NULL problem (5 min)
```python
from pyspark.sql import functions as F

path = "/Volumes/workspace/default/raw/wine-prices.csv"
schema_ddl = """row_idx INT, name STRING, grape STRING, region STRING,
                variety STRING, rating DOUBLE, notes STRING, price DECIMAL(10,2)"""

wines_wrong = spark.read.option("header", True).schema(schema_ddl).csv(path)
print("rows:", wines_wrong.count())
print("NULL prices:", wines_wrong.filter("price IS NULL").count())
```
**Expected:** rows **32,780**; NULL prices **2,266**. No error at all.

### Step 2 — Fix it and prove it (3 min)
```python
wines = (spark.read.option("header", True)
           .option("escape", '"')
           .schema(schema_ddl)
           .csv(path))
print("NULL prices:", wines.filter("price IS NULL").count())   # Expected: 0
wines.printSchema()
```

### Step 3 — Clean and enrich (10 min)
Build `clean` with these rules:
1. Drop `row_idx` (a leftover pandas index) and `grape` (100% empty).
2. Trim `variety`; turn empty strings into NULL.
3. Add `vintage`: the first 4-digit year (19xx or 20xx) in `name`, as INT; NULL if none.
4. Add `country`: the last comma-separated part of `region`, trimmed.
5. Add `price_band`: `budget` (< 20), `mid` (20–75), `premium` (> 75).

Try it yourself first.

<details markdown="1"><summary>Solution</summary>

```python
clean = (wines
  .drop("row_idx", "grape")
  .withColumn("variety", F.when(F.trim("variety") == "", None).otherwise(F.trim("variety")))
  .withColumn("vintage", F.regexp_extract("name", r"(19|20)\d{2}", 0))
  .withColumn("vintage", F.when(F.col("vintage") == "", None).otherwise(F.col("vintage").cast("int")))
  .withColumn("country", F.trim(F.element_at(F.split("region", ","), -1)))
  .withColumn("price_band",
      F.when(F.col("price") < 20, "budget")
       .when(F.col("price") <= 75, "mid")
       .otherwise("premium")))

display(clean.select("name", "variety", "vintage", "region", "country", "rating", "price", "price_band").limit(5))
print("variety NULL:", clean.filter(F.col("variety").isNull()).count())   # 358
print("vintage NULL:", clean.filter(F.col("vintage").isNull()).count())   # 475
```
Real output (first rows):

| name | variety | vintage | region | country | rating | price |
|---|---|---|---|---|---|---|
| 1000 Stories Bourbon Barrel Aged Batch Blue Carignan 2016 | Red Wine | 2016 | Mendocino, California | California | 91.0 | 28.60 |
| 1000 Stories Bourbon Barrel Aged Gold Rush Red 2016 | Red Wine | 2016 | California | California | 89.0 | 31.32 |

**Notes:**
- `regexp_extract` returns `""` (not NULL) when there's no match, hence the second `when`.
- Notice "1000 Stories" isn't mistaken for a year: the pattern requires 19xx or 20xx. But a wine called "2000 Hills Shiraz 2015" *would* return 2000. A more robust rule takes the **last** year in the name. Can you write it? (Hint: a pattern ending in `(?!.*(19|20)\d{2})`, or `F.expr("regexp_extract_all(name, '(19|20)\\\\d{2}', 0)")` and take the last element.)
- "Country" is really "state or country" for US wines (California). A real pipeline would map US states to "USA". That's a data-modelling decision to note.
</details>

### Step 4 — Bad-record modes on a tiny file (5 min)
```python
dbutils.fs.put("/Volumes/workspace/default/raw/bad.csv",
               "name,price\nA,10.5\nB,abc\nC,12\n", overwrite=True)
p = "/Volumes/workspace/default/raw/bad.csv"

perm = (spark.read.option("header", True)
          .schema("name STRING, price DOUBLE, _corrupt_record STRING")
          .option("columnNameOfCorruptRecord", "_corrupt_record").csv(p))
display(perm)

drop = spark.read.option("header", True).schema("name STRING, price DOUBLE").option("mode", "DROPMALFORMED").csv(p)
print("count():", drop.count(), "| rows collected:", len(drop.collect()))

spark.read.option("header", True).schema("name STRING, price DOUBLE").option("mode", "FAILFAST").csv(p).show()
```
**Expected:** PERMISSIVE shows B with `_corrupt_record = "B,abc"`; DROPMALFORMED may print `count(): 3 | rows collected: 2` (the pruning trap); FAILFAST raises `MALFORMED_RECORD_IN_PARSING`.

### Step 5 — Save your work (2 min)
```python
clean.write.mode("overwrite").saveAsTable("workspace.default.wines_clean")
display(spark.sql("SELECT country, COUNT(*) AS wines FROM workspace.default.wines_clean GROUP BY country ORDER BY wines DESC LIMIT 5"))
```
**Expected:** California 10,328 · France 7,931 · Italy 4,090 · Spain 1,848 · Australia 1,655.

---

## 🎯 Interview questions (10 min)

### 🟢 Easy

**E1. Why would you define an explicit schema instead of using inferSchema?**
<details markdown="1"><summary>Model answer</summary>Three reasons: (1) **performance**: inference scans the data an extra time; (2) **correctness**: inference guesses wrong (leading zeros dropped from zip codes, numbers inferred as strings because of one bad value, IDs overflowing INT); (3) **stability**: the inferred schema can change from file to file, breaking downstream code. Explicit schemas make the contract clear, and with a bad-record setting they also expose data that doesn't fit.</details>

**E2. What does `withColumn` do, and what's `withColumns`?**
<details markdown="1"><summary>Model answer</summary>`withColumn(name, expr)` returns a new DataFrame with a column added, or replaced if the name exists. `withColumns({...})` adds several columns at once. Prefer it, or a single `select`, over long chains or loops of `withColumn`, because each call adds a projection to the plan, and hundreds of them slow down planning.</details>

**E3. How do you filter rows where a column is NULL?**
<details markdown="1"><summary>Model answer</summary>`df.filter(F.col("x").isNull())`, or in SQL `WHERE x IS NULL`. Never `== None` / `= NULL`: comparisons with NULL return NULL, which `filter` treats as false.</details>

### 🟡 Medium

**M1. Explain PERMISSIVE, DROPMALFORMED and FAILFAST. Which would you use in a Bronze layer?**
<details markdown="1"><summary>Model answer</summary>PERMISSIVE keeps every row, sets unparseable fields to NULL, and can store the raw line in a corrupt-record column. DROPMALFORMED silently discards bad rows. FAILFAST throws on the first bad row. For Bronze I'd use PERMISSIVE with a corrupt-record or rescued-data column (or Auto Loader's rescued data), so nothing is lost and bad rows can be counted, alerted on and fixed. FAILFAST suits strict contracts where bad input must stop the run. DROPMALFORMED is rarely acceptable because it loses data silently.</details>

**M2. Why does `filter(col("variety") != "Red Wine")` lose rows you might expect to keep?**
<details markdown="1"><summary>Model answer</summary>For rows where `variety` is NULL, `NULL != 'Red Wine'` evaluates to NULL, not true, and `filter` keeps only rows where the condition is true, so NULL-variety rows disappear. If they should be kept: `filter((col("variety") != "Red Wine") | col("variety").isNull())`, or use null-safe equality: `~col("variety").eqNullSafe("Red Wine")`.</details>

**M3. What is ANSI mode and how does it change behaviour?**
<details markdown="1"><summary>Model answer</summary>ANSI mode makes Spark SQL follow standard SQL error semantics: an invalid cast (`CAST('abc' AS INT)`), an arithmetic overflow, or a division by zero raises an error instead of silently returning NULL. It's on by default on Databricks serverless and SQL warehouses. It surfaces data problems early. When bad values are expected, use `try_cast`, `try_divide` and so on to get NULLs deliberately, then count them.</details>

### 🔴 Hard

**H1. With DROPMALFORMED, `count()` returned 3 but `collect()` returned 2. Explain.**
<details markdown="1"><summary>Model answer</summary>Column pruning plus lazy parsing. To count rows, Spark needs no column values, so the CSV reader skips converting fields to their types, and the malformed price "abc" is never parsed or detected. `collect()` needs every column, so parsing happens, the row fails, and it's dropped. In general, parse-mode behaviour applies only to columns actually read, so `count()` is not a valid way to validate parsing. Validate by reading and checking real values, or with an explicit corrupt-record column.</details>

**H2. A CSV load produced the right row count, but 7% of prices are NULL. Walk through your diagnosis.**
<details markdown="1"><summary>Model answer</summary>(1) Look at sample rows where price is NULL, and their other columns: text in numeric fields suggests column shifting. (2) Compare with the raw file in a text editor: look for quotes, delimiters or line breaks inside fields. (3) Test hypotheses with reader options: `escape='"'` for doubled quotes, `multiLine=True` for embedded newlines, the right `sep`, and `encoding`. (4) Read with a corrupt-record column to capture the exact failing lines. (5) Fix, then verify NULL counts drop to the expected level, and reconcile totals with the source. That's exactly the wine dataset's issue: 2,266 rows shifted by doubled quotes.</details>

### 🧩 Tricky scenario

**T1. Yesterday's file had `customer_id` values like `00123`. Today's dashboard shows customers `123` and `00123` as different people. What happened?**
<details markdown="1"><summary>Model answer</summary>Different loads typed the column differently. One run inferred `customer_id` as an integer (dropping the leading zeros: `00123` → `123`), and another read it as a string (keeping `00123`), so joins and group-bys treat them as different keys. The root cause is schema inference on identifiers. Fix: an explicit schema with IDs as STRING (identifiers aren't numbers you do arithmetic on); backfill the affected data with consistent typing; add a test that IDs match the expected pattern (e.g. 5 digits with leading zeros).</details>

---

## 🎯 Interview drill+ (extra practice)
**How to use:** in today's 10-minute interview slot, do the questions above plus **any 3** from here. Finish the rest on Day 7 or in the Week 14 interview sprint. Say each answer out loud before opening it. In a real interview, *how you reason* scores as much as the final answer.

**What interviewers are really testing today:** defensive ingestion: do you assume files are clean, or do you expect drift, bad types and silent NULLs, and know how to catch them?

### 🧩 Tricky scenarios
**S1. A partner silently switched their CSV delimiter from `,` to `;`. Your PERMISSIVE load succeeded. What does the data look like, and how should you have caught it?**
<details markdown="1"><summary>Model answer</summary>

Each whole line lands in the **first column** and every other column is NULL (or the malformed-record column is filled), with the row count unchanged, so nothing fails. Catch it with cheap checks after every load: expected column count, **null rate per column** vs history (e.g. `price` NULL rate jumped from 0% to 100%), and a failing threshold. Auto Loader's `_rescued_data` column also surfaces data that doesn't fit the schema.

</details>

**S2. A new column `discount` was added in the *middle* of a vendor's CSV. Your job reads with `header=True` and an explicit schema. No errors. What happened?**
<details markdown="1"><summary>Model answer</summary>

By default Spark's CSV reader applies your schema **by position** (`enforceSchema` is true, so header names don't remap columns). Everything after the new column shifted one place: `discount` values landed in your `price` column and so on, often 'successfully' cast. Fixes: validate the header against expected names before loading (or set `enforceSchema=false` so header/schema mismatches are flagged), keep Bronze as strings with the header captured, and agree a data contract with the vendor. This is one of the nastiest silent bugs in ingestion.

</details>

**S3. Order dates arrive as `05/01/2026`. Half your users say January, half say May. How do you handle it?**
<details markdown="1"><summary>Model answer</summary>

Never let Spark guess. Agree the format in the **data contract** (ideally ISO `yyyy-MM-dd`), parse with an explicit pattern (`to_date(col, 'dd/MM/yyyy')`), and add a check: with ANSI mode a wrong pattern on values like `25/01/2026` fails loudly, and `try_to_timestamp`-style parsing + a NULL-rate check catches bad rows. If history mixes formats, detect by source/version, not by guessing per row.

</details>

### 🔍 Predict the output / spot the problem
**P1. Under ANSI mode, what do `try_cast('12,50' AS DECIMAL(10,2))` and `CAST('12,50' AS DECIMAL(10,2))` return?**
<details markdown="1"><summary>Model answer</summary>

`try_cast` returns **NULL** (the comma isn't a valid decimal separator). Plain `CAST` raises a **CAST_INVALID_INPUT** error under ANSI mode. Use `try_cast` in Silver with a quality check on the resulting NULLs, so bad values are quarantined, not silently lost.

</details>

**P2. Spot the problem: `df.withColumn('band', F.when(F.col('price') > 100, 'premium').otherwise('standard'))`**
<details markdown="1"><summary>Model answer</summary>

Rows with **NULL price** fall into `otherwise` and are labelled `standard`, which is wrong and invisible. Handle NULL explicitly: `F.when(F.col('price').isNull(), 'unknown').when(F.col('price') > 100, 'premium').otherwise('standard')`.

</details>

**P3. `df.select('region').distinct().count()` returns 406 but `df.select(F.countDistinct('region'))` returns 405. Which is right?**
<details markdown="1"><summary>Model answer</summary>

Both: they answer different questions. `distinct()` treats **NULL as a value** (one extra 'NULL region' row); `countDistinct` **ignores NULLs**. In an interview, say which semantics the business wants, and state it in the metric definition.

</details>

### 🔗 Follow-up chain
**F1. L1: "How do you handle bad records?" → L2: "Where do they go and who finds out?" → L3: "When should bad records fail the pipeline instead?"**
<details markdown="1"><summary>Model answer</summary>

**L1:** read permissively in Bronze (strings, nothing lost), cast with `try_cast` in Silver, apply named quality rules.
**L2:** failing rows go to a **quarantine table** with the reason and source file; a metric (count/% per rule, per load) is published and alerts the owning team or source owner. Quarantined rows are reprocessed after a fix.
**L3:** define an **error budget**: e.g. fail if more than 1% of rows fail, or if *any* row fails a critical rule (missing primary key, negative quantity without a return flag), because publishing partial data would be worse than publishing late. Thresholds come from the business cost of a wrong number.

</details>

### ⚡ Rapid-fire (answer in one breath, then click)

**R1. Cost of `inferSchema=True`?**
<details markdown="1"><summary>Answer</summary>An extra pass over (a sample of) the data, plus type guesses that can change between files.</details>

**R2. What is `_corrupt_record`?**
<details markdown="1"><summary>Answer</summary>With PERMISSIVE mode and that column in the schema, Spark stores the raw text of rows it couldn't parse there.</details>

**R3. `F.lit` is for…?**
<details markdown="1"><summary>Answer</summary>Turning a Python constant into a column expression.</details>

**R4. `F.coalesce(a, b)` vs `df.coalesce(n)`?**
<details markdown="1"><summary>Answer</summary>The function returns the first non-NULL value; the DataFrame method reduces the number of partitions. Same name, unrelated.</details>

**R5. Why DECIMAL for money?**
<details markdown="1"><summary>Answer</summary>DOUBLE can't represent many decimal values exactly, so sums drift; DECIMAL is exact.</details>

## 🏗️ System design (10 min): SD-01 part 3
Read **Wednesday — HOW: the architecture** of [SD-01: nightly sales from 400 stores](../../system-design/SD-01-retail-pos-nightly-batch.md#-wednesday--how-the-architecture-10-min). Guess first, then read.

## 📌 Key takeaways
1. **Explicit schemas in production**; inference is for exploration only.
2. Know the CSV options: **`escape='"'` and `multiLine`** solve most "weird CSV" bugs.
3. Bronze uses **PERMISSIVE + a corrupt-record or rescued-data column**. Never validate parsing with `count()`.
4. **Built-in functions** over UDFs; `&` / `|` with brackets for conditions.
5. NULL comparisons return NULL, so filters can drop rows silently. ANSI mode makes bad casts fail loudly; `try_cast` is the deliberate escape hatch.

## ✅ Checklist
- [ ] Reproduced 2,266 silent NULLs, then fixed them
- [ ] Built `wines_clean` with vintage, country and price band
- [ ] Tried all three bad-record modes and saw the count trap
- [ ] Interview questions aloud · [progress.csv](../../progress.csv)

## 🔗 Go deeper
- Questions: [A7 NULLs](../../../01-data-engineering/interview-prep/questions/A-sql.md), [G1 schema changes](../../../01-data-engineering/interview-prep/questions/G-schema-evolution.md)
- Your course material: `I:\Learning\Spark-Programming-In-Python-master\04-SparkSchemaDemo`, `10-ExploringColumns`; `Databricks-Certified-...\2- ELT with Spark SQL and Python\2.1 - Querying Files.sql`

**Tomorrow:** aggregations, joins (including the ones interviewers love: semi and anti), and Spark SQL. [Day 4 →](day-004-aggregations-joins-spark-sql.md)
