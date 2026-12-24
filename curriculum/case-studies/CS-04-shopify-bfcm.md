# 🏢 CS-04 — Shopify: getting the data platform ready for Black Friday

| | |
|---|---|
| **Source** | [How Shopify reliably scales its data platform](https://shopify.engineering/reliably-scale-data-platform) (Shopify Engineering, written after BFCM 2020) |
| **Scale (as published)** | $5.1B in merchant sales over the 2020 BFCM weekend · platform throughput up ~150% on average during BFCM · ~880 billion MySQL records and 1.75 trillion Kafka messages in a typical month |
| **Read it with** | Week 10 (operations, SLOs), Week 13 (Project 2 reliability), SD case studies (failure and capacity sections) |
| **The lesson in one line** | Peak readiness is a process: tier your services, name each one's goal and levers, load-test with real knobs, and make every alert actionable. |

[← Case studies home](README.md) · [Curriculum home](../README.md)

---

## 1. The problem

Black Friday/Cyber Monday (BFCM) is Shopify's biggest event. Forecasts for 2020 were close to double 2019. Merchants watch their sales live, so the data platform must keep data fresh and queryable while volume spikes. The riskiest stages were **ingestion and processing**: if they fall behind, every dashboard is stale, and Kafka topics with limited retention can drop messages before they're read.

## 2. How they prepared

1. **Tier every service** (Tier 1 to Tier 4) by merchant impact. Tier 1 and 2 get reliability work first.
2. **Name each service's one objective and its levers.** Example: *Longboat* (batch ingestion) cares about **freshness** (default SLO: eight hours); *Reportify* (merchant-facing query service) cares about **query latency**. Levers: job frequency, overlap interval, compute requests, BigTable node pools, connection pool sizes.
3. **Load-test with those levers.** Tripling Longboat's overlap interval simulated 3× load; Reportify was hit with rising query volumes.
4. **Make alerts and runbooks usable at 3 AM.** Every alert must have a clear action; runbooks simple enough for someone woken from sleep.
5. **Scale up ahead of time** and review the knobs after testing.

## 3. Diagram

```mermaid
flowchart LR
  MY[(MySQL shards<br/>operational data)] --> LB[Longboat<br/>batch extraction to Parquet]
  KF[(Kafka<br/>events)] --> SP[Streaming jobs]
  LB --> GCS[(Cloud storage<br/>Parquet)]
  SP --> GCS
  GCS --> PR[Spark and dbt<br/>processing]
  PR --> BT[(BigTable / CloudSQL<br/>serving stores)]
  BT --> RF[Reportify<br/>merchant reports]
  subgraph Readiness[BFCM readiness loop]
    T[Tier services] --> O[Objective + levers per service] --> LT[Load test] --> RB[Alerts and runbooks] --> CP[Capacity plan]
  end
```

## 4. Design decisions and trade-offs

| Decision | Why | What it costs |
|---|---|---|
| Tiering | Limited time goes to what hurts merchants most | Lower tiers may degrade during the peak (accepted on purpose) |
| One objective per service | Clear success test (freshness *or* latency) | Ignores secondary goals unless named |
| Load-test by turning real levers | Tests the knobs you'll actually use on the day | Needs a production-like environment and time |
| Over-provision before the peak | Cheaper than an outage | Paying for idle capacity for a few days |

## 5. Implementation challenges

1. **Freshness under unprecedented volume**, without breaking the eight-hour SLO.
2. **No message loss** from Kafka topics with limited retention: consumers must keep up, or data is gone.
3. **Isolation:** heavy analytics load must not slow merchant-facing live views.
4. **Months of prep:** indexes, schemas, query engines, dashboards, playbooks, SLOs and alerts. The result: a few minor incidents, most self-healed, none affecting merchants, though some jobs still needed tuning afterwards.

## 6. On Databricks

The same checklist works for any peak (Diwali sales, month-end close): tag jobs by tier; write a freshness SLO per gold table; know your levers (serverless budget policies, job concurrency, warehouse scaling, trigger intervals); load-test with a replay of last year's peak; alert on freshness and Kafka/Event Hubs consumer lag, not only failures (Day 40, Day 73).

## 7. Interview questions

**🟢 1. What is a data freshness SLO?**
<details markdown="1"><summary>Model answer</summary>A promise about how old data may be when someone reads it, for example "orders in the gold table are at most 30 minutes behind the source, 99% of the time". You measure it as now minus the latest event or load time, and alert before you break it.</details>

**🟡 2. Why tier services before a peak event?**
<details markdown="1"><summary>Model answer</summary>You can't harden everything in the time you have. Tiering ranks services by impact so the merchant-facing ones get load tests, extra capacity and on-call attention, and lower tiers can be paused or allowed to lag on the day by design.</details>

**🟡 3. Kafka topics have seven days' retention and a consumer falls behind during the peak. What's the risk and the fix?**
<details markdown="1"><summary>Model answer</summary>If lag exceeds retention, unread messages are deleted: permanent data loss. Monitor consumer lag in time, not just offsets; scale consumers (more partitions and instances); land raw events to cheap storage first so processing can catch up later; extend retention for the peak.</details>

**🔴 4. Plan load testing for a pipeline that must handle 3× normal volume.**
<details markdown="1"><summary>Model answer</summary>Define the target (3× events per minute, freshness SLO held). Replay recorded production traffic or generate it at 3× into a staging copy. Turn the real levers (parallelism, cluster size, trigger interval) and watch lag, freshness, cost and downstream query latency. Find the first bottleneck, fix it, repeat. Write down the settings to use on the day and the alerts that will tell you it's going wrong.</details>

**🧩 5. On the day, dashboards are 3 hours stale but no job has failed. What do you check?**
<details markdown="1"><summary>Model answer</summary>"No failures" isn't "healthy". Check consumer lag and input rates, job duration vs schedule (runs overlapping or queued), compute starvation, and whether a lower-tier job is competing for the same resources. Shed load from lower tiers, scale the bottleneck, and tell users. Afterwards, alert on freshness, not just failures.</details>
