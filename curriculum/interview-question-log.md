# Real Interview Question Log

Real questions from interviews you or your network attend go here. Each one gets a model answer, a difficulty level, a topic, and the curriculum day where it's practised. It then appears in that day's 🎯 Interview section and in the next weekly review.

**How to add one:** share the question in chat (text or screenshot), with the company and round if you know them. It will be answered, filed here and linked into the right lesson.

| Field | Meaning |
|---|---|
| ID | `RQ-###`, in the order received |
| Source | Company / round / date (or "LinkedIn post") |
| Level | 🟢 Easy · 🟡 Medium · 🔴 Hard · 🧩 Tricky |
| Day | Curriculum day where it's practised |

---

## Summary

| ID | Question (short) | Source | Topic | Level | Day |
|---|---|---|---|---|---|
| RQ-001 | Top 2 highest salaries per department | NTT DATA, round 1 (LinkedIn post) | SQL | 🟢 | [8](SYLLABUS.md#week-2--spark-sql-semi-structured-data-and-tricky-types) |
| RQ-002 | Pipeline failed halfway; rerun made revenue jump 40%: why and how to prevent? | Senior DE (LinkedIn post) | Idempotency | 🧩 | [6](phase-1-data-engineering/week-01-foundations/day-006-mini-project-medallion-v0.md) |
| RQ-003 | Your billion-row Delta table returns 10 rows slowly: why? | Senior DE (LinkedIn post) | Delta layout | 🔴 | [24](SYLLABUS.md#week-4--performance-tuning-and-data-layout) |
| RQ-004 | Design an SCD pipeline supporting Type 1 and Type 2 at high scale | Microsoft (LinkedIn post) | Modelling / Delta | 🔴 | [31](SYLLABUS.md#week-5--delta-lake-deep-dive) |
| RQ-005 | Join a 2 TB table with a 200 MB table | Microsoft (LinkedIn post) | Spark joins | 🟡 | [17](SYLLABUS.md#week-3--spark-internals-how-your-code-actually-runs) |
| RQ-006 | Hourly pipeline shows duplicates downstream: debug step by step | Microsoft (LinkedIn post) | Reliability | 🧩 | [41](SYLLABUS.md#week-6--incremental-ingestion-and-structured-streaming-basics) |
| RQ-007 | Design an incremental load: detect new/changed rows; what if it fails halfway? | Data engineer, SpringerNature (LinkedIn post) | Incremental / idempotency | 🧩 | [W6](SYLLABUS.md#week-6--incremental-ingestion-and-structured-streaming-basics) · drill 2.5 |
| RQ-008 | `NOT IN` returns 0 rows for "customers who never ordered": why? | SQL interview kit (LinkedIn post) | SQL NULL semantics | 🟡 | [4](phase-1-data-engineering/week-01-foundations/day-004-aggregations-joins-spark-sql.md) · drill 1.15 |
| RQ-009 | Latest record per customer, then: ties? NULLs? MAX + join? keep all ties? | SQL interview (LinkedIn post) | Window functions | 🟡 | [W2](SYLLABUS.md#week-2--spark-sql-semi-structured-data-and-tricky-types) · drill 1.17 |
| RQ-010 | Production pipeline failed / stuck at 2 AM: what do you check first? | Senior DE, Bank of America (LinkedIn post) | Debugging / operations | 🧩 | [W3](SYLLABUS.md#week-3--spark-internals-how-your-code-actually-runs) |
| RQ-011 | "Are you sure?": review a SQL snippet; solve it another way | Analytics startup interview (LinkedIn post) | AI-era code review | 🧩 | [W14](SYLLABUS.md#week-14--data-engineering-interview-sprint) · drill 1.16 |
| RQ-012 | Ingest PDF and image files and make them queryable: design it | DE round 2 (LinkedIn post) | Unstructured ingestion | 🔴 | [W16](SYLLABUS.md#week-16--embeddings-and-retrieval) |

Earlier questions from your LinkedIn screenshots (80+) are already answered in the [question bank](../01-data-engineering/interview-prep/02-question-bank.md), and each lesson links the relevant ones.

---

## Question lists from interview reports (December 2026)

Full question lists shared in posts (NTT DATA rounds, "Microsoft keeps asking", Azure data engineer lists, a 4.5-year/31 LPA round, a technical round 2). Each maps to where you practise it, so you can check: *do I have an answer for this yet?*

| Question | Practise in |
|---|---|
| Top 2 salaries per department · 2nd highest salary · detect duplicates | Drills 1.1, 1.2, 1.4 · [W2](SYLLABUS.md#week-2--spark-sql-semi-structured-data-and-tricky-types) |
| INNER vs LEFT JOIN with a real example | Day 4, drill 1.14, drill 1.6 |
| Handling NULLs in SQL and PySpark | Day 3, drill 1.15 |
| Reverse a string without built-ins · list vs tuple vs dict | Python track (`01-data-engineering/tracks/python`) |
| Indexing in SQL (and its lakehouse equivalent) | [W4](SYLLABUS.md#week-4--performance-tuning-and-data-layout): data skipping, liquid clustering, [layout first](resources/field-notes.md#5-performance-fix-the-layout-before-the-compute) |
| End-to-end Azure pipeline you built | [SD-01](system-design/SD-01-retail-pos-nightly-batch.md), Azure labs A2/A4, Projects 1–2 |
| ADF incremental loads | Lab A4 · drill 2.5 · RQ-007 |
| ADLS Gen2 vs Blob Storage | Lab A2 (hierarchical namespace, ACLs, atomic renames) |
| Delta Lake vs Parquet | Day 5 |
| Late-arriving / out-of-order data (batch, streaming, time series) | [W7](SYLLABUS.md#week-7--streaming-deep-dive), drill 04, [late data](resources/field-notes.md#3-late-data-three-techniques-three-problems) |
| Star vs snowflake schema · OLAP vs OLTP · logs model for fast writes | [W12](SYLLABUS.md#week-12--data-modelling-and-serving) |
| Optimise a slow Spark job · job 3× slower · data skew · TB-scale design | [W3](SYLLABUS.md#week-3--spark-internals-how-your-code-actually-runs), [W4](SYLLABUS.md#week-4--performance-tuning-and-data-layout), RQ-010 |
| Join strategies · two huge tables · 2 TB with 200 MB | [W3](SYLLABUS.md#week-3--spark-internals-how-your-code-actually-runs), RQ-005 |
| Partitioning strategies · partitioning vs bucketing | [W4](SYLLABUS.md#week-4--performance-tuning-and-data-layout) |
| SCD Type 1 vs 2 · SCD at high scale · SCD2 in Spark | [W5](SYLLABUS.md#week-5--delta-lake-deep-dive), drill 03, RQ-004 |
| Data quality framework (freshness, uniqueness, null rates, drift) | Day 6, drill 05 |
| Idempotency, with a real failure example · hourly duplicates downstream | RQ-002, RQ-006, drills 2.1–2.4 |
| Schema evolution (new column in JSON / Avro / Parquet) | [W6](SYLLABUS.md#week-6--incremental-ingestion-and-structured-streaming-basics) |
| Batch vs streaming · Kafka vs Kinesis vs Pub/Sub · delayed Kafka messages | [W6](SYLLABUS.md#week-6--incremental-ingestion-and-structured-streaming-basics), [W7](SYLLABUS.md#week-7--streaming-deep-dive), lab A3 |
| Near-real-time ingestion of millions of events per minute · real-time financial transactions | [W7](SYLLABUS.md#week-7--streaming-deep-dive), [W13](SYLLABUS.md#week-13--project-2-real-time-messaging-analytics), SD-07, SD-14 |
| Data consistency across distributed systems | [W5](SYLLABUS.md#week-5--delta-lake-deep-dive) (Delta ACID), [W14](SYLLABUS.md#week-14--data-engineering-interview-sprint) |
| Migrate an on-prem warehouse to the cloud · convert stored procedures · prove migrated data is right | SD-26, [W26](SYLLABUS.md#week-26--portfolio-and-certifications) (Day 180 migration lab), [JD coverage map Q2–Q3](resources/jd-coverage-map.md#likely-interview-questions-from-these-jds) |
| PII protection, compliance, row-level access control · multi-cloud secure access | [W11](SYLLABUS.md#week-11--governance-and-security-unity-catalog), lab A6, OpenSharing / federation (Day 74) |
| Monitoring for pipelines · pipeline fails at peak hours · backfill without affecting production | [W10](SYLLABUS.md#week-10--orchestration-testing-and-cicd), [W11](SYLLABUS.md#week-11--governance-and-security-unity-catalog), RQ-010, SD-21 |
| Ingest PDFs and images and make them queryable | [W16](SYLLABUS.md#week-16--embeddings-and-retrieval) (Day 108), Day 102 (`ai_parse_document`), RQ-012 |
| Medallion layers and why | Day 6 |
| Behavioural: production issue under pressure, conflicting stakeholders, explaining to non-technical people, unrealistic deadlines, "why us?" | [W14](SYLLABUS.md#week-14--data-engineering-interview-sprint), [07-behavioral.md](../01-data-engineering/interview-prep/07-behavioral.md) |

---

## Entries

<!-- New entries go below, newest first. Template:

### RQ-### · <short title>
- **Source:** <company, round, date>
- **Level / topic / day:** <🟡 Medium> · <topic> · Day <n>
- **Question:** <full wording as asked>

**Model answer:** <short answer first, then explanation and example>

**Follow-ups they may ask:** <list>
-->

### RQ-002 · Rerun after a partial failure inflated revenue by 40%
- **Source:** LinkedIn post by a principal data engineer (Dec 2026)
- **Level / topic / day:** 🧩 Tricky · Idempotency · Day 6
- **Question:** "Yesterday's data pipeline failed halfway. You reran it this morning and suddenly the company's revenue went up by 40%. What went wrong, and how would you prevent it from happening again?"

**Model answer:** the write wasn't idempotent. The failed run had already committed part of the data (appends without one atomic transaction), and the rerun appended the full day again, so those rows were counted twice. To fix the data: remove the duplicates by replacing that date's partition from source, or restore the table to its version before the failed run (Delta `RESTORE`) and rerun once. To prevent it: write with `MERGE` on the business key, or atomically overwrite the date slice (`replaceWhere`); add a uniqueness check on `order_id` that fails the job; reconcile daily totals with the source.

**Follow-ups:** "How would you detect this automatically?" (uniqueness test + reconciliation) · "What if the source itself sends duplicates?" (deduplicate within the batch before the MERGE) · "Is overwrite always safe?" (only for the slice you fully reload).
