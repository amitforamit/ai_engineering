# 🏢 CS-02 — Discord: storing trillions of messages

| | |
|---|---|
| **Source** | [How Discord stores trillions of messages](https://discord.com/blog/how-discord-stores-trillions-of-messages) (Discord engineering, 2023) |
| **Scale (as published)** | Trillions of messages · 177 Cassandra nodes → 72 ScyllaDB nodes · migration at up to 3.2M messages/second |
| **Read it with** | Week 4 (skew and hot keys, Day 22), Week 12 (serving), Week 26 (migration, SD-26) |
| **The lesson in one line** | A hot partition is skew in a database: fix the access pattern and coalesce duplicate work before you buy more nodes. |

[← Case studies home](README.md) · [Curriculum home](../README.md)

---

## 1. The problem

Messages were stored in Cassandra, partitioned by **channel and a time bucket**. That's a sensible key: you almost always read recent messages of one channel. But a huge server announcing to everyone makes one partition red-hot. Reads and writes used quorum consistency, so a slow hot partition slowed queries across the cluster.

On top of that, by 2022 the cluster (12 nodes in 2017, 177 by early 2022) needed constant care: compaction backlogs caused cascading latency, engineers rotated nodes out to let them compact, and JVM garbage-collection pauses forced manual reboots.

## 2. How they built it

1. **Data services in Rust between the API and the database.** One gRPC endpoint per query, no business logic. Their main job is **request coalescing**: if many users ask for the same row at the same moment, only one database query runs and everyone gets its result.
2. **Consistent-hash routing.** Requests carry a routing key (the channel ID), so all requests for one channel reach the same service instance. That makes coalescing work, because duplicates meet in one place.
3. **Move to ScyllaDB.** A Cassandra-compatible database written in C++ with no garbage collector. Every other Discord database had already moved by 2020; messages waited until ScyllaDB fixed reverse-query performance.
4. **Migration without downtime.** Their Spark-based migrator was estimated at three months. An engineer wrote a Rust migrator in an afternoon, estimated at nine days; it checkpointed token ranges in SQLite and reached 3.2M messages/second. Automated validation compared a sample of reads from both databases. ScyllaDB became primary in May 2022.

## 3. Diagram

```mermaid
flowchart LR
  API[API monolith] --> RT{Consistent hash<br/>on channel_id}
  RT --> DS1[Rust data service A<br/>coalesces identical reads]
  RT --> DS2[Rust data service B]
  DS1 --> SC[(ScyllaDB cluster<br/>72 nodes)]
  DS2 --> SC
  subgraph Migration[One-off migration, 2022]
    CA[(Cassandra<br/>177 nodes)] --> MIG[Rust migrator<br/>token ranges checkpointed in SQLite]
    MIG --> SC
    VAL[Read validator<br/>compares both stores] -.-> CA
    VAL -.-> SC
  end
```

## 4. Design decisions and trade-offs

| Decision | Why | What it costs |
|---|---|---|
| Partition by channel + time bucket | Matches the read pattern (recent messages per channel) | Busy channels create hot partitions |
| Coalesce requests in a service layer | Turns 10,000 identical reads into one | An extra hop and a service to run |
| Route by channel ID | Puts duplicates on the same instance | Uneven load if one channel is enormous |
| ScyllaDB over tuning Cassandra further | No GC pauses; same data model and drivers | Migration risk; less mature at the time for reverse queries |
| Write a purpose-built migrator | 9 days instead of 3 months | Custom code used once |

## 5. Implementation challenges

1. **The last 0.0001%.** The migration stalled at 99.9999% because uncompacted tombstones (deletion markers) made some token ranges time out. Compacting those ranges finished it. Deletes in Cassandra-style stores aren't free.
2. **Proving correctness.** Row counts aren't enough at this scale; they compared sampled reads from both stores.
3. **Hot partitions don't disappear.** ScyllaDB handles them better, but the protection is still upstream: coalescing and routing.

**Results reported:** 177 → 72 nodes (disk per node 4 TB → 9 TB); p99 historical fetch 40–125 ms → 15 ms; p99 insert 5–70 ms → a steady 5 ms.

## 6. On Databricks

The same idea appears in Spark as **data skew**: one key holds most rows and one task runs forever (Day 22). The fixes rhyme: find the hot key, handle it separately (broadcast, salting, AQE skew join), and don't scale the cluster first. For migrations (Week 26), copy the pattern: checkpoint progress per range, make the copy restartable, and validate by sampling and comparing, not just counting.

## 7. Interview questions

**🟢 1. What is a hot partition?**
<details markdown="1"><summary>Model answer</summary>A partition that receives far more reads or writes than others, because the key concentrates traffic (one huge channel, one celebrity user, one popular date). The node holding it becomes the bottleneck while others idle. It's the storage-side version of skew in Spark.</details>

**🟡 2. Explain request coalescing and when it helps.**
<details markdown="1"><summary>Model answer</summary>When many identical requests arrive together, run the backend query once and share the result with all waiting callers. It helps with bursty, read-heavy traffic on the same keys (an announcement everyone opens). It needs identical requests to meet in one process, hence routing by key. It doesn't help when requests are all different.</details>

**🟡 3. Why did they validate with sampled reads instead of only row counts?**
<details markdown="1"><summary>Model answer</summary>Counts can match while content differs (truncated values, wrong timestamps, missing columns). Comparing actual read results for a sample of keys checks what users see, through the real query path. At trillions of rows a full comparison is too expensive, so sampling plus counts per range is the practical mix.</details>

**🔴 4. Design a zero-downtime migration of a 100 TB table from one database to another.**
<details markdown="1"><summary>Model answer</summary>Dual-write new changes (or capture them with CDC) to the new store; bulk-copy history in restartable, checkpointed ranges; reconcile (counts per range, checksums, sampled read comparison); shadow-read from the new store and compare; switch reads gradually behind a flag; keep the old store as fallback until confidence is high; then stop dual writes. Plan for deletes (tombstones), throttling so the source isn't overloaded, and a rollback path.</details>

**🧩 5. A Spark job joining messages to channels is stuck on one task for 40 minutes. Connect this to Discord's story.**
<details markdown="1"><summary>Model answer</summary>Same root cause: one key (a giant channel) owns a huge share of rows. Confirm with `groupBy(channel_id).count()` ordered descending and the task-time distribution. Fix: broadcast the small channels table if it fits, let AQE split the skewed partition, or salt the hot key. Adding executors won't help because one task still holds the hot key, just as adding Cassandra nodes didn't fix hot partitions.</details>
