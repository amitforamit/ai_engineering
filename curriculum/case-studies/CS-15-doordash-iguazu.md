# 🏢 CS-15 — DoorDash: real-time events with Kafka and Flink (Iguazu)

| | |
|---|---|
| **Source** | [Building scalable real-time event processing with Kafka and Flink](https://careersatdoordash.com/blog/building-scalable-real-time-event-processing-with-kafka-and-flink-2/) (DoorDash Engineering, Aug 2022) · talk: [From zero to a hundred billion (QCon)](https://www.infoq.com/presentations/doordash-event-system/) |
| **Scale (as published)** | Hundreds of billions of events a day · 99.99% delivery · new event onboarding from days to minutes |
| **Read it with** | Weeks 6–7 (Kafka, Day 40; streaming, Days 38–47), Day 57 (contracts), SD-07, SD-13 |
| **The lesson in one line** | One shared event platform with schemas enforced at build time beats a different pipeline per event type. |

[← Case studies home](README.md) · [Curriculum home](../README.md)

---

## 1. The problem

DoorDash's events flowed from its monolith into Snowflake through **pipelines that were each built differently**, one event type at a time, with several hops. That meant high cost, high latency and a lot of operational work for a small team. They wanted one system that supported many sources and destinations, made data easy for teams to use, enforced and evolved schemas end to end, and scaled with little operation.

## 2. How they built it (Iguazu)

- **Ingest:** a customised **Kafka REST Proxy** on Kubernetes, autoscaled on CPU, producing to several Kafka clusters and **asynchronously** (fast, at a small risk of loss if Kafka is unavailable, offset by proxy retries and monitoring acknowledgements).
- **Kafka** tuned for throughput (replication factor 2, one minimum in-sync replica, tuned batching; broker CPU down 30–40%).
- **Processing:** **Flink**, either the DataStream API or a declarative SQL-in-YAML layer; deployed with Terraform and Helm.
- **Schemas:** Protobuf in a shared repo, registered in a schema registry **through CI/CD at build time**, not at runtime, so incompatible changes fail early and the registry isn't hammered.
- **Warehouse:** Flink writes partitioned **Parquet files to S3**; **Snowpipe** loads them into Snowflake. Each event type gets its own pipeline. The S3 stage decouples ingestion from warehouse outages and allows backfill beyond Kafka's retention.
- **Onboarding** automated with a GitHub App and Cadence workflows: days to minutes.

## 3. Diagram

```mermaid
flowchart LR
  APPS[Services, mobile and web apps] --> RP[Kafka REST Proxy<br/>on Kubernetes, async produce]
  CI[Protobuf schemas in Git<br/>CI registers them] -.-> SR[(Schema registry)]
  RP --> K[(Kafka clusters)]
  SR -.-> FL
  K --> FL[Flink jobs<br/>DataStream or SQL-in-YAML]
  FL --> S3[(S3 Parquet<br/>partitioned)]
  S3 -- Snowpipe --> SF[(Snowflake)]
  FL --> RT[Real-time consumers]
  S3 -. backfill beyond Kafka retention .-> FL
```

## 4. Design decisions and trade-offs

| Decision | Why | What it costs |
|---|---|---|
| REST proxy in front of Kafka | Any client can send events over HTTP | Another hop; proxy fleet to run |
| Async produce | Low latency for senders | Small loss risk if Kafka is down (retries, monitoring) |
| Schemas registered at build time | Breaking changes fail in CI; registry not overloaded | Schema changes need a deploy |
| S3 stage before the warehouse | Warehouse outages don't stop ingestion; backfills possible | Extra storage and a short delay |
| One pipeline per event type | Failures stay isolated | More pipelines to operate (hence automation) |

## 5. Implementation challenges

1. **Operating many pipelines** with a small team: solved with automated onboarding.
2. **Mobile and web events** arrive as raw JSON and need a separate validation step before they fit the schema.
3. **Delivery guarantees vs latency:** async produce trades a little durability for speed, so monitoring acknowledgements matters.
4. **Future work** they listed: sessionisation with stateful Flink, a customer data platform, data-lake integration with Trino, and an alternative to the Lambda architecture.

## 6. On Databricks

Events into **Event Hubs/Kafka** → **Structured Streaming** or a Lakeflow pipeline → bronze Delta streaming tables, with schemas checked in CI as data contracts (Days 38–40, 57). Delta tables in cloud storage are the "S3 stage" and the warehouse at once, so there's no separate load step. For sub-second needs, compare Structured Streaming's **real-time mode** with Flink (Day 43). Kafka retention vs replay is Day 40's "replay" topic.

## 7. Interview questions

**🟢 1. Why land events in object storage before loading the warehouse?**
<details markdown="1"><summary>Model answer</summary>It decouples the two: if the warehouse is down or slow, ingestion keeps writing files. It's also a durable copy for backfills and reprocessing after Kafka's retention has expired, and cheap long-term storage.</details>

**🟡 2. Registering schemas at build time vs at runtime: trade-offs?**
<details markdown="1"><summary>Model answer</summary>Build time: incompatible changes fail in CI before deploy, no runtime registry load, but every schema change needs a deploy. Runtime: more flexible, but a bad change surfaces in production and the registry sees every producer's traffic. DoorDash chose build time for safety and scale.</details>

**🟡 3. What does "99.99% delivery" leave out, and how would you measure it?**
<details markdown="1"><summary>Model answer</summary>It allows about 1 in 10,000 events to be lost or late, so you must say whether loss or lateness is counted and over what window. Measure by counting events at the source (client or proxy acknowledgements) and at the destination per time bucket, and alert on the gap.</details>

**🔴 4. Design an event platform for 100B events a day used by 50 teams.**
<details markdown="1"><summary>Model answer</summary>Ingest endpoint (REST/SDK) in front of Kafka or Event Hubs; schemas as contracts in Git with CI compatibility checks; partitioning by a key that spreads load; stream processing writing bronze tables in object storage; per-event or per-domain pipelines generated from config; quotas and cost per team; lateness, lag and delivery-rate monitoring; replay from storage; PII tagging and masking. Size Kafka partitions and retention from peak throughput and consumer lag tolerance.</details>

**🧩 5. A mobile app release starts sending a field as a string instead of an integer, and the pipeline for that event stops. What should have happened?**
<details markdown="1"><summary>Model answer</summary>The app's schema change should have failed CI against the registry. Since mobile events come as raw JSON, the pipeline should validate and route bad records to a quarantine table with the reason, keep processing good ones, and alert the owning team, instead of stopping. Then fix the app or evolve the schema properly (new field, migrate, deprecate).</details>
