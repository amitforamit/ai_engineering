# 🏢 CS-07 — Datadog: Husky, an event store on object storage

| | |
|---|---|
| **Source** | [Introducing Husky, Datadog's third-generation event store](https://datadoghq.com/blog/engineering/introducing-husky) · [Husky deep dive](https://datadoghq.com/blog/engineering/husky-deep-dive/) (Datadog engineering) |
| **Scale (as published)** | Some queries search petabytes of events · migration took over 18 months, with dual writes and 100% shadowed queries for months |
| **Read it with** | Week 4 (data layout, small files, skipping, Days 23–24), Day 12 (columnar formats), Day 1 (storage vs compute) |
| **The lesson in one line** | Separate storage from compute, and one tenant's burst stops hurting everyone else. |

[← Case studies home](README.md) · [Curriculum home](../README.md)

---

## 1. The problem

Datadog stores logs and other events for many customers. In earlier generations, data and query capacity lived on the same nodes:

- **Gen 1:** multi-tenant clusters where one bad node could disrupt every tenant, and scaling an overloaded cluster often made it worse.
- **Gen 2:** each node was its own "cluster"; a shard router wrote from Kafka into shards sized by each tenant's recent volume. New products brought new problems: one tenant's burst slowed others on the same shard, and teams wanted queries on any field, arrays, window functions and sketches.

Query capacity was tied to how much data a customer sent. A customer with lots of data and a few queries, or little data and many queries, didn't fit.

## 2. How they built it

Husky is an "unbundled, distributed, schemaless, vectorised column store":

- **Writers** read from Kafka, buffer events, and upload **files in a columnar format to object storage** (S3). They're stateless, autoscale, and are never touched by queries.
- **Compactors** merge small files into bigger ones (like LSM-tree compaction) and commit atomically.
- **Readers** scan individual files and return partial results; a distributed query layer combines them.
- **Metadata** (which files exist, what's in them) lives in a thin layer over **FoundationDB**, chosen for strict serialisability.

Because storage and compute are separate, query capacity can be given per workload: automated monitor queries are isolated from people's interactive queries.

## 3. Diagram

```mermaid
flowchart LR
  K[(Kafka<br/>incoming events)] --> W[Writers<br/>stateless, autoscaled]
  W --> S3[(Object storage<br/>columnar files)]
  W --> MD[(Metadata<br/>FoundationDB)]
  C[Compactors<br/>small files to large] --> S3
  C --> MD
  Q[Query layer] --> MD
  Q --> R1[Reader pool: monitors]
  Q --> R2[Reader pool: people]
  R1 --> S3
  R2 --> S3
```

## 4. Design decisions and trade-offs

| Decision | Why | What it costs |
|---|---|---|
| Object storage as the source of truth | Cheap, durable, scales without managing disks | Higher latency per read than local disk |
| Stateless writers | Scale and replace freely | Need compaction to fix the small files they create |
| Compaction | Fewer, larger files read faster | Background compute; must commit atomically |
| Strongly consistent metadata store | Readers always see a correct file list | Another critical system to run |
| Separate reader pools | Monitors and humans don't compete | Capacity planning per pool |

## 5. Implementation challenges

1. **Latency trade.** Median latency rose a few hundred milliseconds (remote storage), while p95, p99 and max dropped sharply. They accepted a slower typical query for far fewer terrible ones.
2. **Safe cutover.** Dual writes and shadowing 100% of queries for months before each switch; 18+ months from first line of code to full migration.
3. **Small files** from fast, stateless writers: the reason compactors exist.

## 6. On Databricks

This is the lakehouse design in miniature: data in open columnar files on object storage, a transaction log as the metadata, compute you scale and isolate separately (Day 1). Writers creating small files and compactors merging them is streaming ingestion plus **OPTIMIZE / auto-compaction** (Day 23). Separate reader pools are separate SQL warehouses or serverless budgets per workload.

## 7. Interview questions

**🟢 1. What does "separating storage and compute" mean, and why does it help?**
<details markdown="1"><summary>Model answer</summary>Data lives in shared storage (object storage) and any number of compute clusters read it. You scale each independently, stop compute when idle, and give different workloads their own compute without copying data. Before, adding capacity meant adding nodes that carried both data and CPU.</details>

**🟡 2. Why do streaming writers create small files, and what fixes it?**
<details markdown="1"><summary>Model answer</summary>To keep data fresh they flush often, so each flush writes a small file. Many small files slow reads (open and metadata cost). Fix with compaction (OPTIMIZE, auto-compaction, optimized writes) on a schedule or continuously, keeping freshness and read speed both acceptable.</details>

**🟡 3. Median latency went up but p99 went down. Is that a good trade?**
<details markdown="1"><summary>Model answer</summary>Often yes for user-facing systems: p99 is what users remember and what breaks timeouts and dashboards. A predictable few hundred milliseconds beats occasional multi-second stalls. Say who the users are and what the SLO measures before judging.</details>

**🔴 4. Design multi-tenant query isolation on a shared lakehouse.**
<details markdown="1"><summary>Model answer</summary>Shared storage, separate compute per workload class (scheduled jobs, BI, ad hoc, automated alerts) with quotas or budgets; row filters or separate schemas for tenant data; admission control and query timeouts; cost attribution by tag; monitor per-tenant usage to spot noisy neighbours. Storage-compute separation is what makes this possible.</details>

**🧩 5. One customer's burst of events slows every other customer's dashboards. Your system writes and queries on the same nodes. What do you change first?**
<details markdown="1"><summary>Model answer</summary>Short term: rate-limit or isolate that tenant's ingestion and move its queries to separate capacity. Long term: decouple ingestion from querying (land data in shared storage, query with separate compute pools) so ingest spikes and query load stop competing. That's the path Datadog took from Gen 2 to Husky.</details>
