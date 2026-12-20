# D. Data modelling ★★★

[← Question bank](../02-question-bank.md) · Concepts: [01 §3](../01-concepts-cheatsheet.md#3-modelling-shaping-data-for-use) · Drill: [03_scd2.py](../drills/03_scd2.py)

---

### D1. Explain SCD Type 1 vs Type 2 with a business use case. ★★★

**Short answer:** Type 1 overwrites the old value, so only the current state is kept. Type 2 keeps history by closing the old row and inserting a new version with validity dates. Use Type 2 when the business needs to report "as it was at the time".

**Example:** customer Amit moves from Pune to Bengaluru on 1 February. Finance wants January's sales attributed to Pune.

Type 1 (after the move):

| customer_id | city |
|---|---|
| 1 | Bengaluru |

January's sales now show under Bengaluru, which is wrong for regional reporting.

Type 2 (after the move):

| sk | customer_id | city | valid_from | valid_to | is_current |
|---|---|---|---|---|---|
| 1 | 1 | Pune | 2026-01-01 | 2026-01-31 | false |
| 3 | 1 | Bengaluru | 2026-02-01 | 9999-12-31 | true |

A sale on 20 Jan joins on `sale_date BETWEEN valid_from AND valid_to` to the Pune row. A sale on 15 Feb joins to Bengaluru. This is exactly the output of [drill 3](../drills/03_scd2.py).

**Choosing per column:** the same table can mix both. Correcting a typo in a name is Type 1 (no one needs the typo's history). City, segment and sales manager are Type 2. Some teams add Type 3 (a `previous_city` column) when only the last change matters.

---

### D2. How would you implement SCD Type 2 in Spark, including at high scale? ★★★

**Short answer:** with Delta `MERGE`. Detect changed records by comparing a hash of the tracked columns, close the current version (set `valid_to` and `is_current = false`), and insert the new version, all in one atomic MERGE. In Lakeflow pipelines, `apply_changes(..., stored_as_scd_type=2)` does this for you, including out-of-order updates via `sequence_by`.

**Example: the classic one-statement Delta MERGE.** The trick is to feed the MERGE each changed row *twice*: once to close the old version (it matches) and once with a NULL merge key so it inserts the new version.
```sql
MERGE INTO dim_customer t
USING (
  -- updates: the row used to INSERT the new version (merge_key NULL never matches)
  SELECT NULL AS merge_key, s.* FROM staged_customers s
  JOIN dim_customer d ON d.customer_id = s.customer_id AND d.is_current
  WHERE d.row_hash <> s.row_hash
  UNION ALL
  -- all incoming rows keyed normally: closes changed rows, inserts brand-new customers
  SELECT s.customer_id AS merge_key, s.* FROM staged_customers s
) src
ON t.customer_id = src.merge_key AND t.is_current
WHEN MATCHED AND t.row_hash <> src.row_hash THEN
  UPDATE SET is_current = false, valid_to = src.load_date - INTERVAL 1 DAY
WHEN NOT MATCHED THEN
  INSERT (customer_id, name, city, row_hash, valid_from, valid_to, is_current)
  VALUES (src.customer_id, src.name, src.city, src.row_hash, src.load_date, DATE '9999-12-31', true);
```
`row_hash` is computed in staging, e.g. `sha2(concat_ws('|', name, city), 256)`.

**The Lakeflow way** (what Lab 6 uses):
```python
import dlt
dlt.create_streaming_table("gold_price_history")
dlt.apply_changes(
    target="gold_price_history",
    source="silver_price_updates",
    keys=["name"],
    sequence_by="effective_date",      # orders the changes even when files arrive out of order
    stored_as_scd_type=2)
```

**At high scale (billions of rows):**
- Only MERGE **changed** keys. Compute the changes upstream (CDC, or a hash comparison against current rows) instead of merging full snapshots.
- **Cluster** the dimension on the key (liquid clustering), so MERGE rewrites few files. Enable deletion vectors so updates don't rewrite whole files.
- **Deduplicate the source first:** MERGE fails if two source rows match the same target row.
- Handle **late or out-of-order** changes by sequencing on the source timestamp. A late change may need to be inserted *between* existing versions, which `apply_changes` handles; hand-written MERGE often doesn't.

---

### D3. Explain star schema vs snowflake schema with a real example. ★★

**Short answer:** in a star schema, the fact table links directly to denormalised dimension tables (one join per dimension). In a snowflake schema, the dimensions are normalised into sub-dimensions (more joins, less redundancy). For analytics, star is usually preferred because it's simpler and faster to query.

**Example: retail sales.**
Star:
```
fact_sales ── dim_product (product_name, brand, category, department)
           ── dim_store   (store_name, city, region, country)
           ── dim_date    (date, month, quarter, year)
```
Snowflake:
```
fact_sales ── dim_product ── dim_brand
                          └─ dim_category ── dim_department
           ── dim_store   ── dim_city ── dim_region
```
"Revenue by department and region" needs 3 joins in the star schema and 6 in the snowflake.

**When snowflake makes sense:** very large dimensions with heavily repeated hierarchies, or when sub-dimensions are maintained by different teams and shared. Modern columnar storage compresses the repetition in star dimensions well, which weakens the storage argument for snowflaking.

---

### D4. Explain dimensional modelling and design a sales fact table with product and customer dimensions. ★★

**Short answer:** dimensional modelling organises data into facts (measurable events) and dimensions (descriptive context), with the grain decided first. For sales: grain = one row per order line; foreign keys to date, product and customer; additive measures quantity, unit price, discount and net amount.

**Example design (Kimball's four steps):**
1. **Business process:** order fulfilment.
2. **Grain:** one row per order line.
3. **Dimensions:** `dim_date`, `dim_product` (SCD1), `dim_customer` (SCD2: city and segment change), and optionally `dim_store` / `dim_channel`.
4. **Facts:** `quantity`, `unit_price`, `discount_amount`, `net_amount` (all additive).

```sql
CREATE TABLE fact_sales (
  order_id        STRING,      -- degenerate dimension (no table of its own)
  order_line_no   INT,
  date_key        INT,         -- 20260115
  customer_key    BIGINT,      -- surrogate key: the SCD2 version current on the order date
  product_key     BIGINT,
  quantity        INT,
  unit_price      DECIMAL(12,2),
  discount_amount DECIMAL(12,2),
  net_amount      DECIMAL(12,2)
) CLUSTER BY (date_key);
```
**Details interviewers look for:**
- The fact stores the **surrogate** `customer_key` of the version valid on the order date. That's what makes history correct.
- Order-level amounts (shipping fee) must not be repeated on every line. Allocate them across lines, or keep a separate `fact_order` table.
- Missing customer → `customer_key = -1` (unknown member), not a dropped row.
- Use `DECIMAL` for money, never `FLOAT` (0.1 + 0.2 ≠ 0.3 in floating point).

---

### D5. How would you design a data model for storing large-scale logs that need fast writes and moderately fast reads? ★

**Short answer:** an append-only Delta table with a few promoted columns for filtering (time, service, level) plus the raw payload, clustered on time and service, with small files compacted in the background and old data moved to cheaper storage.

**Example:**
```sql
CREATE TABLE logs (
  event_time  TIMESTAMP,
  event_date  DATE GENERATED ALWAYS AS (CAST(event_time AS DATE)),
  service     STRING,
  level       STRING,           -- INFO / WARN / ERROR
  trace_id    STRING,
  message     STRING,
  payload     STRING            -- raw JSON, parsed only when needed
) CLUSTER BY (event_date, service);
```
**Why each choice:**
- **Append-only** (no updates): the fastest write path, with no MERGE conflicts.
- **Promoted columns:** the filters people actually use (`service = 'payments' AND level = 'ERROR' AND last 24h`) can skip files using column statistics, without parsing JSON.
- **Raw payload:** fields can change without breaking the schema. Parse into a Silver table only for fields you query often.
- **Write path:** micro-batches through a queue. Optimized writes plus auto-compaction prevent millions of tiny files.
- **Retention:** keep 30 days hot and archive older data (or `DELETE` + `VACUUM`) to control cost.
- For point lookups by `trace_id`, add a bloom filter index, or keep a separate search tool (e.g. Elasticsearch) for full-text search.
