# 🏢 CS-08 — Uber: incremental ETL on a transactional data lake

| | |
|---|---|
| **Source** | [Setting Uber's transactional data lake in motion with incremental ETL using Apache Hudi](https://www.uber.com/blog/ubers-lakehouse-architecture/) (Uber engineering) |
| **Scale (as published)** | Uber Eats menus: ~408M entities change daily out of ~11B · driver-earnings table: 220 → 39 min, cost $11.39 → $2.44 per run |
| **Read it with** | Weeks 5–6 (MERGE, incremental loads, Days 30, 36), Day 46 (late data in batch), Day 39 (CDF) |
| **The lesson in one line** | Stop recomputing N days of partitions to catch late changes; read only what changed and upsert it. |

[← Case studies home](README.md) · [Curriculum home](../README.md)

---

## 1. The problem

Batch pipelines handle late data badly. A rider adds a tip hours after the trip, so driver earnings change after the day's batch ran. Uber's fix had been an **N-day lookback**: reprocess every partition in the window each run. That's slow and costly, and a change older than N days is still missed.

Uber Eats menus showed the scale: about 408 million of 11 billion entities changed daily, yet the batch pipeline took about 14 hours, so one failure pushed every downstream SLA back by hours.

## 2. How they built it

Uber's lake uses **Apache Hudi** (which Uber created and donated to Apache). Each run reads **only records changed since the last checkpoint** and **upserts** them at record level, instead of rewriting partitions.

- **Single source:** incremental read → upsert into the target.
- **Joins:** incremental read of the main table, joined to other tables using a bounded pull (e.g. the last 24 hours of raw tables) or only the affected partitions of lookup tables.
- **Backfills:** snapshot read + `insert_overwrite`, which replaces whole partitions and skips Hudi's index and precombine step ([Hudi write operations](https://hudi.apache.org/docs/write_operations/#insert_overwrite)). So the ordering key does **not** protect a backfill: it has to be coordinated with live writers (pause them for those partitions, or replay changes made since the snapshot). Backfills also don't move the incremental checkpoint.
- **Checkpoints** live in Hudi's commit metadata. Pipelines are a DDL file, a DeltaStreamer YAML config and a SQL or Scala transformation, scheduled by Uber's Piper (Airflow-like).
- **Write-audit-publish:** SQL validators run before a commit becomes visible, so bad data doesn't reach production.

## 3. Diagram

```mermaid
flowchart LR
  SRC[(Source Hudi tables)] -- incremental read<br/>since last commit --> ETL[Spark job<br/>DeltaStreamer + SQL]
  LK[(Lookup tables)] -- affected partitions only --> ETL
  ETL --> VAL{Pre-commit SQL<br/>validators}
  VAL -- pass --> TGT[(Target Hudi table<br/>record-level upsert)]
  VAL -- fail --> STOP[Block commit, alert]
  TGT --> CK[(Checkpoint in<br/>commit metadata)]
  BF[Backfill: snapshot read<br/>+ insert_overwrite] --> TGT
```

## 4. Design decisions and trade-offs

| Decision | Why | What it costs |
|---|---|---|
| Incremental reads + upserts | Process ~4% that changed, not 100% | Pipelines need record keys and ordering keys |
| Checkpoint in table metadata | Restart exactly where you stopped | Tied to the table format's commit model |
| Bounded join windows | Joins stay incremental | Domain knowledge needed to set the window |
| Write-audit-publish | Bad data never becomes visible | Validation time on every commit |
| Separate backfill path | Fix history without breaking incremental state | Two code paths to test |

## 5. Implementation challenges

1. **Joins are hard incrementally.** Only single-stream, multi-table joins are supported; deciding which inputs are incremental vs snapshot needs business knowledge.
2. **Backfills vs live updates.** Ordering keys only protect *upserts*. A partition-replacing backfill (`insert_overwrite`) bypasses them, so it can put back an older snapshot over newer rows unless it is coordinated with the incremental writers or followed by a reconciliation pass.
3. **General incremental SQL** on Spark or Flink is still future work.

**Results reported:** run times down about 50%, the driver table 82% faster and 79% cheaper per run, and Hudi metadata lets replication between data centres copy only changed files.

## 6. On Databricks

Delta gives the same building blocks: **Change Data Feed** to read only changed rows (Day 33, 39), **MERGE** with a sequence condition so older records never overwrite newer ones (Day 30), streaming checkpoints or `availableNow` triggers to resume where you stopped (Day 38), and **materialized views with incremental refresh** in Lakeflow pipelines (Day 54). Write-audit-publish maps to expectations that fail or quarantine before publishing (Day 51).

## 7. Interview questions

**🟢 1. What's wrong with an N-day lookback for late data?**
<details markdown="1"><summary>Model answer</summary>You recompute N full days every run even if a handful of rows changed (slow, expensive), and anything later than N days is still missed. Incremental processing reads only changed records, however old the partition they belong to.</details>

**🟡 2. Why does an incremental upsert need an ordering (precombine/sequence) key?**
<details markdown="1"><summary>Model answer</summary>Changes can arrive out of order or be replayed. Without ordering, an older change processed later overwrites the newer value. With it, the MERGE only updates when the incoming record is newer (e.g. `WHEN MATCHED AND s.updated_at > t.updated_at`), so replays and late-arriving upserts are safe. This only holds for upserts/MERGE: a partition overwrite (Hudi `insert_overwrite`, Delta `replaceWhere`) skips the comparison, so a backfill done that way must be coordinated with live writers.</details>

**🟡 3. How do you make a join incremental when one side changes slowly?**
<details markdown="1"><summary>Model answer</summary>Read the fast side incrementally and join to the slow side's current snapshot (or the affected partitions). If the slow side changes too, you also need to reprocess fast-side rows affected by those changes, which is why Uber limits supported patterns and uses bounded windows.</details>

**🔴 4. Convert a 14-hour daily batch over 11B rows into an incremental pipeline. Walk through it.**
<details markdown="1"><summary>Model answer</summary>Confirm a reliable change signal (CDC, CDF, or an updated_at you trust). Give the target a primary key and a sequence column. Read changes since the last checkpoint, deduplicate to the latest per key, MERGE into the target with the sequence condition, store the checkpoint atomically with the commit. Handle joins with bounded windows. Keep a backfill job for history, validate before publishing, and run old and new side by side, comparing outputs until they match.</details>

**🧩 5. After switching to incremental, some driver earnings are lower than in the old batch output. Where do you look?**
<details markdown="1"><summary>Model answer</summary>Likely missed changes: a source update that didn't produce a change record (an UPDATE outside the CDC path), a join window too short so a late tip's join partner was outside it, or a checkpoint advanced past a failed batch. Compare per-key differences, find the change types missing, and widen windows or fix the change signal; then backfill the affected keys.</details>
