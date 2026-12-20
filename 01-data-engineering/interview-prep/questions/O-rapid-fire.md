# O. Rapid-fire (30 seconds each)

[← Question bank](../02-question-bank.md)

Cover the answer, say yours aloud, then check. Each answer ends with a one-line example.

**1. What makes a write idempotent?**
Running it twice gives the same final state as running it once. Achieved with MERGE on a business key or by atomically replacing the slice being loaded. *Example: `replaceWhere "order_date = '2026-01-15'"` reruns safely; `mode("append")` doesn't.*

**2. RANK vs DENSE_RANK vs ROW_NUMBER?**
For values 300, 250, 250, 200: ROW_NUMBER gives 1, 2, 3, 4 (always unique); RANK gives 1, 2, 2, 4 (gap after a tie); DENSE_RANK gives 1, 2, 2, 3 (no gaps). *Example: dedupe uses ROW_NUMBER; "Nth highest salary" uses DENSE_RANK.*

**3. `repartition` vs `coalesce`?**
`repartition(n)` does a full shuffle and gives evenly sized partitions; it can increase or decrease the count. `coalesce(n)` only merges existing partitions without a shuffle, so it's cheap, but only for decreasing, and sizes may be uneven. *Example: `df.coalesce(1).write.csv(...)` for one small output file; `repartition(200, "customer_id")` before a heavy join.*

**4. What do `OPTIMIZE` and `VACUUM` do?**
`OPTIMIZE` compacts small files into larger ones (and clusters them if clustering is defined). `VACUUM` deletes files no longer referenced by the table and older than the retention period (default 7 days). *Example: after a month of streaming writes, OPTIMIZE takes 40k files down to 300; VACUUM then frees the storage held by the old files.*

**5. What is a watermark?**
A threshold on event time telling a streaming query how long to wait for late data. Windows older than the watermark are finalised and their state is dropped. *Example: `withWatermark("event_time", "10 minutes")` drops an event that is 15 minutes late.*

**6. Why isn't Bronze transformed?**
So the original data is always available to reprocess when logic changes or bugs are found, and so ingestion stays simple and reliable. *Example: a timezone bug in Silver is fixed by rebuilding Silver from untouched Bronze.*

**7. `DROP TABLE` on managed vs external tables?**
Managed: metadata and data files are deleted. External: only the metadata is removed; the files stay at their location. *Example: dropping an external table over `abfss://…/orders` leaves the Parquet files for other tools.*

**8. When does Spark broadcast automatically?**
When it estimates one side of a join is smaller than `spark.sql.autoBroadcastJoinThreshold` (10 MB by default). AQE can also switch to a broadcast join at runtime once actual sizes are known. *Example: a 5 MB country table is broadcast; a 50 MB one needs a hint or a higher threshold.*

**9. What is AQE?**
Adaptive Query Execution re-optimises a query plan while it runs, using real shuffle statistics: it coalesces small partitions, switches join strategies, and splits skewed partitions. *Example: a skewed join with one 20 GB partition is split into 20 tasks of 1 GB each automatically.*

**10. Expectations: warn vs drop vs fail, one use case each.**
Warn: keep the row and record the violation (monitor a suspicious but possible negative amount). Drop: remove the row (lines with no product ID that can't be used anywhere). Fail: stop the pipeline (unknown currency would corrupt every revenue figure).

**11. What is a surrogate key and why use one?**
A system-generated, meaningless key (usually an integer) used instead of the source's business key. It enables SCD Type 2 (several versions of one customer), protects against source keys changing or colliding across systems, and makes joins faster. *Example: customer 'C-1001' has surrogate keys 17 (Pune version) and 52 (Bengaluru version).*

**12. What does `sequence_by` do in `apply_changes`?**
It tells Lakeflow which column defines the true order of changes, so records arriving out of order are applied correctly and the latest change wins. *Example: the 1 June price update arriving after the 5 June one doesn't overwrite the newer price.*

**13. What's the difference between a data lake and a lakehouse?**
A lakehouse is a data lake with a transactional table format (Delta / Iceberg) on top, adding ACID, schema enforcement, MERGE and fast SQL. *Example: the same ADLS storage, but tables can be updated and rolled back.*

**14. What causes a shuffle?**
Any operation that needs rows with the same key on the same partition: `groupBy`, `join` (non-broadcast), `distinct`, `orderBy`, `repartition`. *Example: `df.groupBy("country").count()` shuffles all rows by country.*

**15. How do you make an incremental load handle deletes?**
Use CDC (which emits delete events), soft-delete flags in the source, or a periodic full key comparison between source and target. *Example: a weekly anti join of target keys against source keys finds rows deleted at the source.*
