# Databricks notebook source
# MAGIC %md
# MAGIC # Day 1 - Filter and project orders
# MAGIC Use the existing notebook Spark session. Implement the function before running checks.

# COMMAND ----------
from pyspark.sql import DataFrame
from pyspark.sql import functions as F
from pyspark.sql.types import IntegerType, StringType, StructField, StructType

schema = StructType([
    StructField("order_id", IntegerType(), False),
    StructField("customer_id", StringType(), True),
    StructField("amount", IntegerType(), True),
    StructField("status", StringType(), True),
])

orders = spark.createDataFrame([
    (1, "C1", 100, "completed"),
    (2, "C2", 0, "completed"),
    (3, "C3", 50, "pending"),
    (4, "C4", None, "completed"),
    (5, "C5", -10, "completed"),
    (6, "C6", 30, None),
    (7, None, 20, "completed"),
    (1, "C1", 100, "completed"),
], schema)

# COMMAND ----------
def select_valid_orders(df: DataFrame) -> DataFrame:
    """Return completed positive orders, projecting the three required columns.

    Preserve duplicates. Use only DataFrame transformations inside this function.
    """
    raise NotImplementedError("Your turn: implement the Day 1 contract.")

# COMMAND ----------
from collections import Counter

result = select_valid_orders(orders)
assert result.columns == ["order_id", "customer_id", "amount"]
expected = Counter([(1, "C1", 100), (1, "C1", 100), (7, None, 20)])
# collect is used only on this tiny, known fixture, never a production input.
assert Counter(tuple(row) for row in result.collect()) == expected
assert select_valid_orders(spark.createDataFrame([], schema)).count() == 0
print("Day 1 checks passed. Explain the plan and your production tradeoffs.")

# COMMAND ----------
result.explain(mode="formatted")
