# 🏢 CS-05 — Notion: building a data lake for 200 billion blocks

| | |
|---|---|
| **Source** | [Building and scaling Notion's data lake](https://www.notion.com/blog/building-and-scaling-notions-data-lake) (Notion engineering, 2024) |
| **Scale (as published)** | 20B+ block rows (2021) → 200B+ · hundreds of TB compressed · 96 PostgreSQL instances × 5 logical shards = 480 shards · net savings over $1M in 2022 |
| **Read it with** | Weeks 5–6 (MERGE, CDC, incremental ingestion, Days 30, 36–39), SD-05, Day 12 (table formats) |
| **The lesson in one line** | When 90% of your changes are updates, choose a pipeline and table format built for upserts, and land raw data before you transform it. |

[← Case studies home](README.md) · [Curriculum home](../README.md)

---

## 1. The problem

Everything in Notion (a paragraph, a to-do, a database row) is a **block** stored in sharded PostgreSQL. Data roughly doubled every 6–12 months. In 2021, Fivetran copied PostgreSQL changes into Snowflake through **480 hourly connectors** (one per shard), which were costly and painful to monitor and re-sync whenever shards moved.

Two deeper mismatches:
- **Update-heavy data.** About 90% of upserts were *updates* to existing blocks. Snowflake handled this pattern poorly.
- **Tree logic.** Working out who can see a block means walking up its ancestor tree; recursive queries timed out in Snowflake.

## 2. How they built it (spring to fall 2022)

1. **Debezium CDC** connectors (one per PostgreSQL host, on Kubernetes) stream row changes into **Kafka** (one topic per table).
2. **Apache Hudi's DeltaStreamer** on Spark writes the changes to **S3** as Hudi tables: Copy-on-Write, upsert mode, partitioned by the 480 shards, sorted by the log sequence number, with a Bloom-filter index.
3. **Spark** does the heavy transformations (denormalising the tree, permission logic) on the lake.
4. Only **curated** outputs go on to Snowflake and to product stores. The lake serves offline work with minutes-to-hours latency; it doesn't replace Snowflake.
5. **Bootstrap without a gap:** start Debezium first, then export an RDS snapshot to S3 at time *t*, convert it to Hudi with Spark, and replay Kafka changes from *t*. Usually done within 24 hours.

## 3. Diagram

```mermaid
flowchart LR
  PG[(480 PostgreSQL shards)] -- WAL --> DBZ[Debezium connectors<br/>one per host]
  DBZ --> K[(Kafka<br/>one topic per table)]
  K --> DS[Hudi DeltaStreamer on Spark<br/>upserts, COW]
  DS --> RAW[(S3 raw Hudi tables)]
  PG -. RDS snapshot at time t .-> SNAP[(S3 export)] -. Spark convert .-> RAW
  RAW --> SPK[Spark transforms<br/>tree walks, permissions, denormalise]
  SPK --> CUR[(Curated tables)]
  CUR --> SF[(Snowflake for analytics)]
  CUR --> PROD[Product and AI features]
```

## 4. Design decisions and trade-offs

| Decision | Why | What it costs |
|---|---|---|
| Incremental CDC, not snapshots | Full snapshots took 10+ hours and cost about twice as much | More moving parts: Kafka, connectors, offsets |
| Hudi over Iceberg and Delta (2022) | Better on update-heavy data; native Debezium integration (Delta's wasn't open source then) | Tied to Hudi's tuning model |
| Copy-on-Write | Fast reads for downstream Spark | Every update rewrites files; write cost |
| Partition by shard, sort by LSN | Matches how changes arrive; ordered apply | Many partitions to manage |
| Raw first, transform later | One source of truth; easy to replay and debug | Storage for raw history |

## 5. Implementation challenges

1. **Re-syncs overloading live databases.** Bootstrapping from an RDS export instead of querying production tables avoided this.
2. **Update-heavy writes** needed Hudi and Kafka tuning; the biggest table (blocks) still runs up to about two hours behind.
3. **Ordering.** Changes must apply in log order (sorted by LSN) or an old update can overwrite a newer one.
4. **Results reported:** ingestion went from more than a day to minutes for small tables and a couple of hours for large ones; over $1M saved in 2022.

## 6. On Databricks

Today you'd build the same thing with **Lakeflow Connect's PostgreSQL connector** or Debezium → Kafka → **AUTO CDC** into Delta tables (Day 53), with `SEQUENCE BY` on the LSN playing the role of Notion's ordering. Delta's deletion vectors make update-heavy MERGE cheaper than old copy-on-write (Day 33). The bootstrap trick (start capture, snapshot at *t*, replay from *t*) is the standard way to load history without a gap.

## 7. Interview questions

**🟢 1. What does CDC give you that a nightly full extract doesn't?**
<details markdown="1"><summary>Model answer</summary>Only the changed rows (inserts, updates, deletes) in commit order, minutes after they happen, with far less load on the source and less data to move. A full extract re-reads everything and can't see deletes unless you compare snapshots.</details>

**🟡 2. How do you load history into a CDC pipeline without missing or double-applying changes?**
<details markdown="1"><summary>Model answer</summary>Start capturing changes first, take a consistent snapshot at a known log position or time *t*, load the snapshot, then apply captured changes from *t* onward. Changes before *t* are already in the snapshot; idempotent upserts keyed by primary key and ordered by log position make any overlap harmless.</details>

**🟡 3. Why does an update-heavy workload change the table-format choice?**
<details markdown="1"><summary>Model answer</summary>Each update must find and rewrite the file holding the old row. Formats and settings differ in how cheaply they do that (copy-on-write vs merge-on-read, deletion vectors, indexes such as Bloom filters). With 90% updates, write cost dominates, so you pick the option that makes upserts cheap and keeps reads acceptable.</details>

**🔴 4. Design CDC from 480 PostgreSQL shards into a lakehouse.**
<details markdown="1"><summary>Model answer</summary>One connector per host (not per shard) to limit replication slots; one topic per table with the shard and primary key in the message; land raw changes as-is with source offsets; apply to a silver table with MERGE/AUTO CDC keyed on (shard, id) ordered by LSN; monitor slot lag per host; bootstrap via snapshot exports; reconcile counts per shard against the source daily; plan for resharding (keys stay stable when shards move).</details>

**🧩 5. After a reshard, some blocks appear twice in the lake. What happened and how do you fix it?**
<details markdown="1"><summary>Model answer</summary>The same block now arrives from its new shard while its old copy was never deleted, and the merge key included the shard. Fix the key to the globally unique block ID (shard isn't part of identity), dedupe existing rows keeping the latest by LSN or timestamp, and add a uniqueness check on the block ID to the pipeline.</details>
