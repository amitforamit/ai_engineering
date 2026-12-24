# 🏢 CS-14 — Airbnb: moving the warehouse ingestion to Iceberg and Spark 3

| | |
|---|---|
| **Source** | [Upgrading data warehouse infrastructure at Airbnb](https://medium.com/airbnb-engineering/upgrading-data-warehouse-infrastructure-at-airbnb-a4e18f09b6d5) (Airbnb Engineering, 2023). The original couldn't be loaded from here; the facts below come from a [detailed summary](https://factorhouse.io/resources/iceberg/use-cases/airbnb/), so check numbers against the original before quoting them. |
| **Scale (as reported)** | Ingestion pipeline: 35B+ Kafka messages a day into 1,000+ warehouse tables · 50%+ less compute and 40% shorter job time than Tez on Hive |
| **Read it with** | Day 12 (table formats, Delta vs Iceberg), Week 4 (AQE, small files, Days 18, 23), Day 71 (metastore) |
| **The lesson in one line** | When partitions live in the metastore and files are found by listing, scale breaks both; a table format that tracks files itself removes the bottleneck. |

[← Case studies home](README.md) · [Curriculum home](../README.md)

---

## 1. The problem

Airbnb's event ingestion wrote **Hive-style tables**: every partition registered in the **Hive Metastore**, and readers found data files by **listing directories**. As partition counts grew:

- **The metastore became a bottleneck:** partition-heavy queries put heavy load on it.
- **Writing straight to S3 risked inconsistency,** because Hive tables depend on directory listings. Their workaround was writing to a temporary HDFS cluster, then copying to S3 with an optimised `distcp` job: extra infrastructure and an extra step.
- **Schema changes** didn't propagate consistently across engines.

## 2. How they built it

1. **Ingestion moved from Tez-on-Hive to Spark 3 writing Apache Iceberg tables.** Tables still register in the Hive Metastore, but partition information lives in Iceberg's own metadata, not the metastore.
2. **No more listing or `distcp`.** Iceberg tracks exactly which files belong to each snapshot, so writing directly to S3 is safe.
3. **Hourly and daily tables merged** into one by changing the partition spec in place and compacting, instead of rewriting all history.
4. **Airflow sensors** that waited for Hive partitions were reworked to understand Iceberg.
5. **Spark 3 AQE** let the number of shuffle partitions vary per stage (observed from 5 to 1,500) instead of a fixed 200, and a larger advisory partition size reduced small output files. One medium job went from 12m36s to 4m34s.

## 3. Diagram

```mermaid
flowchart LR
  subgraph Before[Before: Hive tables]
    K1[(Kafka)] --> TZ[Tez on Hive] --> HD[(Temporary HDFS)] -- distcp --> S3A[(S3 files)]
    TZ --> HMS1[(Hive Metastore<br/>every partition)]
    Q1[Readers] -- list directories --> S3A
  end
  subgraph After[After: Iceberg tables]
    K2[(Kafka)] --> SP3[Spark 3 with AQE] --> S3B[(S3 data files)]
    SP3 --> META[(Iceberg metadata<br/>snapshots, manifests)]
    HMS2[(Hive Metastore<br/>table pointer only)] --> META
    Q2[Readers] -- read manifests --> META
  end
```

## 4. Design decisions and trade-offs

| Decision | Why | What it costs |
|---|---|---|
| Iceberg over Hive tables | File-level tracking, no listing, snapshot isolation, safe schema evolution | Tooling (sensors, readers) must support Iceberg |
| Keep the Hive Metastore as catalog | Engines still find tables the same way | Two metadata layers to understand |
| Partition-spec evolution instead of rewrite | Merged tables with >90% less resource use than a full rewrite (as reported) | Old and new partition layouts coexist |
| Spark 3 with AQE | Right-sized shuffles per stage automatically | Upgrade effort from Tez/Hive jobs |

## 5. Implementation challenges

1. **Downstream readiness signals:** sensors that waited for Hive partitions had to learn Iceberg snapshots.
2. **Small files** at fixed shuffle settings; solved with AQE and a larger advisory partition size.
3. **Consolidating tables** without a costly full rewrite of history.

## 6. On Databricks

Delta solves the same problems the same way: the **transaction log** lists the files of each version, so there's no directory listing and no metastore partition explosion (Days 5, 29). Unity Catalog is the catalog; Delta **UniForm** lets Iceberg clients read Delta tables (Day 12). Partition-spec evolution's Delta cousin is **liquid clustering**, where you change clustering keys with `ALTER TABLE … CLUSTER BY` without rewriting the table (Day 24). AQE is on by default (Day 18).

## 7. Interview questions

**🟢 1. Why does a Hive-style table rely on directory listing, and why is that a problem on object storage?**
<details markdown="1"><summary>Model answer</summary>A Hive table is "whatever files are in these partition folders", so readers list folders to find data. On object storage, listing is slow at scale, and historically could be inconsistent, so readers might miss or see partial files. Table formats (Delta, Iceberg) record the exact file list per version in metadata instead.</details>

**🟡 2. What did AQE change for Airbnb's jobs?**
<details markdown="1"><summary>Model answer</summary>Shuffle partition counts adapted to real data sizes per stage (from 5 to 1,500) instead of a fixed 200, so small stages didn't produce hundreds of tiny tasks and files, and big stages got enough parallelism. Raising the advisory partition size further cut small files.</details>

**🟡 3. Delta vs Iceberg: what's the same and what differs?**
<details markdown="1"><summary>Model answer</summary>Same idea: Parquet data files plus metadata that lists files per snapshot, giving ACID, time travel and schema evolution without listing. Differences are in metadata layout (Delta's JSON log and checkpoints vs Iceberg's manifest tree), features like hidden partitioning and partition evolution in Iceberg, and ecosystem defaults. UniForm and catalogs now let one table be read as both.</details>

**🔴 4. Plan the migration of 1,000 Hive tables to a modern table format with no downtime for readers.**
<details markdown="1"><summary>Model answer</summary>Inventory tables by size, owners and readers; migrate writers first to produce the new format (in-place conversion where possible, otherwise rewrite); keep the catalog name stable so readers don't change; update sensors and downstream tools; validate counts and aggregates per partition; migrate in waves by domain; use partition evolution or clustering changes instead of full rewrites; retire legacy steps (like temporary HDFS) once all writers moved.</details>

**🧩 5. After a migration, an Airflow job keeps waiting forever for "partition ds=2026-12-24", though the data is there. Why?**
<details markdown="1"><summary>Model answer</summary>The sensor still checks the metastore for a Hive partition, but the new table format doesn't register partitions there. Change the sensor to check the table's metadata (latest snapshot/commit containing that date, or a row count for the date), or have the writer publish a completion signal. Airbnb reworked its sensors for exactly this.</details>
