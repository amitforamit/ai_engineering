# Day 1: DataFrames and lazy evaluation

Goal: write a small DataFrame transformation and explain its execution without confusing Spark with local Python.

## Prerequisites and business context

You should recognize Python function calls and table rows/columns. A schema specifies column names, data types, and nullability. A null means an absent or unknown value; it is not the number zero or an empty string. Today's fictional reporting step accepts completed orders with positive amounts. It does not calculate revenue or deduplicate business events.

A distributed dataset can be processed in partitions, which are units of divided data. Tasks process partitions during execution. Do not infer the number of partitions from the number of rows in the sample.

## Complete worked example: a different filter

In a Databricks Python notebook with attached Spark-capable compute, run:

```python
from pyspark.sql import functions as F

customers = spark.createDataFrame(
    [("C1", "active"), ("C2", "inactive"), ("C3", None)],
    "customer_id string, account_status string",
)
active_ids = (
    customers
    .filter(F.col("account_status") == "active")
    .select("customer_id")
)
active_ids.show()
active_ids.explain(mode="formatted")
```

Expected data from `show()` is one column, `customer_id`, containing `C1`. Display borders and plan text can differ by runtime.

1. Importing `F` gives a short name for Spark SQL functions.
2. The explicit schema declares two string columns. The tiny Python list is teaching input, not a scalable production ingestion method.
3. `F.col("account_status")` constructs a column expression; it does not fetch that column into a Python list.
4. The comparison describes a condition. A filter retains rows whose condition evaluates to true. For the null status, the comparison is unknown/null, so that row is not retained.
5. `select` describes the output columns. These expressions construct a new DataFrame plan without changing the original DataFrame definition.
6. `show` requests a display of results. Spark can optimize and execute the work needed for the request; it need not materialize every intermediate dataset.
7. `explain` displays planning information. Look for the filter and selected column, allowing for optimizer changes. It does not provide measured runtime performance by itself.

## All steps to run the learner exercise

1. Confirm you can access a Databricks workspace and permitted Python/Spark compute. Starting compute may incur cost under your workspace's billing arrangement; use your approved environment.
2. Record the runtime, Spark version, and compute type in `../PROGRESS.md`. If no environment is available, do the written prediction and ask for environment-specific setup help.
3. In your workspace, use its notebook/file import option to import `databricks_pyspark_learning/exercises/day_01.py` as a Python notebook. Interface labels can vary. The source contains Databricks cell separators.
4. Attach the notebook to your permitted compute. Run the setup cell defining imports, schema, and `orders`. A notebook Spark session named `spark` should be available.
5. Implement `select_valid_orders` in the next cell, then execute that cell. Defining the function does not run its body.
6. Run the checks cell. Until implementation, its function call raises `NotImplementedError`. After implementation, expect `Day 1 checks passed. Explain the plan and your production tradeoffs.`
7. Run the final `explain` cell. Identify the relevant operators; do not memorize a plan string from another runtime.
8. Record your observations. Stop or detach compute according to your workspace's normal practice when finished.

Expected output records are `(1, "C1", 100)` twice and `(7, None, 20)` once. Duplicate orders remain because the contract requests filtering, not deduplication. The null customer ID remains because only amount and status are filtered. No output order is guaranteed.

## Troubleshooting and interview reasoning

- `NameError: spark`: check that you are running in the intended Spark notebook session rather than ordinary local Python.
- `ModuleNotFoundError: pyspark`: the selected interpreter is not configured for Spark. Use the intended workspace environment; do not install packages blindly into an unrelated interpreter.
- Column boolean errors: use parenthesized comparisons joined with `&` or `|`; Python `and`/`or` attempt local boolean evaluation.
- Wrong duplicate count: compare row multiplicities, not only a set of distinct rows.
- Unexpected ordering: explicit sorting is a separate requirement and can add work.

Sample interview answer: "A DataFrame transformation builds a query plan. When I request results, Spark plans and executes the necessary distributed work. I use built-in column expressions so Spark can reason about the computation. I inspect plans and execution metrics before making tuning claims, and I avoid bringing an unbounded dataset into driver memory with collect."

These snippets are teaching examples. Notebook execution must be verified in your environment; syntax checking alone does not validate Spark behavior or permissions.

## Minutes 0-5: baseline

Answer before running code:

1. How does a Spark DataFrame differ from a Python list?
2. What responsibilities do the driver and executors have?
3. Does assigning `filtered = df.filter(...)` immediately process every row?

Do not worry if these are new. Your answers tell us where to begin.

## Minutes 5-12: concept

A Spark DataFrame represents tabular data with a schema and a query plan. Transformations such as `filter` and `select` build a plan. Actions such as `count`, `show`, or `collect` request results and trigger computation as needed. DataFrame variables do not mean all rows are stored in your Python process.

In conventional cluster execution, the driver coordinates work and executors process distributed tasks. The physical plan and runtime determine execution details. Reading metadata or inferring schemas can perform work before your final action, so "nothing ever runs before an action" is too broad.

`explain()` displays a plan; it is not the same as retrieving the dataset's rows. Do not assume one action always means exactly one job or that a particular source-code line always creates a fixed number of stages. Inspect evidence.

## Minutes 12-25: exercise

Import `../exercises/day_01.py` as a Databricks Python notebook. Run the setup cell, implement `select_valid_orders`, then run the checks.

Contract:

- Input columns: `order_id` (integer), `customer_id` (string), `amount` (integer), `status` (string).
- Keep records where `status` is exactly `completed` and `amount` is strictly positive.
- Exclude null amounts and null statuses through the filter condition.
- Return only `order_id`, `customer_id`, and `amount`, in that column order.
- Preserve duplicate records. Do not impose row ordering.
- Use DataFrame expressions; do not collect input or convert it to pandas.
- Do not call an action inside your transformation function.

After checks pass, run `result.explain(mode="formatted")`. Identify the filter and projection if they appear as separate operators; optimizations may change how the plan is displayed.

Hint only if needed: import `pyspark.sql.functions as F`, build comparisons with `F.col`, and combine conditions with `&` using parentheses. Python `and` is not a substitute for Spark column expressions.

## Minutes 25-30: interview explanation

1. Which lines define transformations and which request results?
2. Why is `collect()` acceptable in this tiny fixture check but risky for a large dataset?
3. Why does the check compare rows without relying on their order?
4. What changes if the source contains billions of records? Consider source scans, partitioning, filter pushdown, and the eventual write; do not assume this tiny example proves production performance.
5. Does defining a DataFrame variable automatically cache its contents?

Record your attempt, evidence, and remaining questions in `../PROGRESS.md`. We will review your explanation before moving to Day 2.

## Official references

- [Apache Spark programming guide: transformations and actions](https://spark.apache.org/docs/latest/rdd-programming-guide.html) - conceptual foundation; examples on this page use RDDs.
- [PySpark DataFrame API](https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/dataframe.html) - look up filter, select, collect, and explain; select documentation matching your runtime.
- [Databricks notebook compute and predefined variables](https://docs.databricks.com/aws/en/notebooks/notebook-compute) - includes the notebook `spark` session; this link is the AWS documentation variant.
