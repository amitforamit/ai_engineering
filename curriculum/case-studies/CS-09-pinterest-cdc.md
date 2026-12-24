# 🏢 CS-09 — Pinterest: database ingestion with CDC into Iceberg

| | |
|---|---|
| **Source** | [Next generation DB ingestion at Pinterest](https://medium.com/pinterest-engineering/next-generation-db-ingestion-at-pinterest-66844b7153b7) (Pinterest Engineering) · summary used for the facts below: [InfoQ, Feb 2026](https://infoq.com/news/2026/02/pinterest-cdc-db-ingestion/) |
| **Scale (as published)** | Petabyte scale · thousands of pipelines · latency from 24+ hours to as low as 15 minutes · under 5% of rows change per day for many tables |
| **Read it with** | Week 6 (Day 36 ingestion patterns), Week 5 (MERGE, Day 30; deletion vectors, Day 33), SD-05 |
| **The lesson in one line** | Keep an append-only change ledger and a merged base table; process only the ~5% that changed. |

[← Case studies home](README.md) · [Curriculum home](../README.md)

---

## 1. The problem

Pinterest's old ingestion ran **full-table batch jobs** through several separately maintained pipelines. Data often arrived more than **24 hours** late, which delayed analytics and ML. For many tables less than 5% of rows changed per day, yet every job re-read and rewrote everything. Row-level deletes weren't supported natively, and the fragmented pipelines gave inconsistent quality and high maintenance.

## 2. How they built it

One generic, configuration-driven framework for MySQL, TiDB and their key-value store:

1. **CDC** (Debezium or TiCDC) publishes changes to **Kafka**.
2. **Flink** writes an append-only **CDC table** (a ledger of every change) in **Iceberg** on S3, typically under five minutes behind.
3. **Spark** periodically (every 15 minutes to an hour) deduplicates to the latest change per key and runs **`MERGE INTO`** on the **base table**, applying updates and deletes.
4. **Merge-on-read** was chosen over copy-on-write: at petabyte scale, rewriting files for every update cost more than reading delete files at query time.
5. **Bucketing** the base table by a hash of the primary key lets Spark parallelise upserts; writes are distributed by partition to limit small files.
6. A **bootstrap** pipeline loads history once; maintenance jobs compact files and expire old snapshots. Delivery is at-least-once.

## 3. Diagram

```mermaid
flowchart LR
  DB[(MySQL / TiDB / KV store)] --> CDC[Debezium / TiCDC]
  CDC --> K[(Kafka)]
  K --> FL[Flink]
  FL --> LED[(Iceberg CDC table<br/>append-only ledger<br/>~5 min behind)]
  LED --> SP[Spark every 15-60 min<br/>dedupe latest per key<br/>MERGE INTO]
  SP --> BASE[(Iceberg base table<br/>merge-on-read<br/>bucketed by PK hash)]
  BOOT[Bootstrap: one-off<br/>historical load] --> BASE
  MAINT[Compaction and<br/>snapshot expiry] --> BASE
```

## 4. Design decisions and trade-offs

| Decision | Why | What it costs |
|---|---|---|
| Two tables: ledger + base | Ledger is fresh and replayable; base is easy to query | Two tables to store and explain |
| Periodic MERGE, not per-event | Batching changes makes merges efficient | Base table 15–60 min behind the ledger |
| Merge-on-read | Cheaper writes at PB scale | Reads do extra work until compaction |
| Bucket by PK hash | Parallel upserts, predictable file layout | Bucket count is hard to change later |
| At-least-once delivery | Simpler and robust | Duplicates must be removed (dedupe before MERGE) |

## 5. Implementation challenges

1. **Duplicates and ordering.** At-least-once means the same change can arrive twice; Spark keeps only the latest per key before merging.
2. **Small files and delete files** grow with merge-on-read; compaction and snapshot expiry must run continuously.
3. **Schema evolution** upstream: automated handling is listed as future work.

**Results reported:** latency from 24+ hours to as low as 15 minutes; only changed rows processed; lower infrastructure cost.

## 6. On Databricks

Same shape with Delta: land CDC into a bronze append-only table, then **AUTO CDC** or `foreachBatch` + MERGE into silver (Days 39, 53). Delta's **deletion vectors** are its merge-on-read: updates mark rows deleted instead of rewriting whole files, and `OPTIMIZE` / `REORG … APPLY (PURGE)` clean up (Day 33). Liquid clustering on the primary key plays the role of bucketing (Day 24).

## 7. Interview questions

**🟢 1. Copy-on-write vs merge-on-read: what's the difference?**
<details markdown="1"><summary>Model answer</summary>Copy-on-write rewrites the whole data file containing a changed row at write time: slower writes, fastest reads. Merge-on-read writes a small delete/update marker and combines it with the data at read time: fast writes, reads do a bit more work until compaction. Delta's deletion vectors are a merge-on-read approach.</details>

**🟡 2. Why keep an append-only CDC table as well as the merged base table?**
<details markdown="1"><summary>Model answer</summary>The ledger is cheap to write, near real time, and a full history you can replay to rebuild the base table after a bug or to answer "what did this row look like at time T". The base table is what most users query. Separating them keeps ingestion fast and merges efficient.</details>

**🟡 3. Your MERGE fails with "multiple source rows matched the same target row". Why, here?**
<details markdown="1"><summary>Model answer</summary>The batch contains several changes for the same key (normal for CDC). Deduplicate first: keep the latest per key by commit position or timestamp (`ROW_NUMBER()` or `QUALIFY`), then merge. Pinterest's Spark step does exactly this.</details>

**🔴 4. Design ingestion of 2,000 MySQL tables into a lakehouse with 15-minute freshness and deletes.**
<details markdown="1"><summary>Model answer</summary>CDC per database into Kafka; one config entry per table (key, sequence column, target) driving a generic job; bronze ledger per table; a scheduled merge every 15 minutes that dedupes and applies upserts and deletes; clustering on the key; continuous compaction; bootstrap from snapshots; freshness and row-count reconciliation per table; schema-change detection that alerts or evolves safely.</details>

**🧩 5. The base table's queries get slower every day, though data volume barely grows. Why?**
<details markdown="1"><summary>Model answer</summary>Merge-on-read debt: delete files or deletion vectors pile up, plus small files from frequent merges, so every read combines more pieces. Run compaction (OPTIMIZE / rewrite data files), purge deleted rows, expire old snapshots, and schedule this maintenance (or rely on predictive optimization for managed Delta tables).</details>
