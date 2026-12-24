# 🏢 CS-06 — Spotify: collecting a trillion events a day

| | |
|---|---|
| **Source** | [Data Platform Explained, Part II](https://engineering.atspotify.com/2024/5/data-platform-explained-part-ii) (Spotify Engineering, 2024) · background: [Spotify's event delivery: the road to the cloud](https://engineering.atspotify.com/2016/2/spotifys-event-delivery-the-road-to-the-cloud-part-i) |
| **Scale (as published)** | 1+ trillion events a day · ~1,800 event types · 38,000+ scheduled pipelines |
| **Read it with** | Weeks 6–7 (ingestion and streaming), Day 57 (data contracts), Week 11 (governance) |
| **The lesson in one line** | Make the event schema the only thing a team writes, and let the platform build everything else from it. |

[← Case studies home](README.md) · [Curriculum home](../README.md)

---

## 1. The problem

Every play, skip, search and ad impression is an event. Hundreds of teams want to add new events and read others' events. If each team builds its own queue, anonymisation and storage, you get 1,800 slightly different pipelines, inconsistent privacy handling and no way to upgrade them all. The platform has to make adding an event easy, keep personal data protected, and let the infrastructure team change internals without breaking anyone.

## 2. How they built it

- **Client SDKs** let feature teams send events from apps.
- **The event schema is the contract.** A team defines a schema; custom **Kubernetes operators** then deploy the event's resources automatically: a Pub/Sub queue, an **anonymisation** pipeline (using internal key-handling systems), and streaming jobs.
- **Processing** runs as scheduled workflows on BigQuery, Flink or Dataflow; most pipelines use **Scio**, a Scala API for Apache Beam.
- **Ownership is distributed.** Resource definitions live in the same repository as the pipeline code, owned by its code owners, so most changes don't need the platform team.
- **Datasets ("endpoints")** carry retention policies, access controls, lineage and quality checks; monitoring alerts on lateness and on long-running or failing workflows. Everything is visible in **Backstage**, including cost.

## 3. Diagram

```mermaid
flowchart LR
  APP[Apps with client SDK] --> GW[Event delivery<br/>internals not public]
  SCH[Event schema in repo] --> OP[Kubernetes operators]
  OP -. provisions .-> PS
  OP -. provisions .-> AN
  GW --> PS[(Pub/Sub topic<br/>per event type)]
  PS --> AN[Anonymisation<br/>keys per user]
  AN --> RAW[(Raw event datasets)]
  RAW --> WF[Scheduled pipelines<br/>Scio / Beam, Flink, BigQuery]
  WF --> DS[(Endpoints: retention,<br/>access, lineage, quality)]
  DS --> BS[Backstage: ownership,<br/>monitoring, cost]
```

## 4. Design decisions and trade-offs

| Decision | Why | What it costs |
|---|---|---|
| Schema-driven provisioning | One step for teams; consistent infrastructure | Operators and automation to build and maintain |
| Anonymise in the platform | Privacy handled once, the same way for every event | Extra stage on every event's path |
| Distributed ownership | Platform team isn't a bottleneck | Needs good defaults and guardrails |
| Lateness alerts on datasets | Consumers learn data is late before they use it | Must define "late" per dataset |

## 5. Implementation challenges

1. **Balancing flexibility, cost and developer experience** across very different use cases.
2. **Upgrades without breaking changes** when thousands of pipelines build on the platform.
3. **Automating toil and migrations**, because at 38,000 pipelines nothing manual scales.
4. The post notes event delivery internals deserve their own article, so the deep details aren't public there.

## 6. On Databricks

The pattern maps to a **data contract** (Day 57) checked in CI, events landing through Event Hubs/Kafka or Zerobus into bronze streaming tables, PII handled by column masks and tags (Day 72), and lineage plus quality monitoring from Unity Catalog (Day 73). The metadata-driven framework (Day 65) is the same idea: config in, pipelines out.

## 7. Interview questions

**🟢 1. What is a data contract?**
<details markdown="1"><summary>Model answer</summary>An agreement between a data producer and its consumers about schema, meaning, freshness and quality, stored as code and checked automatically. Breaking changes fail in CI instead of in a downstream dashboard.</details>

**🟡 2. Why anonymise events centrally instead of in each team's pipeline?**
<details markdown="1"><summary>Model answer</summary>Consistency and safety: one implementation, reviewed once, applied to every event the same way, with keys managed in one place (which also enables deleting a user's data by destroying their key). Per-team versions drift and some get it wrong.</details>

**🟡 3. How would you alert on late data rather than failed jobs?**
<details markdown="1"><summary>Model answer</summary>Track, per dataset, the expected arrival time and the latest event or partition actually present. Alert when "now minus latest" passes the SLA, even if all jobs are green. Spotify's endpoints alert on lateness for this reason.</details>

**🔴 4. Design a platform where 300 teams can add new event types without filing tickets.**
<details markdown="1"><summary>Model answer</summary>A schema registry in Git with compatibility checks; CI that, on merge, provisions the topic, bronze table, PII handling and permissions from the schema; templates for common processing; ownership metadata on every dataset; quotas and cost reporting per owner; lateness and quality monitors created by default. The platform team owns the templates and automation, not each pipeline.</details>

**🧩 5. A team renames a field in its event schema and three downstream dashboards break. How should the platform have prevented it?**
<details markdown="1"><summary>Model answer</summary>Compatibility rules in CI: renames and type changes are breaking, so they're rejected unless done as add-new-field, migrate consumers, then deprecate. Lineage shows who reads the field so owners can be notified. Versioned schemas let old and new coexist during the switch.</details>
