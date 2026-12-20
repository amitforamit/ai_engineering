# Data System Design (worked designs)

System design rounds are judged less on the "right" architecture and more on **process**: clarifying requirements, estimating, justifying choices with trade-offs, and covering failure modes. This guide gives a 6-step framework, then six designs worked through with it.

Mentored practice: [architecture track](../tracks/architecture/ROADMAP.md) (its `INTERVIEW_FRAMEWORK.md` goes deeper).

---

## The 6-step framework (35–40 minutes)

| Step | Time | What you do | Example questions to ask or answer |
|---|---|---|---|
| 1. Clarify | 5 min | Sources, volume, latency, consumers, correctness, compliance, budget | "How many events per second at peak?" "How fresh must the dashboard be?" "Any PII?" |
| 2. Estimate | 3 min | Back-of-envelope numbers with units | "50k events/s × 1 KB = 50 MB/s ≈ 4.3 TB/day" |
| 3. High-level flow | 7 min | Ingest → store → process → serve → orchestrate → observe; draw boxes | Bronze / Silver / Gold, streaming vs batch paths |
| 4. Choices + trade-offs | 10 min | Each technology with one reason and one trade-off | "Kafka for replay and ordering; costs ops effort, so use a managed service" |
| 5. Reliability | 7 min | Idempotency, late data, schema evolution, backfills, quality, DR | "Replays are safe because the sink MERGEs on `txn_id`" |
| 6. Operations | 5 min | Monitoring, security, cost, next steps | "Alert on consumer lag above 2 minutes" |

**Estimation cheat sheet:** 1 day ≈ 86,400 s (use 100k for quick maths) · 1M events/day ≈ 12/s · 1 KB × 1B rows = 1 TB · Parquet/Delta usually compresses JSON 5–10×.

---

## Design 1: Real-time pipeline for millions of financial transactions

**Step 1: Clarify (example answers from the interviewer)**
- Card transactions from 3 payment processors, about 20M a day, peaking at **50k per second** during sales.
- Fraud scoring must happen within **2 seconds**; dashboards within 1 minute; finance reports daily, and must **reconcile exactly** with the ledger.
- Card numbers are PCI data. Retention: 7 years.

**Step 2: Estimate**
- 50k/s × 1.5 KB ≈ 75 MB/s at peak. Daily: 20M × 1.5 KB ≈ 30 GB raw JSON, ≈ 5 GB as Delta.
- 7 years ≈ 13 TB in Delta: modest for object storage.

**Step 3: High-level flow**
```mermaid
flowchart LR
    P1[Processor A] --> K
    P2[Processor B] --> K
    P3[Processor C] --> K
    K[(Kafka / Event Hubs<br/>topic: transactions<br/>96 partitions, key=account_id)]
    K --> F[Fraud service<br/>feature lookup + model<br/>< 2 s]
    F --> A[(alerts topic)]
    K --> S[Structured Streaming<br/>checkpoints]
    S --> B[(Bronze: raw, append-only)]
    B --> SV[(Silver: deduped by txn_id,<br/>validated, card tokenised)]
    SV --> G1[(Gold: per-minute aggregates)]
    SV --> G2[(Gold: daily finance marts)]
    L[(Core ledger)] --> R[Daily reconciliation job]
    G2 --> R
    G1 --> D[Live dashboard]
```

**Step 4: Choices and trade-offs**

| Component | Choice | Why | Trade-off |
|---|---|---|---|
| Bus | Kafka (managed) / Event Hubs | Buffers peaks, replay from retention, per-account ordering via key | Partition count is hard to change, so size for 2× peak |
| Stream processing | Spark Structured Streaming / Lakeflow | One engine for streaming and batch; exactly-once to Delta with checkpoints | Micro-batch latency (seconds), too slow for fraud, hence a separate fraud service |
| Fraud scoring | Low-latency service + online feature store | The 2 s SLA needs a dedicated path | Two code paths to keep consistent |
| Storage | Delta, clustered by `txn_date` | ACID, MERGE, time travel for audits | Needs OPTIMIZE (streaming creates small files) |

**Step 5: Reliability**
- **Duplicates:** processors retry, so deduplicate by `txn_id` (`dropDuplicatesWithinWatermark` in-stream, plus a `MERGE` into Silver).
- **Late events:** a 1-hour watermark for real-time aggregates. The nightly finance job recomputes the full day from Silver, so late data is included there.
- **Exactly-once:** source offsets in checkpoints plus transactional Delta commits. Replays after failure are safe.
- **Schema:** Avro with a schema registry (backward compatibility enforced); a rescue column in Bronze.
- **Reconciliation:** a daily count and sum per processor vs the ledger; any difference blocks the finance report.
- **DR:** Kafka replication factor 3; Delta in geo-redundant storage; reprocess from Bronze.

**Step 6: Operations and security**
- Card numbers tokenised before Silver; raw PANs only in a restricted vault. Column masks; audit logs.
- Monitor consumer lag, end-to-end latency (event time → Gold), DLQ size, reconciliation differences, and cost per day.

---

## Design 2: Data lake vs data warehouse vs lakehouse

**Typical prompt:** "We're a retail company. Should we build a data lake or a data warehouse?"

| | Data lake | Data warehouse | Lakehouse |
|---|---|---|---|
| Storage | Files in object storage | Proprietary managed storage | Open table formats (Delta / Iceberg) on object storage |
| Schema | On read | On write | Enforced, with controlled evolution |
| Transactions | None | Full ACID | Full ACID (table log) |
| Data types | Anything: logs, images, JSON | Structured tables | Both |
| Best for | Raw history, ML, cheap retention | BI and SQL | BI, ML and streaming on one copy |
| Main risk | Becomes a "data swamp" | Cost, lock-in, weak for ML and unstructured data | Needs layout and governance discipline |

**Example answer:**
> "I'd recommend a lakehouse. POS transactions, clickstream JSON and product images land in Bronze on ADLS or S3. Silver holds cleaned, conformed Delta tables, and Gold holds star-schema marts for BI. Analysts use Databricks SQL, and data scientists train on the same Silver tables, so there's one governed copy instead of a lake plus a warehouse kept in sync. I'd add a separate warehouse only if the company had already invested heavily in one and the workload was pure BI."

---

## Design 3: Migrating an on-prem warehouse to the cloud

The full worked plan is in [M1](questions/M-system-design.md#m1-youre-tasked-with-migrating-a-large-on-prem-data-warehouse-to-the-cloud-how-would-you-plan-it-).

```mermaid
flowchart LR
    A[Assess<br/>inventory, usage, dependencies] --> B[Target design<br/>lakehouse, catalog, layers]
    B --> C[Pattern per workload<br/>lift-and-shift vs re-architect]
    C --> D[Waves<br/>low-risk first]
    D --> E[Parallel run +<br/>automated reconciliation]
    E --> F[Cut over by<br/>consumer group]
    F --> G[Decommission]
```
**Key point interviewers listen for:** an *automated* reconciliation during a parallel run (row counts, sums per column, sampled row hashes for every table), with explicit sign-off criteria.

---

## Design 4: Multi-cloud (AWS + Azure) data access

**Prompt:** "Our pipeline needs to run across AWS and Azure. Design secure, cost-effective data access."

**Design:**
- **One primary copy** of each dataset (e.g. on Azure), and **share instead of copy**: Delta Sharing exposes selected tables to AWS consumers, read-only, revocable, and audited.
- **Central governance:** one catalog decides ownership and access; lineage shows what's shared where.
- **Identity:** federate Entra ID with AWS IAM Identity Center, so the same groups govern both clouds.
- **Network:** private endpoints and links; no public storage URLs.
- **Cost:** egress is billed per GB leaving a cloud. If an AWS job scans the same 2 TB table daily, replicate *that table* incrementally once a day instead of paying egress on every scan.

**Trade-off to state:** sharing gives a single source of truth with minimal pipelines but cross-cloud read costs. Replication gives cheap local reads but a second copy to keep in sync. Choose per table, based on read frequency.

---

## Design 5: Make PDFs and images queryable

**Prompt:** "Ingest supplier invoices (PDF) and product photos, and make them queryable."

```mermaid
flowchart LR
    U[Email / upload / SFTP] --> B[(Bronze: files in volume<br/>+ metadata: path, sha256, source, received_at)]
    B --> X[Extract<br/>OCR / layout parser / vision model<br/>parser_version recorded]
    X --> S1[(Silver: invoice_header,<br/>invoice_lines)]
    X --> S2[(Silver: image_tags,<br/>captions)]
    X --> C[Chunk + embed text]
    C --> V[(Vector index)]
    S1 --> Q1[SQL / BI<br/>spend by vendor]
    S2 --> Q1
    V --> Q2[Semantic search / RAG<br/>'invoices mentioning penalty clauses']
```
**Design points:**
- **Deduplicate** re-sent files by their SHA-256 hash.
- **Version the extraction** (`parser_version`), so you can reprocess from Bronze when models improve, and compare.
- **Validate** extracted data: line items must sum to the invoice total. Send low-confidence results to human review.
- **PII:** invoices contain bank details; mask them in Silver.
- **Cost:** extraction with AI models is the expensive step. Process each file once, and re-extract only on a version change.

---

## Design 6 (your own domain): WhatsApp Business messaging analytics

**Why prepare this one:** a design from your own work (Dev Hero) is more convincing than any textbook design, and you'll know the real edge cases.

**Clarify:** 50 client businesses; 2M messages a day, peaking at 300 webhook events per second during campaigns; clients want delivery and read rates per campaign within 5 minutes, plus a monthly cost report.

**Estimate:** 2M messages × about 4 status events (sent → delivered → read, or failed) ≈ 8M events/day, at ~1 KB each ≈ 8 GB/day raw.

```mermaid
flowchart LR
    M[Meta WhatsApp<br/>Cloud API webhooks] --> W[Webhook receiver<br/>validate signature, ack fast]
    W --> Q[(Queue / Event Hubs)]
    Q --> B[(Bronze: raw webhook JSON)]
    B --> S[(Silver: message_status<br/>deduped by message_id + status)]
    S --> G1[(Gold: campaign_funnel<br/>sent / delivered / read / failed)]
    S --> G2[(Gold: cost_per_conversation<br/>by client, category, month)]
    T[(Templates, campaigns<br/>SCD2)] --> G1
    G1 --> D[Client dashboard]
```
**Edge cases that show real experience:**
- **Out-of-order statuses:** "read" can arrive before "delivered". Use status precedence (read > delivered > sent) and keep each status's own timestamp, instead of overwriting with whichever arrived last.
- **Duplicate webhooks:** Meta retries if you don't acknowledge quickly. Acknowledge first, process asynchronously, and deduplicate on `(message_id, status)`.
- **Failures:** store error codes, and report failure reasons per template (e.g. user opted out, template paused).
- **Templates change:** keep SCD2 on templates, so a campaign's stats link to the template version actually sent.
- **Multi-tenancy:** a `client_id` on every row, with row filters so each client's dashboard sees only its own data.
- **Cost:** pricing is per conversation and category. Model conversations (24-hour windows) explicitly in Silver.

---

### Practice
Each week, do one design on paper or a whiteboard in 35 minutes. Then score yourself on: requirements asked · numbers estimated · flow drawn · trade-offs stated · idempotency · late data · quality · security · monitoring. Every miss is the next thing to practise.
