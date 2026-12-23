# Day 5 — Delta Lake fundamentals

| | |
|---|---|
| **Phase · Week** | 1 · Week 1: Foundations |
| **Time** | 60 min |
| **You'll need** | `workspace.default.wines_clean` (Day 3) |
| **By the end you can** | Explain what Delta adds to Parquet and how the transaction log works · use write modes correctly · run UPDATE, DELETE and MERGE · read table history and time-travel · restore a table · explain schema enforcement |

[← Day 4](day-004-aggregations-joins-spark-sql.md) · [Syllabus](../../SYLLABUS.md) · [Day 6 →](day-006-mini-project-medallion-v0.md)

---

## 🔁 Warm-up (5 min)

**1. A join doubled your revenue. What's the first thing you check?**
<details markdown="1"><summary>Answer</summary>Whether the join key is unique on the side that should be unique: `groupBy(key).count().filter("count > 1")`. Duplicate keys cause fan-out.</details>

**2. What does a left anti join return?**
<details markdown="1"><summary>Answer</summary>Rows from the left side with no match on the right, using only the left's columns. Typical uses: orphan records, customers who never ordered.</details>

**3. Why can `countDistinct` be expensive on huge tables, and what's the alternative?**
<details markdown="1"><summary>Answer</summary>It has to shuffle every distinct value to count it exactly. `approx_count_distinct` (HyperLogLog) uses small fixed memory, with ~1–5% error.</details>

---

## 📖 Learn (20 min)

### 1. Why plain Parquet isn't enough

Parquet is an excellent *file* format (columnar, compressed, with statistics), but a folder of Parquet files isn't a reliable *table*:

| Problem with a plain folder of files | What goes wrong in practice |
|---|---|
| **No atomic writes** | A job writes 60 of 100 files, then crashes. Readers see a half-written table |
| **No updates or deletes** | GDPR asks you to delete one customer: you must rewrite whole folders by hand |
| **No isolation** | A reader listing files while a writer adds and removes them sees an inconsistent mix |
| **No schema enforcement** | A job appends files with a different schema; readers break later |
| **No history** | A bad overwrite destroys yesterday's data for good |
| **Slow listing** | Finding which files form the table means listing millions of objects |

**Delta Lake** solves all of these with a **transaction log**, and is the default table format on Databricks. Every table you've created this week is already Delta.

---

### 2. How the transaction log works

A Delta table is a folder like:
```
wines_delta/
├── _delta_log/
│   ├── 00000000000000000000.json      ← version 0 (CREATE)
│   ├── 00000000000000000001.json      ← version 1 (UPDATE)
│   ├── 00000000000000000002.json      ← version 2 (DELETE)
│   └── 00000000000000000010.checkpoint.parquet   ← periodic summary for fast reads
├── part-00000-....snappy.parquet
├── part-00001-....snappy.parquet
└── ...
```
Each commit file lists **actions**:
```json
{"commitInfo": {"operation": "UPDATE", "operationParameters": {"predicate": "..."}, ...}}
{"remove": {"path": "part-00000-aaa.snappy.parquet", ...}}
{"add":    {"path": "part-00000-bbb.snappy.parquet", "stats": "{\"numRecords\": 5473, \"minValues\": {...}, \"maxValues\": {...}}"}}
```

**How each guarantee is achieved:**

| Guarantee | How |
|---|---|
| **Atomicity** (all or nothing) | Data files are written first. The commit JSON is written last, in a single atomic step. A crash before the commit leaves orphan files that no reader ever sees |
| **Consistency / isolation** | A reader picks a version and reads exactly the files that version lists. Concurrent writers use *optimistic concurrency*: each tries to create the next version number; if two writers conflict on the same data, one fails with a conflict error and retries |
| **Durability** | Committed files live in durable object storage |
| **Time travel** | Old versions' file lists remain in the log; their files stay until `VACUUM` deletes them |
| **Fast queries** | Per-file **statistics** (row count, min/max of columns) let queries skip files (Week 4) |

**Important consequence: Delta never modifies a file in place.** An `UPDATE` of one row rewrites the *whole Parquet file* containing it: the old file is "removed" in the log and a new one "added". (Deletion vectors, covered in Week 5, soften this by marking rows as deleted instead of rewriting the file.)

---

### 3. Writing data: save modes

```python
df.write.mode("append").saveAsTable("t")      # add rows
df.write.mode("overwrite").saveAsTable("t")   # replace ALL data (new version; old one still in history)
df.write.mode("error").saveAsTable("t")       # default: fail if the table exists
df.write.mode("ignore").saveAsTable("t")      # do nothing if the table exists
```
SQL equivalents: `INSERT INTO` (append), `INSERT OVERWRITE` / `CREATE OR REPLACE TABLE … AS` (overwrite).

**Selective overwrite:** replace only a slice, atomically:
```python
df.write.mode("overwrite").option("replaceWhere", "load_date = '2026-01-15'").saveAsTable("t")
```
This is the basis of idempotent daily loads (Day 6, and the "revenue +40%" interview question). Two details interviewers like: without `replaceWhere`, `mode("overwrite")` replaces the **whole table** (every other date is gone from the current version, recoverable only by time travel); and every row you write must match the condition. A row for `2026-01-16` in that DataFrame fails the write with `DELTA_REPLACE_WHERE_MISMATCH`, which protects other dates from being changed by mistake.

> **Common mistake:** using `append` for a daily job. If it reruns after a failure, the day's rows are added twice. `overwrite` with `replaceWhere` (or MERGE) makes reruns safe.

---

### 4. Changing data: UPDATE, DELETE, MERGE

```sql
UPDATE wines_delta SET price = price * 1.10 WHERE region LIKE '%Bordeaux%';
DELETE FROM wines_delta WHERE rating < 88;
INSERT INTO wines_delta VALUES (...);
```
**MERGE** (upsert) is the workhorse of data engineering. It applies a batch of changes in one atomic statement:
```sql
MERGE INTO wines_delta AS t
USING price_changes AS s
ON t.name = s.name
WHEN MATCHED THEN UPDATE SET t.price = s.new_price
WHEN NOT MATCHED THEN INSERT (name, region, variety, rating, price)
                      VALUES (s.name, s.region, s.variety, s.rating, s.new_price);
```
- **WHEN MATCHED:** a row with that key exists, so update it (or delete it, with `THEN DELETE`).
- **WHEN NOT MATCHED:** a new key, so insert it.
- **WHEN NOT MATCHED BY SOURCE:** a target row missing from the source, so delete or flag it (useful for full syncs).

**Rule:** each target row may match **at most one** source row. If the source has duplicate keys, MERGE fails with an error that multiple source rows matched the same target row. Deduplicate the source first. (Duplicates on the *target* side are allowed; each matching target row gets updated, which is usually a sign of a data problem anyway.)

---

### 5. History, time travel and restore

```sql
DESCRIBE HISTORY wines_delta;
```
returns one row per version, with columns including `version`, `timestamp`, `userName`, `operation` (CREATE TABLE AS SELECT, UPDATE, DELETE, WRITE, MERGE…), `operationParameters` (e.g. the predicate) and `operationMetrics` (e.g. `numUpdatedRows`, `numDeletedRows`, `numTargetRowsInserted`).

**Time travel:**
```sql
SELECT COUNT(*) FROM wines_delta VERSION AS OF 0;
SELECT COUNT(*) FROM wines_delta TIMESTAMP AS OF '2026-12-21 10:00:00';
```
**Restore:**
```sql
RESTORE TABLE wines_delta TO VERSION AS OF 1;
```
`RESTORE` doesn't delete history. It creates a *new* version whose contents equal version 1, so you can even undo a restore.

**Retention:** old files are deleted by `VACUUM` once they're older than the retention period (default **7 days**). After that, you can't travel back further. Time travel is an operational safety net, not a long-term backup or audit archive.

---

### 6. Schema enforcement and evolution

Delta **rejects writes whose schema doesn't match** the table. That's *enforcement*:
```python
extra = spark.createDataFrame([("X", 1.0, "promo")], "name STRING, price DOUBLE, campaign STRING")
extra.write.mode("append").saveAsTable("workspace.default.wines_delta")
# AnalysisException: [DELTA_METADATA_MISMATCH] / schema mismatch ... 'campaign'
```
When a new column is **intended**, allow *evolution* explicitly:
```python
extra.write.mode("append").option("mergeSchema", "true").saveAsTable("...")
```
Existing rows get NULL in the new column. Renames, drops and type changes need more care (column mapping, type widening: Week 5).

> **Why this matters:** without enforcement, one upstream change silently corrupts a table that 20 dashboards depend on. With it, the pipeline fails loudly, and you decide.

---

## 🛠️ Hands-on (25 min)

Use a **SQL** notebook `day05_delta` (Python cells marked).

### Step 1 — Create a Delta table (version 0)
```sql
CREATE OR REPLACE TABLE workspace.default.wines_delta AS
SELECT name, region, variety, rating, price
FROM workspace.default.wines_clean
WHERE country = 'France' AND variety = 'Red Wine';

SELECT COUNT(*) AS rows, ROUND(AVG(price), 2) AS avg_price FROM workspace.default.wines_delta;
```
**Expected:** **5,473** rows; average price **83.38**.

### Step 2 — Make four changes (versions 1–4)
```sql
-- v1: Bordeaux prices +10%
UPDATE workspace.default.wines_delta
SET price = ROUND(price * 1.10, 2)
WHERE region LIKE '%Bordeaux%';

-- v2: remove low-rated wines
DELETE FROM workspace.default.wines_delta WHERE rating < 88;

-- v3: add a new wine
INSERT INTO workspace.default.wines_delta
VALUES ('Chateau Exemple Rouge 2020', 'Bordeaux, France', 'Red Wine', 90.0, 24.99);

-- v4: upsert price changes (2 existing wines + 1 new)
CREATE OR REPLACE TEMP VIEW price_changes AS
SELECT * FROM VALUES
  ('Agly Brothers Cotes du Roussillon 2003',       'Côtes du Roussillon, Roussillon, South of France, France', 'Red Wine', 92.0, 24.50),
  ('Alain Brumont Chateau Bouscasse Madiran 2011', 'Southwest, France',                                       'Red Wine', 92.0, 29.99),
  ('Domaine Nouveau Cahors 2021',                  'Cahors, Southwest, France',                               'Red Wine', 89.0, 18.00)
AS v(name, region, variety, rating, new_price);

MERGE INTO workspace.default.wines_delta AS t
USING price_changes AS s
ON t.name = s.name
WHEN MATCHED THEN UPDATE SET t.price = s.new_price
WHEN NOT MATCHED THEN INSERT (name, region, variety, rating, price)
                      VALUES (s.name, s.region, s.variety, s.rating, s.new_price);
```
**Expected along the way:** v1 updates **2,493** rows; v2 deletes **53**; v4 updates **2** and inserts **1** (if the two names are unique in your table, which they should be).

### Step 3 — Read the history (5 min)
```sql
DESCRIBE HISTORY workspace.default.wines_delta;
```
Find versions **0 → 4**, and in `operationMetrics` confirm: `numUpdatedRows = 2493` (v1), `numDeletedRows = 53` (v2), `numOutputRows = 1` (v3), `numTargetRowsUpdated = 2, numTargetRowsInserted = 1` (v4).

Now the row counts per version:
```sql
SELECT 'v0' AS version, COUNT(*) AS rows FROM workspace.default.wines_delta VERSION AS OF 0
UNION ALL SELECT 'v2', COUNT(*) FROM workspace.default.wines_delta VERSION AS OF 2
UNION ALL SELECT 'now', COUNT(*) FROM workspace.default.wines_delta;
```
**Expected:** v0 = **5,473** · v2 = **5,420** · now = **5,422** (5,420 + 1 insert + 1 merged insert).

### Step 4 — "Oops": recover from a bad write (5 min)
Simulate a mistake:
```sql
UPDATE workspace.default.wines_delta SET price = 0;      -- v5: someone forgot the WHERE clause!
SELECT ROUND(AVG(price), 2) FROM workspace.default.wines_delta;  -- 0.00
```
Recover it **without** reloading from source:

<details markdown="1"><summary>Solution</summary>

```sql
DESCRIBE HISTORY workspace.default.wines_delta;            -- the bad UPDATE is version 5
SELECT ROUND(AVG(price), 2) FROM workspace.default.wines_delta VERSION AS OF 4;   -- check v4 is good
RESTORE TABLE workspace.default.wines_delta TO VERSION AS OF 4;
SELECT ROUND(AVG(price), 2) FROM workspace.default.wines_delta;   -- back to normal
DESCRIBE HISTORY workspace.default.wines_delta;            -- v6 = RESTORE; v5 is still in history
```
This is the real incident playbook: find the bad version in the history, verify the previous one, restore, and note that the restore itself is recorded as a version.
</details>

### Step 5 — Schema enforcement (Python cell, 3 min)
```python
# Same columns and types as the table, plus one new column: campaign
extra = spark.sql("""
  SELECT 'Test Wine 2022' AS name, 'Bordeaux, France' AS region, 'Red Wine' AS variety,
         CAST(88.0 AS DOUBLE) AS rating, CAST(15.00 AS DECIMAL(10,2)) AS price,
         'summer_promo' AS campaign""")

try:
    extra.write.mode("append").saveAsTable("workspace.default.wines_delta")
except Exception as e:
    print("Rejected:", str(e)[:200])

extra.write.mode("append").option("mergeSchema", "true").saveAsTable("workspace.default.wines_delta")
display(spark.sql("SELECT name, price, campaign FROM workspace.default.wines_delta WHERE campaign IS NOT NULL"))
```
**Expected:** the first write is rejected with a schema-mismatch error; with `mergeSchema` it succeeds, and the table gains a `campaign` column (NULL for all old rows).

### Step 6 — Look at the files (optional, 2 min)
```sql
DESCRIBE DETAIL workspace.default.wines_delta;
```
Note `numFiles`, and the version-related details. Compare `numFiles` before and after an UPDATE in a fresh table: rewriting whole files is how Delta updates work.

---

## 🎯 Interview questions (10 min)

### 🟢 Easy

**E1. What is Delta Lake?**
<details markdown="1"><summary>Model answer</summary>An open-source table format that stores data as Parquet files plus a transaction log (`_delta_log`). The log adds ACID transactions, UPDATE/DELETE/MERGE, schema enforcement and evolution, time travel, and file-level statistics for data skipping. It's the default table format on Databricks.</details>

**E2. What does `DESCRIBE HISTORY` show?**
<details markdown="1"><summary>Model answer</summary>One row per table version: version number, timestamp, user, operation (WRITE, UPDATE, DELETE, MERGE, OPTIMIZE, RESTORE…), its parameters (like the predicate), and metrics (rows updated, inserted, deleted, files added and removed). It's the first place to look when investigating "who changed this table and when".</details>

**E3. What's the difference between append and overwrite modes?**
<details markdown="1"><summary>Model answer</summary>Append adds the new rows to the existing data. Overwrite replaces all the table's data with the new data, as a new version (the old data stays available through time travel until vacuumed). `replaceWhere` with overwrite replaces only the rows matching a condition, e.g. one date.</details>

### 🟡 Medium

**M1. How does time travel work, and what limits it?**
<details markdown="1"><summary>Model answer</summary>Each version in the transaction log records which data files make up the table. Querying `VERSION AS OF n` or `TIMESTAMP AS OF t` reads that version's file list. Old files remain until `VACUUM` deletes unreferenced files older than the retention period (7 days by default), so you can't travel back past the vacuum horizon. Log retention also limits how far back the history goes. It's for recovery, auditing recent changes and reproducing results, not long-term archiving.</details>

**M2. Explain MERGE and a common error it throws.**
<details markdown="1"><summary>Model answer</summary>MERGE applies inserts, updates and deletes from a source to a target in one atomic transaction, based on a match condition: WHEN MATCHED → update/delete; WHEN NOT MATCHED → insert; WHEN NOT MATCHED BY SOURCE → delete/flag target rows absent from the source. A common error: multiple source rows match the same target row, i.e. duplicate keys in the source batch. Fix it by deduplicating the source first, e.g. keep the latest record per key with `row_number`.</details>

**M3. What is schema enforcement and how do you allow a new column?**
<details markdown="1"><summary>Model answer</summary>Delta checks every write against the table schema and rejects mismatches (unknown columns, incompatible types), so bad data can't silently corrupt the table. To add an intended new column, use `.option("mergeSchema", "true")` on the write (or `ALTER TABLE ADD COLUMN`); existing rows get NULL in it. Renames and drops need column mapping; type changes need type widening or a rewrite.</details>

### 🔴 Hard

**H1. How does Delta guarantee atomicity when writing many files to object storage, which has no transactions?**
<details markdown="1"><summary>Model answer</summary>Data files are written first, under unique names; they're invisible because no committed log entry references them yet. Then the writer creates the next commit file (`000…N.json`) in a single operation that fails if that version already exists (a put-if-absent / mutual-exclusion guarantee; Databricks coordinates this on stores that lack it natively). Readers only see files referenced by committed versions, so either the commit exists and all its files are visible, or it doesn't and none are. Leftover files from failed writes are removed later by VACUUM.</details>

**H2. Two jobs write to the same Delta table at the same time. What happens?**
<details markdown="1"><summary>Model answer</summary>Delta uses optimistic concurrency control. Both read the latest version, write their data files, and try to commit version N+1. The first succeeds. The second detects that a newer version exists and checks whether the two transactions conflict, e.g. both modified the same files or partitions, or one deleted files the other read. If they don't conflict (say, both are blind appends), it retries as N+2 automatically. If they do, it fails with a concurrent-modification exception (such as ConcurrentAppendException or ConcurrentDeleteReadException). Mitigations: have writers touch disjoint data (partition predicates in MERGE conditions), serialise conflicting jobs (concurrency 1), use retries, and rely on row-level concurrency where available.</details>

### 🧩 Tricky scenario

**T1. Someone ran `UPDATE orders SET status = 'cancelled'` without a WHERE clause on a production table 30 minutes ago. Dashboards now show 100% cancellations. What do you do, step by step?**
<details markdown="1"><summary>Model answer</summary>(1) **Contain:** pause downstream jobs that read `orders`, so the bad data doesn't spread into aggregates, and tell stakeholders. (2) **Find the bad version:** `DESCRIBE HISTORY orders` shows the UPDATE, its user and timestamp, say version 812. (3) **Check whether anything legitimate came after it:** if other writes happened after 812, a plain restore would lose them, so you'd instead MERGE the correct `status` values from `VERSION AS OF 811` back into the current table for the affected rows. (4) **Verify:** compare counts and status distribution between version 811 and what you're about to restore. (5) **Restore:** `RESTORE TABLE orders TO VERSION AS OF 811` (if nothing came after), which is recorded as a new version. (6) **Re-run downstream jobs** for the affected period (they should be idempotent). (7) **Prevent:** restrict direct UPDATE rights on production tables to pipelines (Unity Catalog grants), require changes through reviewed jobs, and alert on large UPDATE/DELETE metrics in the history.</details>

---

## 🎯 Interview drill+ (extra practice)
**How to use:** in today's 10-minute interview slot, do the questions above plus **any 3** from here. Finish the rest on Day 7 or in the Week 14 interview sprint. Say each answer out loud before opening it. In a real interview, *how you reason* scores as much as the final answer.

**What interviewers are really testing today:** Delta internals and operations: what the log does, what time travel and VACUUM really do to storage, and how you'd recover or handle concurrency in production.

### 🧩 Tricky scenarios
**S1. A table that gets small appends every 5 minutes has become slow to query after 3 months. Why, and what do you do?**
<details markdown="1"><summary>Model answer</summary>

**Small files**: every append writes new files, so there are now tens of thousands of tiny files; reads spend their time listing/opening files and the log grows. Fix: `OPTIMIZE` (compaction), enable **auto compaction** and **optimized writes**, consider liquid clustering for data skipping, and schedule maintenance. Predictive optimisation can run this automatically for UC managed tables.

</details>

**S2. Someone ran `VACUUM t RETAIN 0 HOURS` to save storage. What can go wrong?**
<details markdown="1"><summary>Model answer</summary>

VACUUM deletes data files no longer referenced by recent versions. With 0 hours: **time travel to older versions breaks**, and long-running readers or writers using an older snapshot can fail because their files vanish. That's why Delta blocks retention below the default safety threshold (7 days) unless you disable `retentionDurationCheck`. Keep the default unless you have a concrete reason.

</details>

**S3. A downstream team wants only the rows that *changed* in your Silver table each day, including deletes. How do you give it to them?**
<details markdown="1"><summary>Model answer</summary>

Enable **Change Data Feed** on the table (`delta.enableChangeDataFeed = true`). Consumers read changes between versions or timestamps with `table_changes('t', start)` or `readChangeFeed`, getting `_change_type` (insert, update_preimage, update_postimage, delete) plus commit version/timestamp. Much cheaper and more correct than diffing full snapshots.

</details>

### 🔍 Predict the output / spot the problem
**P1. A table is at version 4. You run `RESTORE TABLE t TO VERSION AS OF 2`. What is the version number now, and can you still read version 4?**
<details markdown="1"><summary>Model answer</summary>

The restore is itself a new commit, **version 5**, whose content equals version 2. History isn't rewritten, so you can still time travel to version 4 (until VACUUM removes its files). That's why RESTORE is safe to 'undo'.

</details>

**P2. Spot the problem: a new DataFrame with one extra column, written with `df.write.mode('overwrite').saveAsTable('orders')`.**
<details markdown="1"><summary>Model answer</summary>

Delta's **schema enforcement** rejects the write because the schema differs from the table's, even in overwrite mode. Options: `.option('mergeSchema', 'true')` to add the new column, or `.option('overwriteSchema', 'true')` to replace the schema intentionally. Make that choice explicit; silent schema changes break consumers.

</details>

**P3. After `DELETE FROM events WHERE year = 2020` removed 40% of rows, does storage drop?**
<details markdown="1"><summary>Model answer</summary>

Not immediately. The delete commits a new version (rewriting files, or marking rows with **deletion vectors**), but the old files stay for time travel until `VACUUM` removes them after the retention period. Storage drops only after VACUUM (and after OPTIMIZE purges deletion vectors).

</details>

### 🔗 Follow-up chain
**F1. L1: "What's in `_delta_log`?" → L2: "With 100,000 commits, how does a reader find the current state fast?" → L3: "Two writers both try to commit version 11 at once. What happens?"**
<details markdown="1"><summary>Model answer</summary>

**L1:** ordered JSON commit files (`00000000000000000010.json`…), each listing actions: files added/removed, metadata/schema changes, commit info.
**L2:** periodic **checkpoint** files (Parquet) summarise the full table state; a reader loads the latest checkpoint and replays only the JSON commits after it.
**L3:** **optimistic concurrency**: both write their data files, then try to create commit 11; only one succeeds (the storage guarantees put-if-absent / mutual exclusion). The loser checks whether the winner's changes conflict with what it read. If not (e.g. two blind appends), it retries as version 12; if they conflict (e.g. both updated the same files), it fails with a concurrent-modification error and the job must retry.

</details>

### ⚡ Rapid-fire (answer in one breath, then click)

**R1. What are deletion vectors?**
<details markdown="1"><summary>Answer</summary>A way to mark rows as deleted without rewriting whole files; files are rewritten later (e.g. by OPTIMIZE).</details>

**R2. What does OPTIMIZE do?**
<details markdown="1"><summary>Answer</summary>Compacts small files into larger ones (and clusters data if liquid clustering/Z-order is used).</details>

**R3. Liquid clustering vs Z-order, in one line?**
<details markdown="1"><summary>Answer</summary>Liquid clustering is the newer, incremental, changeable clustering for Delta tables; Z-order is a one-off layout applied during OPTIMIZE.</details>

**R4. Time-travel syntax?**
<details markdown="1"><summary>Answer</summary>`SELECT … FROM t VERSION AS OF 3` or `TIMESTAMP AS OF '2026-01-05'`.</details>

**R5. Does MERGE need unique source keys?**
<details markdown="1"><summary>Answer</summary>Yes: if several source rows match one target row, MERGE fails. Deduplicate the source first.</details>

## 🏗️ System design (10 min): SD-01 part 5
Read **Friday — FAILURE MODES, TRADE-OFFS, COST** of [SD-01: nightly sales from 400 stores](../../system-design/SD-01-retail-pos-nightly-batch.md#-friday--failure-modes-trade-offs-cost-10-min). Guess first, then read.

## 📌 Key takeaways
1. Delta = **Parquet + a transaction log**. The log gives atomic commits, isolation, history and statistics.
2. Delta **never edits files in place**: updates rewrite whole files (until deletion vectors, Week 5).
3. Use **overwrite + `replaceWhere` or MERGE** for reruns, not blind append.
4. **MERGE needs unique source keys**; deduplicate first.
5. **`DESCRIBE HISTORY` + time travel + `RESTORE`** is your incident toolkit, within the VACUUM retention window.

## ✅ Checklist
- [ ] Created `wines_delta` and made 4 changes (versions 0–4)
- [ ] Read the metrics in `DESCRIBE HISTORY`
- [ ] Recovered from the "no WHERE clause" accident with `RESTORE`
- [ ] Saw schema enforcement reject a write, then evolved the schema deliberately
- [ ] Interview questions aloud · [progress.csv](../../progress.csv)

## 🔗 Go deeper
- Questions: [F1 Delta vs Parquet](../../../01-data-engineering/interview-prep/questions/F-delta.md), [F5 time travel](../../../01-data-engineering/interview-prep/questions/F-delta.md), [G1 schema evolution](../../../01-data-engineering/interview-prep/questions/G-schema-evolution.md)
- Your course material: `I:\Learning\databricks-masterclass\delta_lake\00 DML Operations On Delta Tables.ipynb`, `01 Time Travel & Versioning.ipynb`, `02 Schema Validation.ipynb`; `Databricks-Certified-...\10. Delta+Lake.pdf`

**Tomorrow:** put the week together and build a Bronze → Silver → Gold pipeline that's safe to rerun. [Day 6 →](day-006-mini-project-medallion-v0.md)
