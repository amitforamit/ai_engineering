# G. Schema evolution ★★★

[← Question bank](../02-question-bank.md) · Hands-on: Lab 3 exercise 3, `databricks-masterclass\delta_lake\03 Schema Evolution.ipynb`

---

### G1. A producer adds a new column unexpectedly. What happens, and how do you manage schema evolution in production? ★★★

**Short answer:** by default, Delta's **schema enforcement** rejects the write, so the pipeline fails rather than silently corrupting the table. How you handle it depends on the change. Allow *additive* changes automatically (with an alert), capture unexpected fields in a rescue column, and treat breaking changes (renames, type changes, dropped columns) through a contract and versioning.

**Example: what happens:**
```python
new_batch.write.mode("append").saveAsTable("bronze_orders")
# AnalysisException: A schema mismatch detected when writing to the Delta table.
# Table schema: order_id, amount ... Data schema: order_id, amount, coupon_code
```
**Options:**
```python
# 1) Accept additive columns for this write
new_batch.write.mode("append").option("mergeSchema", "true").saveAsTable("bronze_orders")

# 2) Auto Loader: evolve automatically and record unexpected data
(spark.readStream.format("cloudFiles")
   .option("cloudFiles.format", "json")
   .option("cloudFiles.schemaLocation", ".../_schemas/orders")
   .option("cloudFiles.schemaEvolutionMode", "addNewColumns")   # or "rescue"
   .load(".../orders/"))
```
- `addNewColumns`: the stream stops once when a new column appears, updates the stored schema, and continues on restart with the new column.
- `rescue`: the schema never changes; unexpected fields go into a `_rescued_data` JSON column, so nothing is lost.

**A production policy to describe:**

| Change | Handling |
|---|---|
| New nullable column | Allowed in Bronze/Silver automatically; alert the team; add it to Gold deliberately |
| Column type widening (int → bigint) | Allowed with type widening, or handled with an explicit cast |
| Rename / drop / incompatible type | Blocked by the contract; producer announces it; versioned rollout |
| Unknown fields in JSON | Kept in `_rescued_data`; reviewed weekly |

---

### G2. How do you handle schema evolution with Avro, Parquet or JSON? ★★

**Short answer:**
- **Avro:** the schema travels with the data and is managed in a **schema registry** with compatibility rules (backward, forward, full). The registry rejects producers that would break consumers.
- **Parquet:** each file stores its own schema, so files written at different times can differ. Readers merge them (`mergeSchema`), which is costly. Delta on top of Parquet adds enforcement.
- **JSON:** there's no schema at all, so it's inferred. Inference can guess wrong (a field that's sometimes `"12"` and sometimes `12`). Pin an explicit schema in Silver and keep the raw JSON in Bronze.

**Example: Avro backward compatibility:** a v2 schema adds `coupon_code` *with a default* of `null`. Consumers on v2 can read old v1 records (they use the default), so it's backward compatible. Adding a field *without* a default would be rejected by the registry.

---

### G3. A downstream system is failing due to schema changes. How do you manage it? ★

**Short answer:** restore service first (roll back, or give consumers a compatible view), find what changed, then prevent it with data contracts and versioned interfaces.

**Example:**
1. **Contain:** the BI dashboard breaks because `amount` was renamed `order_amount` in Gold. Create a compatibility view: `CREATE VIEW gold.orders_v1 AS SELECT *, order_amount AS amount FROM gold.orders`, and point the dashboard at it.
2. **Diagnose:** `DESCRIBE HISTORY gold.orders` shows the schema-changing commit and the job that made it.
3. **Prevent:**
   - A **data contract**: a YAML file declaring the columns, types and owners of each Gold table, checked in CI. A pull request that renames a column fails the build.
   - Consumers read **views** (`orders_v1`), never physical tables, so the physical schema can change behind a stable interface.
   - **Additive-only** changes in place; breaking changes go to `orders_v2`, with a deprecation date for v1.
