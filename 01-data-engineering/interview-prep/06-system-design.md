# Data System Design

## The 6-step framework (aim for 35–40 minutes)
1. **Clarify requirements (5 min):** sources, volume (events/sec, TB/day), latency (seconds / minutes / daily), consumers (BI, ML, APIs), correctness (exactly-once? restatements?), compliance (PII), budget.
2. **High-level flow:** Ingest → Store (Bronze/Silver/Gold) → Process → Serve → Orchestrate → Observe. Draw the boxes.
3. **Choose technologies, and justify each choice with one trade-off.**
4. **Data model:** grain, keys, SCD handling, partitioning or clustering.
5. **Reliability:** idempotency, retries, checkpoints, late data, schema evolution, backfills, data quality.
6. **Operations:** monitoring (freshness, volume, quality, cost), security, scaling, and what you'd do next.

Name the trade-offs out loud: latency vs cost, simplicity vs flexibility, exactly-once vs throughput.

---

## Design 1: Real-time pipeline for millions of financial transactions
- **Clarify:** ~50k transactions/sec at peak; fraud alerts under 5 seconds; daily finance reports must reconcile exactly.
- **Ingest:** Kafka / Event Hubs, partitioned by `account_id` (keeps per-account ordering), replication factor 3, schema registry (Avro) for contracts.
- **Process:** Spark Structured Streaming / Lakeflow → **Bronze** (raw, append-only, with checkpoints) → **Silver** (dedupe by `txn_id` within a watermark; validate; SCD2 for accounts) → **Gold** (account aggregates, finance marts).
- **Fraud path:** stream features to a low-latency store and a model-serving endpoint; alerts go to a queue.
- **Correctness:** idempotent MERGE on `txn_id`; exactly-once through checkpoints plus transactional Delta sinks; a daily reconciliation against the core banking ledger.
- **Late data:** 1-hour watermark for real-time windows; a nightly batch restatement for anything later.
- **Security:** tokenise card numbers in Bronze→Silver, Unity Catalog column masks, audit logs.
- **Observe:** consumer lag, end-to-end latency, DLQ size, reconciliation diffs.

## Design 2: Data lake vs data warehouse vs lakehouse
| | Lake | Warehouse | Lakehouse |
|---|---|---|---|
| Storage | Files in object storage | Proprietary | Open table format (Delta/Iceberg) on object storage |
| Schema | On read | On write | Enforced, can evolve |
| Best for | Raw / ML / unstructured | BI, SQL | Both, on one copy of the data |
| Weakness | Governance, consistency | Cost, lock-in, ML | Needs layout discipline |
Answer: "Lakehouse by default. A dedicated warehouse only if the organisation is already standardised on one and the workload is pure BI."

## Design 3: Migrating an on-prem warehouse to the cloud
Assess (inventory tables, jobs, users and dependencies; find dead objects) → target architecture → migration pattern per workload (lift-and-shift for speed, re-platform for value) → waves, starting with low-risk marts → **parallel run with automated reconciliation** (row counts, sums, sample diffs) → cut over by consumer group → decommission. Risks: hidden dependencies, stored-procedure logic, SQL dialect differences, cost surprises.

## Design 4: Multi-cloud (AWS + Azure) data access
Avoid copying data: one primary lakehouse, shared with **Delta Sharing** (open protocol), a central catalog (Unity Catalog), federated identity (Entra ID ↔ IAM), private links, and egress budgeting. Replicate only hot, read-heavy gold tables, if latency needs it.

## Design 5: Make PDFs and images queryable
Land the binaries plus a metadata table (path, hash, source, uploaded_at) → parse (OCR / layout parser; Databricks `ai_parse_document`) → extract structured fields into a Delta table → chunk and embed text into a vector index → serve via SQL (fields) and semantic search / RAG (content). Handle reprocessing when parsers improve: version the extraction.

## Design 6 (your own domain): WhatsApp Business messaging analytics
Webhooks (sent / delivered / read / failed / inbound) → queue → Bronze (raw JSON, append-only) → Silver (dedupe by `message_id + status`; order statuses by timestamp; SCD2 for templates) → Gold (delivery and read rates by template / campaign / hour, cost per conversation, failure reasons). Late and out-of-order webhooks: watermark plus status precedence rules (read > delivered > sent). A good portfolio and interview story because it's real.

---

### Practice
Each week, take one design and do it on paper or a whiteboard in 35 minutes. Then check: did I state the volume, latency, idempotency, late data, quality, security and monitoring? If one is missing, that's the gap to work on.
