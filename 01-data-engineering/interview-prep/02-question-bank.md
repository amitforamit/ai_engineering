# Question Bank

These are real questions from recent data engineering interviews (Microsoft, NTT DATA, Azure DE roles and others, 2025–26). Duplicates are merged, and questions are grouped into 15 topics. **Every question has a detailed answer** in its topic file, in this shape:

> **Short answer:** what you'd say in the first 20 seconds
> **Explanation:** why it works
> **Example:** a concrete query, code snippet, table or scenario
> **Follow-ups / pitfalls:** what the interviewer asks next

**Frequency:** ★★★ asked in 4 or more sources · ★★ in 2–3 · ★ in 1

**How to practise:** read only the question, answer aloud for at most 2 minutes, then open the topic file and compare. Mark weak ones in [`progress-tracker.csv`](progress-tracker.csv).

---

## Topics

| | Topic | Questions | Freq |
|---|---|---|---|
| A | [SQL](questions/A-sql.md) | 9 | ★★★ |
| B | [Python](questions/B-python.md) | 3 | ★★ |
| C | [Pipeline design and load patterns](questions/C-pipeline-design.md) | 9 | ★★★ |
| D | [Data modelling](questions/D-modelling.md) | 5 | ★★★ |
| E | [Spark and performance](questions/E-spark.md) | 9 | ★★★ |
| F | [Delta Lake / lakehouse](questions/F-delta.md) | 5 | ★★★ |
| G | [Schema evolution](questions/G-schema-evolution.md) | 3 | ★★★ |
| H | [Streaming and late data](questions/H-streaming.md) | 6 | ★★★ |
| I | [Data quality](questions/I-data-quality.md) | 4 | ★★★ |
| J | [Orchestration and reliability](questions/J-orchestration.md) | 3 | ★★ |
| K | [Azure](questions/K-azure.md) | 3 | ★★ |
| L | [Governance and security](questions/L-governance.md) | 3 | ★★ |
| M | [System design](questions/M-system-design.md) | 1 + links | ★★ |
| N | [Behavioral](questions/N-behavioral.md) | 7 | ★★★ |
| O | [Rapid-fire](questions/O-rapid-fire.md) | 15 | — |

---

## All questions at a glance

### A. SQL ★★★ ([answers](questions/A-sql.md))
- A1. Top 2 highest salaries per department ★★★
- A2. Second-highest salary ★★★
- A3. Employees earning more than their direct manager ★★
- A4. Detect duplicates; keep only one ★★★
- A5. Users with more than 20 critical orders every week for a month ★
- A6. INNER vs LEFT JOIN, with a project example ★★
- A7. Handling NULLs in SQL and PySpark ★★
- A8. What is an index and how does it help? ★
- A9. Running total, previous row, rank without gaps ★★

### B. Python ★★ ([answers](questions/B-python.md))
- B1. Reverse a string without built-ins ★
- B2. list vs tuple vs dict, with use cases ★★
- B3. Parse and flatten nested JSON in PySpark ★★

### C. Pipeline design ★★★ ([answers](questions/C-pipeline-design.md))
- C1. Walk me through an end-to-end pipeline you built ★★★
- C2. Full vs incremental load ★★★
- C3. How does ADF handle incremental loads? ★★
- C4. Idempotency, and a failure caused by its absence ★★★
- C5. Backfill without affecting production ★★
- C6. Data lake vs data warehouse ★★
- C7. Batch vs streaming, with examples ★★
- C8. OLAP vs OLTP ★★
- C9. Make PDFs and images queryable ★

### D. Modelling ★★★ ([answers](questions/D-modelling.md))
- D1. SCD Type 1 vs Type 2, with a business case ★★★
- D2. Implement SCD2 in Spark, at scale ★★★
- D3. Star vs snowflake schema ★★
- D4. Design a sales fact table ★★
- D5. A data model for large-scale logs ★

### E. Spark ★★★ ([answers](questions/E-spark.md))
- E1. Optimise a slow Spark job ★★★
- E2. Narrow vs wide transformations ★★
- E3. Join strategies ★★
- E4. Join a 2 TB table with a 200 MB table ★★
- E5. Data skew ★★★
- E6. Partitioning vs bucketing ★★
- E7. Partitioning strategies and skew ★★
- E8. A batch job takes 3× longer: find the bottleneck ★★
- E9. Join two huge datasets that don't fit in memory ★

### F. Delta Lake ★★★ ([answers](questions/F-delta.md))
- F1. Delta Lake vs Parquet ★★★
- F2. A billion-row table returns 10 rows slowly ★★
- F3. Does Photon fix slow tables? ★
- F4. Managed vs external tables ★★
- F5. Time travel and recovering from a bad write ★

### G. Schema evolution ★★★ ([answers](questions/G-schema-evolution.md))
- G1. A producer adds a column unexpectedly ★★★
- G2. Schema evolution with Avro / Parquet / JSON ★★
- G3. A downstream system fails because of schema changes ★

### H. Streaming and late data ★★★ ([answers](questions/H-streaming.md))
- H1. Late-arriving / out-of-order data ★★★
- H2. Late data in Databricks specifically ★★
- H3. Near-real-time ingestion for millions of events per minute ★★
- H4. Kafka vs Kinesis vs Pub/Sub ★
- H5. Troubleshooting delayed Kafka messages ★
- H6. Duplicates in streaming ★★

### I. Data quality ★★★ ([answers](questions/I-data-quality.md))
- I1. How do you ensure data quality? ★★★
- I2. Design a framework for freshness, uniqueness, null rates and drift ★★
- I3. Duplicates found in production: handle and prevent ★★★
- I4. An hourly pipeline shows duplicates: debug it step by step ★★

### J. Orchestration and reliability ★★ ([answers](questions/J-orchestration.md))
- J1. Design monitoring for data pipelines ★★
- J2. A pipeline fails during peak hours ★★
- J3. Ensure reliability in production ★★

### K. Azure ★★ ([answers](questions/K-azure.md))
- K1. ADLS Gen2 vs Blob Storage ★★
- K2. A cost-efficient ADF + Databricks + ADLS pipeline ★★
- K3. Managed identity in ADF ★

### L. Governance ★★ ([answers](questions/L-governance.md))
- L1. Secure PII and stay compliant ★★
- L2. Row-level access control ★★
- L3. Multi-cloud data access ★

### M. System design ★★ ([answers](questions/M-system-design.md))
- M1. Migrate an on-prem warehouse to the cloud ★
- Further designs: [06-system-design.md](06-system-design.md)

### N. Behavioral ★★★ ([questions](questions/N-behavioral.md) · [example answers](07-behavioral.md))

### O. Rapid-fire ([15 questions with answers](questions/O-rapid-fire.md))
