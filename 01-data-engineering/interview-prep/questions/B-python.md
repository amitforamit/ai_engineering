# B. Python ★★

[← Question bank](../02-question-bank.md) · Deeper practice: [Python track](../../tracks/python/ROADMAP.md)

---

### B1. Reverse a string without using built-in functions. ★

**Short answer:** walk the string from the last index to the first and build a new string (or swap characters in a list with two pointers).

**Example:**
```python
def reverse(s: str) -> str:
    out = []
    i = len(s) - 1
    while i >= 0:
        out.append(s[i])
        i -= 1
    return "".join(out)

def reverse_two_pointers(s: str) -> str:
    chars = list(s)
    left, right = 0, len(chars) - 1
    while left < right:
        chars[left], chars[right] = chars[right], chars[left]
        left += 1
        right -= 1
    return "".join(chars)

assert reverse("pipeline") == "enilepip"
assert reverse_two_pointers("") == ""
```

**Explanation:** strings are immutable in Python, so `out += c` inside a loop creates a new string each time (potentially O(n²)). Collecting characters in a list and joining once is O(n). In real code you'd write `s[::-1]`. Say so, and say that you avoided it only because the question asked you to.

**Follow-up:** *"Reverse the words, not the characters."* Split on spaces, reverse the list of words, and join: `" ".join(reversed(s.split()))`. Ask what to do about multiple spaces.

---

### B2. Explain list vs tuple vs dictionary, with use cases. ★★

**Short answer:** a **list** is an ordered, mutable sequence. A **tuple** is an ordered, immutable sequence, and because it's immutable it's hashable, so it can be a dict key or set member. A **dict** maps keys to values with average O(1) lookup.

| | list | tuple | dict |
|---|---|---|---|
| Mutable | yes | no | yes |
| Ordered | yes | yes | yes (insertion order) |
| Lookup by | position, O(1) | position, O(1) | key, O(1) average |
| `x in …` | O(n) scan | O(n) scan | O(1) on keys |
| Data engineering use | a batch of records | a composite key, a fixed record | lookup tables, config, grouping |

**Example in a pipeline:**
```python
rows = [("C1", "2026-01-05", 500), ("C1", "2026-01-05", 120), ("C2", "2026-01-06", 80)]  # list of tuples
daily = {}                                  # dict keyed by a tuple (customer, date)
for customer, day, amount in rows:
    key = (customer, day)                   # tuple: hashable, so it can be a key
    daily[key] = daily.get(key, 0) + amount
print(daily)   # {('C1', '2026-01-05'): 620, ('C2', '2026-01-06'): 80}
```
A list can't be a dict key (`TypeError: unhashable type: 'list'`), because its contents could change and break the hash.

**Follow-up:** *"How do you check whether 1 million IDs exist in another list of 1 million?"* Convert one to a **set** first: membership checks become O(1), so the whole job is about 1M operations instead of about 10¹².

---

### B3. Given a nested JSON file, how do you parse and flatten it in PySpark? ★★

**Short answer:** read it with `spark.read.json` (using an explicit schema in production), use dot notation for struct fields, `explode` arrays into rows, and select nested fields into flat columns.

**Example input** (one order per line):
```json
{"order_id": 1, "customer": {"id": "C1", "address": {"city": "Pune"}},
 "items": [{"sku": "A", "qty": 2}, {"sku": "B", "qty": 1}]}
```
**Flattening:**
```python
from pyspark.sql import functions as F

df = spark.read.json("/Volumes/workspace/default/raw/orders.json")

flat = (df
  .withColumn("item", F.explode("items"))           # 1 row per array element
  .select(
      "order_id",
      F.col("customer.id").alias("customer_id"),     # struct → column
      F.col("customer.address.city").alias("city"),
      F.col("item.sku").alias("sku"),
      F.col("item.qty").alias("qty")))
```
**Output:**

| order_id | customer_id | city | sku | qty |
|---|---|---|---|---|
| 1 | C1 | Pune | A | 2 |
| 1 | C1 | Pune | B | 1 |

**Explanation and pitfalls:**
- `explode` drops rows whose array is empty or NULL. Use `explode_outer` to keep the order with NULL item fields.
- Exploding two arrays one after the other creates a cross product (2 items × 3 payments = 6 rows). Explode one, or use `arrays_zip` when the arrays are aligned.
- Schema inference reads the whole file and may guess wrong types. In production, pass a `StructType` schema, or use Auto Loader with schema hints.
- **Unknown depth:** write a recursive function that walks `df.schema` and, for every `StructType` field, selects `col("a.b").alias("a_b")`, repeating until no structs remain.
