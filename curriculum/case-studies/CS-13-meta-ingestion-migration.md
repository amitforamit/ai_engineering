# 🏢 CS-13 — Meta: migrating data ingestion at Meta scale

| | |
|---|---|
| **Source** | [Migrating data ingestion systems at Meta scale](https://engineering.fb.com/2026/05/12/data-infrastructure/migrating-data-ingestion-systems-at-meta-scale/) (Engineering at Meta, May 2026) · earlier, related: [Tulip: modernizing Meta's data platform](https://engineering.fb.com/2023/01/26/data-infrastructure/tulip-modernizing-metas-data-platform/) |
| **Scale (as published)** | Several **petabytes** of social-graph data scraped incrementally every day · tens of thousands of ingestion jobs · 100% of the workload moved and the old system retired. (The LinkedIn post called it "exabyte-scale"; the original says petabytes a day and gives no exabyte figure.) |
| **Read it with** | Week 26 (legacy migration lab, Day 180, SD-26), Day 61 (reconciliation levels), Week 6 (CDC) |
| **The lesson in one line** | Migrate job by job through shadow → reverse shadow → cleanup, with automated pass/fail checks deciding each promotion. |

[← Case studies home](README.md) · [Curriculum home](../README.md)

---

## 1. The problem

Meta copies its social-graph data from MySQL into the data warehouse using **change data capture**. The old system was built from customer-owned pipelines and became **unstable under stricter landing-time requirements** (data had to arrive in the warehouse sooner and more reliably). Meta moved to a **self-managed warehouse ingestion service**. The hard part wasn't the new system; it was moving tens of thousands of running jobs without breaking anyone's data.

## 2. How they did it

**Every job goes through the same lifecycle:**

1. **Shadow:** the new job writes to a *shadow table*, compared with the production table the old job still writes.
2. **Reverse shadow:** roles swap. The new job writes production; the old one becomes the shadow, so rollback is instant.
3. **Cleanup:** the old shadow job is removed.

**Promotion is automatic, by criteria:**
- no data-quality difference (row counts and checksums),
- no landing-latency regression,
- no resource-usage regression.

A data-quality tool logged mismatches to **Scuba** (Meta's real-time analytics store) and is still used to validate releases. Tooling promoted and demoted jobs between stages; dashboards tracked progress. Jobs were moved **in batches** within limited capacity, jobs with known open bugs were held back, and old snapshot partitions were reused to avoid expensive full dumps.

## 3. Diagram

```mermaid
flowchart LR
  MY[(MySQL<br/>social graph)] -- CDC --> OLD[Old ingestion job]
  MY -- CDC --> NEW[New ingestion service job]
  subgraph S1[1. Shadow]
    OLD --> PROD1[(Production table)]
    NEW --> SH1[(Shadow table)]
  end
  subgraph S2[2. Reverse shadow]
    NEW2[New job] --> PROD2[(Production table)]
    OLD2[Old job] --> SH2[(Shadow table)]
  end
  PROD1 --> CMP{Compare: counts, checksums,<br/>landing latency, resources}
  SH1 --> CMP
  CMP -- pass --> S2
  CMP -- fail --> HOLD[Demote / hold job]
  S2 --> S3[3. Cleanup: remove old job]
```

## 4. Design decisions and trade-offs

| Decision | Why | What it costs |
|---|---|---|
| Shadow before switching | Prove equality on real data before users depend on it | Double compute and storage during shadowing |
| Reverse shadow phase | Instant rollback after the switch | Still running two jobs a while longer |
| Automated promotion criteria | Tens of thousands of jobs can't be judged by hand | Criteria must be right; false passes are costly |
| Batches within capacity | Shadowing everything at once wasn't affordable | Longer overall timeline |
| Reuse old snapshot partitions | Full dumps are slow and expensive | Must trust the old snapshots |

## 5. Implementation challenges

1. **CDC spreads bad data.** A bug writes bad rows, and later changes build on them. They marked bad partitions in metadata to stop propagation and backfilled them during rollback.
2. **Full dumps are expensive,** so creating jobs while known bugs were open would have meant repeated re-dumps; those jobs waited.
3. **Limited capacity** for running old and new side by side.

The post reports the full move and the retirement of the old system, but no numbers for latency or cost improvement: treat the benefits as qualitative.

## 6. On Databricks

This is the playbook for Day 180's legacy migration and SD-26: run the new pipeline into a shadow schema, reconcile in levels (schema → counts → aggregates → row hashes, Day 61), automate the pass/fail, switch readers with a view or table swap, keep the old pipeline as the shadow for a rollback window, then retire it. Lakebridge's reconciler automates the comparison step for warehouse migrations.

## 7. Interview questions

**🟢 1. What is shadow testing in a data migration?**
<details markdown="1"><summary>Model answer</summary>Running the new pipeline in parallel on real input, writing to a separate table, and comparing its output with the current production output, before anyone reads from the new one. It finds differences without risk to users.</details>

**🟡 2. Why add a "reverse shadow" phase after switching?**
<details markdown="1"><summary>Model answer</summary>After the new pipeline becomes production, the old one keeps running as the shadow. If something only shows up under real usage, you switch back instantly with current data, instead of rebuilding the old pipeline's output.</details>

**🟡 3. What checks would you automate to decide a job is safe to promote?**
<details markdown="1"><summary>Model answer</summary>Row counts per partition, checksums or row hashes on key columns, aggregates on money columns, schema equality, landing time (no later than before), and resource use (no big regression). All must pass for N consecutive runs before promotion.</details>

**🔴 4. You must migrate 5,000 ingestion jobs to a new platform with a small team. Design the programme.**
<details markdown="1"><summary>Model answer</summary>Inventory and group jobs by pattern; build a generic job template so most jobs are config; automate creation, shadowing, comparison and promotion; set clear criteria; migrate in batches by risk (simple first), holding jobs with known issues; dashboards for progress and failures; rollback per job; deprecate the old system's creation path early so new jobs don't land there; retire it when 100% are promoted.</details>

**🧩 5. During shadowing, counts match but checksums differ for 3% of partitions. What do you do?**
<details markdown="1"><summary>Model answer</summary>Don't promote those jobs. Diff the rows: typical causes are type or precision differences, time-zone handling, NULL vs empty string, ordering of duplicate keys, or the shadow reading the source at a different moment. Decide whether the new behaviour is a bug or a fix the business accepts; fix and re-run until checks pass; keep the old job in production meanwhile.</details>
