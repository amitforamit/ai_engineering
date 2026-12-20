# F. Delta Lake / lakehouse ★★★

[← Question bank](../02-question-bank.md) · Deep dive: [04 §6–7](../04-spark-delta-performance.md) · Hands-on: `I:\Learning\databricks-masterclass\delta_lake\` notebooks 00–09

---

### F1. What is Delta Lake and why is it better than plain Parquet? ★★★

**Short answer:** Delta Lake is Parquet data files plus a transaction log (`_delta_log`). The log turns a folder of files into a reliable table: ACID transactions, UPDATE/DELETE/MERGE, schema enforcement and evolution, time travel, and file-level statistics for data skipping.

**Example: what goes wrong without Delta:**
1. A job writing 100 Parquet files crashes after file 60. Readers now see 60% of the new data mixed with the old. With Delta, the commit file is written only after all 100 files succeed, so readers see all of it or none of it.
2. GDPR asks you to delete one customer. Plain Parquet has no `DELETE`: you'd rewrite whole folders by hand. Delta: `DELETE FROM customers WHERE customer_id = 42`.
3. A bad job overwrote yesterday's data. Plain Parquet: it's gone. Delta: `RESTORE TABLE orders TO VERSION AS OF 41`.

**How the log works (simplified):**
```
_delta_log/00000000000000000041.json
  {"add": {"path": "part-0007.parquet", "stats": {"numRecords": 50000, "minValues": {"order_date": "2026-01-15"}, ...}}}
  {"remove": {"path": "part-0003.parquet"}}
  {"commitInfo": {"operation": "MERGE", ...}}
```
A reader works out the current table by replaying the log (with periodic checkpoints that summarise it). Writers use **optimistic concurrency**: if two writers touch the same files, one commit fails and retries.

**Follow-up:** *"Delta vs Iceberg?"* Both are open table formats with the same core idea (metadata over Parquet). Delta is native to Databricks. Iceberg has broad engine support (Snowflake, Athena, Trino). Databricks' UniForm lets a Delta table also be read as Iceberg.

---

### F2. Your billion-row Delta table is slow even though the query returns 10 rows. Why, and how do you fix it? ★★

**Short answer:** it's reading thousands of files to find those 10 rows, because the file layout doesn't let Delta skip files. Fix the layout: cluster on the filter column (`CLUSTER BY`), run `OPTIMIZE`, make sure the column has statistics, and keep the filter sargable.

**Example:**
```sql
SELECT * FROM events WHERE event_time BETWEEN :start AND :end;   -- returns 10 rows, takes 4 minutes
```
The query profile shows **10,000 files read, 0 pruned**. Each file contains a random mix of timestamps (data was appended in arrival order from many sources), so every file's min/max range overlaps the filter.

**Fix:**
```sql
ALTER TABLE catalog.schema.events CLUSTER BY (event_time);
OPTIMIZE catalog.schema.events;     -- rewrites files so each covers a narrow event_time range
```
After this, the profile shows **10,000 files total, 9,985 pruned**, and the query takes 3 seconds.

**Three more checks:**
1. **Statistics coverage:** Delta collects min/max for the first 32 columns by default. If `event_time` is column 40, there are no stats to skip with. Reorder the columns, or set `delta.dataSkippingNumIndexedCols`.
2. **Sargable filters:** `WHERE CAST(event_time AS DATE) = '2026-01-15'` may prevent skipping. Prefer `WHERE event_time >= '2026-01-15' AND event_time < '2026-01-16'`.
3. **Small files:** many tiny files cost a lot even with pruning. `OPTIMIZE` also compacts them.

---

### F3. Does turning on Photon fix a slow Delta table? ★

**Short answer:** no. Photon makes *compute* faster (a vectorised C++ engine), but if the bottleneck is file layout (tiny files, no pruning, full-table MERGE), Photon just reads the same unnecessary data faster, and at a higher price per hour.

**Example:** a MERGE takes 40 minutes because the target isn't clustered on the merge key, so every run rewrites 80% of the table's files. Photon might cut it to 25 minutes at a higher DBU rate. Clustering on the key and adding the date to the `ON` clause cuts it to 3 minutes without Photon.

**When Photon *does* help:** heavy CPU work on well-organised data, such as large aggregations, joins and string processing in SQL or DataFrames. Fix storage first, then let compute multiply the gains.

---

### F4. What is the difference between managed and external tables? ★★

**Short answer:** for a **managed** table, the platform owns both metadata and data files: `DROP TABLE` deletes the files too. For an **external** table, you own the storage location and the catalog only stores metadata: `DROP TABLE` removes the definition and leaves the files.

**Example (Unity Catalog):**
```sql
-- Managed: files go to the schema's managed storage
CREATE TABLE workspace.default.orders (id BIGINT, amount DECIMAL(12,2));

-- External: you choose the path (must be an approved external location)
CREATE TABLE workspace.default.orders_ext (id BIGINT, amount DECIMAL(12,2))
LOCATION 'abfss://lake@myaccount.dfs.core.windows.net/sales/orders';
```
**When to use which:**
- **Managed (the default choice):** the platform can optimise it automatically (predictive optimisation, auto-compaction), and governance is simpler.
- **External:** data shared with other engines that read the path directly, data whose lifecycle is controlled outside Databricks, or migration scenarios where the files already exist.

**Follow-up:** *"Someone dropped an external table. Is the data lost?"* No. The files are still at the location, so recreate the table pointing to it. For a managed table, Unity Catalog allows `UNDROP` within a retention window.

---

### F5. Explain time travel and how you'd recover from a bad write. ★

**Short answer:** every Delta commit creates a new table version, and old versions stay readable until `VACUUM` removes their files. You can query an old version, compare it, and `RESTORE` the table to it.

**Example recovery:**
```sql
DESCRIBE HISTORY sales.fact_orders;
-- version 42  2026-01-16 02:10  MERGE   (the bad run: wrong currency conversion)
-- version 41  2026-01-15 02:05  MERGE   (last good run)

-- check the difference before acting
SELECT SUM(amount) FROM sales.fact_orders VERSION AS OF 41;
SELECT SUM(amount) FROM sales.fact_orders;   -- current (version 42)

RESTORE TABLE sales.fact_orders TO VERSION AS OF 41;
```
Then fix the code and rerun the job for that day. If the write is idempotent, the rerun produces the correct version 44.

**Limits:** `VACUUM` deletes files no longer referenced and older than the retention period (7 days by default), and after that you can't travel back beyond it. Time travel isn't a backup strategy for long-term retention.
