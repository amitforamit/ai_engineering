# 🏢 Company case studies: how real teams built their data systems

Fifteen engineering write-ups from the companies themselves, each turned into a study page with **what problem they had, how they built it, a diagram, the design trade-offs, the implementation challenges, how you'd do it on Databricks, and five interview questions with hidden model answers**.

The list comes from a post you shared (José Siles, December 2026; see [field note 14.7](../resources/field-notes.md#147-fifteen-engineering-case-studies-read-one-a-day)). The explanations and diagrams here are written for this course; numbers are the companies' own, linked to the source on every page.

[← Curriculum home](../README.md) · [Weekly system design](../system-design/README.md)

---

## How to use them

- **Read each one in the week it belongs to** (column "Week"). It takes about 15 minutes: read sections 1–3, then try the interview questions before opening the answers.
- **Steal the shape for your own stories.** Every page follows problem → design → trade-offs → challenges → results. That's how to tell your project in an interview.
- These complement the weekly **SD-NN** case studies: SD pages make you design a system; these show what real teams actually chose.

## Catalog

| # | Company: topic | Main ideas | Week |
|---|---|---|---|
| [CS-01](CS-01-openai-postgres.md) | OpenAI: one PostgreSQL primary behind ChatGPT | Read replicas, pooling, cache leasing, moving writes out, protecting the source from CDC | 12 |
| [CS-02](CS-02-discord-messages.md) | Discord: storing trillions of messages | Hot partitions (skew), request coalescing, zero-downtime migration | 4, 12, 26 |
| [CS-03](CS-03-netflix-maestro.md) | Netflix: orchestrating workflows with Maestro | For-each, run strategies, retries, safe parameters | 10 |
| [CS-04](CS-04-shopify-bfcm.md) | Shopify: the data platform on Black Friday | Tiering, freshness SLOs, load testing with real levers | 10, 13 |
| [CS-05](CS-05-notion-data-lake.md) | Notion: a data lake for 200 billion blocks | CDC from 480 shards, update-heavy upserts, bootstrap without a gap | 5–6 |
| [CS-06](CS-06-spotify-events.md) | Spotify: a trillion events a day | Schema-driven platform, central anonymisation, lateness alerts | 6–7 |
| [CS-07](CS-07-datadog-husky.md) | Datadog: Husky event store | Storage-compute separation, compaction, tenant isolation | 4 |
| [CS-08](CS-08-uber-incremental-hudi.md) | Uber: incremental ETL with Hudi | Incremental reads, ordered upserts, write-audit-publish | 5–6 |
| [CS-09](CS-09-pinterest-cdc.md) | Pinterest: CDC into Iceberg | Change ledger + merged base table, merge-on-read | 5–6 |
| [CS-10](CS-10-stripe-billing-analytics.md) | Stripe: real-time Billing analytics | Stateful streaming, query-time aggregation, recomputing history | 7 |
| [CS-11](CS-11-cloudflare-jetflow.md) | Cloudflare: Jetflow ingestion | Columnar end to end (Arrow), finding the real bottleneck | 3–4 |
| [CS-12](CS-12-slack-emr-ssh-to-rest.md) | Slack: 700+ EMR jobs off SSH | API job submission, service identities, phased migration | 10–11 |
| [CS-13](CS-13-meta-ingestion-migration.md) | Meta: migrating ingestion at scale | Shadow → reverse shadow → cleanup, automated promotion | 26 |
| [CS-14](CS-14-airbnb-iceberg.md) | Airbnb: warehouse ingestion to Iceberg + Spark 3 | Metastore bottleneck, table formats, AQE | 2, 4 |
| [CS-15](CS-15-doordash-iguazu.md) | DoorDash: Kafka + Flink event platform | Schemas at build time, S3 stage, per-event pipelines | 6–7 |

## By course week

| Week | Read |
|---|---|
| 2 (file formats) | CS-14 |
| 3–4 (Spark internals, layout) | CS-11, CS-07, CS-02 |
| 5–6 (Delta, ingestion, CDC) | CS-05, CS-08, CS-09 |
| 6–7 (streaming) | CS-06, CS-15, CS-10 |
| 10–11 (orchestration, CI/CD, security) | CS-03, CS-04, CS-12 |
| 12 (serving) | CS-01 |
| 26 (migration) | CS-13, CS-02 |

## Source notes

- **Meta (CS-13):** the post's title said "exabyte-scale"; Meta's article describes petabytes a day and gives no exabyte figure.
- **Airbnb (CS-14):** the original article couldn't be loaded when this was written; figures come from a detailed third-party summary and are marked as such.
- **Pinterest (CS-09):** facts were taken from InfoQ's summary of Pinterest's original post, which is linked as the source.
