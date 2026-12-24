# 🏢 CS-01 — OpenAI: one PostgreSQL primary behind ChatGPT

| | |
|---|---|
| **Source** | [Scaling PostgreSQL to power 800 million ChatGPT users](https://openai.com/index/scaling-postgresql/) (OpenAI engineering) |
| **Scale (as published)** | ~800M users · millions of queries per second · **one** primary (Azure Database for PostgreSQL) · ~50 read replicas across regions |
| **Read it with** | Week 12 (serving, Lakebase / OLTP vs analytics), Day 82 · SD-12 |
| **The lesson in one line** | You can go a long way without sharding if the load is read-heavy and you defend the primary like it's the last one you have. |

[← Case studies home](README.md) · [Curriculum home](../README.md)

---

## 1. The problem

ChatGPT's PostgreSQL load grew more than 10× in a year. The incidents had one shape: something upstream spiked (a cache-miss storm, an expensive multi-table join, a burst of writes from a feature launch), latency rose, and **client retries multiplied the load** until the database fell over. PostgreSQL's MVCC design adds to this: heavy writes create dead row versions, so both writes and reads do extra work.

A data engineer cares because this is the system your CDC pipelines read from. When it's fragile, your ingestion is one of the things that can push it over (see the Hex failure in [field note 14.3](../resources/field-notes.md#143-five-production-failures-worth-reading)).

## 2. How they built it

**Keep one primary, but take everything possible off it.**

- **Reads go to replicas.** About 50 read replicas in several regions serve reads, so reads survive even a primary outage. Each region keeps spare replica capacity.
- **Writes that can be sharded leave.** Write-heavy workloads that shard naturally moved to Azure Cosmos DB. New tables aren't allowed on the main PostgreSQL deployment, and new features default to sharded stores.
- **Connection pooling.** PgBouncer in transaction/statement mode cut average connection time from about 50 ms to 5 ms, and stops thousands of app pods each holding their own connections.
- **The cache protects the database.** On a cache miss, a lock/lease lets **one** caller rebuild the key while the others wait, so a popular key expiring doesn't send thousands of identical queries to PostgreSQL.
- **Isolation and rate limits.** High- and low-priority traffic run on separate instances; limits exist at the app, pooler, proxy and query level, and the team can block one bad query pattern ("digest") without a deploy.
- **Query and schema discipline.** Avoid multi-table joins (do them in the app), review ORM-generated SQL, allow only lightweight schema changes with a 5-second timeout.

## 3. Diagram

```mermaid
flowchart LR
  A[ChatGPT and API services] --> C{Cache with lease<br/>one rebuilder per key}
  C -- hit --> A
  C -- miss --> P1[PgBouncer pools<br/>per region]
  A -- writes --> P0[PgBouncer]
  P0 --> PRI[(PostgreSQL primary<br/>+ hot standby)]
  PRI -- streaming replication --> R1[(Replica, region 1)]
  PRI -- streaming replication --> R2[(Replica, region 2)]
  PRI -- streaming replication --> R3[(... ~50 replicas)]
  P1 --> R1
  P1 --> R2
  A -- shardable, write-heavy --> COS[(Azure Cosmos DB)]
```

## 4. Design decisions and trade-offs

| Decision | Why | What it costs |
|---|---|---|
| Don't shard PostgreSQL (yet) | Sharding means changing hundreds of endpoints; reads dominate, so replicas give headroom | One primary is still a single write bottleneck; that's why writes are moved out |
| Move shardable writes to Cosmos DB | Removes the write growth that hurts most | Two data stores; consistency across them is the app's job |
| PgBouncer in transaction mode | Fewer, reused connections; 50 ms → 5 ms connect | Session features (prepared statements, session variables) need care |
| Cache leasing | Stops miss storms | Callers wait briefly for the one rebuilder |
| Block query digests | Stop one bad query fast, without a deploy | Needs good query telemetry |

## 5. Implementation challenges

1. **Retry storms.** Retries without backoff turn a slow database into a dead one. Fix: rate limits at every layer, backoff, and cache leasing.
2. **Replica lag at scale.** More replicas means more WAL to ship from the primary. They're testing **cascading replication** (replicas feeding replicas) to pass 100 replicas, which makes failover harder.
3. **Launch spikes.** The one SEV-0 in 12 months was the image-generation launch: writes jumped over 10× and 100M+ users signed up in a week.
4. **Schema changes on a hot table.** A long `ALTER TABLE` lock blocks everything; hence the 5-second timeout and lightweight changes only.

**Result reported:** low double-digit millisecond p99 at the client, five-nines availability, near-zero replication lag.

## 6. On Databricks

You wouldn't run ChatGPT's OLTP on a lakehouse, but the same split appears: **Lakebase** (managed PostgreSQL) for app reads and writes, Delta tables for analytics, and a CDC feed (Lakeflow Connect) between them. Two habits carry over: read from a replica, not the primary, and watch replication slots so your ingestion never holds WAL on the primary (Day 36).

## 7. Interview questions

**🟢 1. Why add read replicas instead of a bigger primary?**
<details markdown="1"><summary>Model answer</summary>A bigger machine has a ceiling and is still one failure domain. Replicas scale reads horizontally, can sit near users in other regions, and keep serving reads if the primary fails. They don't help writes, and reads may be slightly stale (replication lag), so anything that must read its own write goes to the primary.</details>

**🟡 2. What is a cache-miss storm and how do you stop one?**
<details markdown="1"><summary>Model answer</summary>A popular key expires and thousands of requests miss at once, all running the same expensive query against the database. Stop it with a lock or lease so one caller recomputes while others wait or get the stale value, jittered TTLs so keys don't expire together, and request coalescing (Discord does this in its data services, CS-02).</details>

**🟡 3. Your CDC pipeline reads from this PostgreSQL primary. What can go wrong for the database?**
<details markdown="1"><summary>Model answer</summary>Logical replication keeps a replication slot; if the consumer stalls, PostgreSQL can't recycle WAL and the disk fills, which can take the primary down (Hex, field note 14.3). Initial snapshots can also load the primary. Mitigate: alert on slot lag and WAL size, set `max_slot_wal_keep_size`, snapshot from a replica or a backup export, and throttle backfills.</details>

**🔴 4. When would you finally shard, and how?**
<details markdown="1"><summary>Model answer</summary>When write throughput or dataset size outgrows one primary even after moving shardable writes out, or failover time becomes unacceptable. Pick a shard key that matches the access pattern (user or org ID), avoid cross-shard transactions, and migrate with dual writes plus verification, or use a distributed PostgreSQL-compatible store. The cost is touching every query path, which is why OpenAI deferred it.</details>

**🧩 5. A feature launch makes writes jump 10× overnight. You own the data platform that reads from this database. What do you do in the first hour?**
<details markdown="1"><summary>Model answer</summary>Protect the source first: pause or throttle non-critical extracts and backfills, confirm the CDC slot isn't lagging, and move any full-table reads to a replica. Tell downstream users their data will be late rather than risk the primary. Then measure: replica lag, WAL generation, connection counts. Afterwards, add launch reviews that include data-platform load and alerts on slot lag.</details>
