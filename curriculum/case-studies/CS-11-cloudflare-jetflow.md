# 🏢 CS-11 — Cloudflare: Jetflow, a faster ingestion framework

| | |
|---|---|
| **Source** | [Building Jetflow: a framework for flexible, performant data pipelines at Cloudflare](https://blog.cloudflare.com/building-jetflow-a-framework-for-flexible-performant-data-pipelines-at-cloudflare/) (Cloudflare blog, 2025) |
| **Scale (as published)** | Petabyte-scale lake · ~141B rows a day to ingest · longest job 48 h and 300 GB RAM → 5.5 h and 4 GB · 2–5M rows/second per connection |
| **Read it with** | Weeks 3–4 (Spark internals, writing efficient code, Days 15, 26), Day 11 (Arrow), Day 25 (when not to use Spark) |
| **The lesson in one line** | Most ingestion time is spent converting data, not moving it; keep it columnar end to end and stop allocating per row. |

[← Case studies home](README.md) · [Curriculum home](../README.md)

---

## 1. The problem

Cloudflare's BI team ingests thousands of tables a day from PostgreSQL, ClickHouse, Salesforce and more into a petabyte-scale lake, about 141 billion rows a day. Their existing ELT tool couldn't keep up (some jobs took around 24 hours), and other off-the-shelf tools weren't clearly better. Requirements: much higher throughput with less memory, per-table migration with output identical to the old Parquet (so downstream Spark didn't change), config in version-controlled YAML, flexible execution (threads, containers, machines), and local testing of every stage.

## 2. How they built it

- **Three stage types:** **consumers** read a source, **transformers** apply chainable operations to the stream, **loaders** write the result.
- **Units of work:** a run is split into deterministic **partitions** (so a failed piece can be retried idempotently) and non-deterministic **batches** (for streaming and parallelism).
- **Apache Arrow everywhere** as the in-memory format between stages. An early custom type system caused compatibility pain; Arrow fixed that and cut garbage-collection pressure in Go: 8,192 rows × 10 columns is about 10 allocations instead of 8,192.
- **ClickHouse source:** more connections didn't help because the driver was the bottleneck; switching to a driver that reads ClickHouse's native column blocks reached millions of rows/second per connection.
- **PostgreSQL source:** skipping reflection-based row scanning and decoding raw bytes per column type gave near-zero allocations per row and about 600,000 rows/second per connection.

## 3. Diagram

```mermaid
flowchart LR
  subgraph Sources
    PG[(PostgreSQL)]
    CH[(ClickHouse)]
    SF[(Salesforce, APIs)]
  end
  PG --> C1[Consumer<br/>raw bytes per column type]
  CH --> C2[Consumer<br/>native column blocks]
  SF --> C3[Consumer]
  C1 --> AR[[Arrow record batches]]
  C2 --> AR
  C3 --> AR
  AR --> T[Transformers<br/>chainable]
  T --> L[Loader<br/>Parquet, same schema as legacy]
  L --> LAKE[(Data lake<br/>read by Spark)]
  CFG[YAML config in Git] -.-> C1
  CFG -.-> T
  CFG -.-> L
```

## 4. Design decisions and trade-offs

| Decision | Why | What it costs |
|---|---|---|
| Build instead of buy | No tool was clearly faster at their scale | A framework to own (they plan to open-source it) |
| Arrow as the one internal format | Interoperable stages, columnar, few allocations | Tied to Arrow's type system |
| Deterministic partitions | Retry only the failed piece, idempotently | Partitioning logic per source |
| Match legacy Parquet exactly | Migrate table by table; downstream unchanged | Constrains output choices |
| Per-source driver tuning | The driver, not the network, was the bottleneck | Source-specific code |

## 5. Implementation challenges

1. **Finding the real bottleneck.** Adding ClickHouse connections didn't help; profiling showed the client driver couldn't keep up.
2. **Garbage collection in Go** at billions of rows: per-row objects were the hidden cost.
3. **A custom type system** first, then a switch to Arrow after compatibility problems.

**Results reported:** the 19B-row job from 48 h and 300 GB to 5.5 h and 4 GB (100×+ less memory-time); throughput per connection from 60–80k to 2–5M rows/second; 77B records a day ingested as of July 2025.

## 6. On Databricks

The same lesson shows up in PySpark: a row-at-a-time Python UDF serialises every row to Python, while built-ins and pandas UDFs pass **Arrow** batches (Day 11). Reading over JDBC without `partitionColumn` gives one task doing all the work (Day 36). And before tuning, measure where time goes (query profile, Day 18). Lakeflow Connect is the "buy" option; Jetflow shows when teams still build.

## 7. Interview questions

**🟢 1. Why is a columnar in-memory format like Arrow faster than row objects?**
<details markdown="1"><summary>Model answer</summary>Values of one column sit together, so operations run in tight loops (and vectorised CPU instructions), memory is allocated per column batch instead of per row, and data can move between systems without converting each value. Row objects mean per-row allocation and serialisation.</details>

**🟡 2. Adding more connections to the source didn't speed up ingestion. What do you check?**
<details markdown="1"><summary>Model answer</summary>Where the time goes: client CPU (deserialisation, driver), network, source query time, or the writer. If the client is at 100% CPU, the driver or conversion is the bottleneck, as at Cloudflare; more connections just add contention. Profile, then fix the slowest stage.</details>

**🟡 3. Why split work into deterministic partitions?**
<details markdown="1"><summary>Model answer</summary>So a retry reprocesses exactly the same slice and produces the same output, which makes retries idempotent and lets you rerun one failed piece instead of the whole job.</details>

**🔴 4. You must ingest 50 TB from PostgreSQL into Delta as cheaply as possible. Plan it.**
<details markdown="1"><summary>Model answer</summary>Avoid hammering the primary: read from a replica or a snapshot export. Split tables into ranges on an indexed key for parallel reads; read in a columnar-friendly way (COPY to files or a parallel JDBC read with partitionColumn/bounds, fetch size tuned); write Parquet/Delta in large files; checkpoint per range so failures resume; validate counts and checksums per range; then switch to CDC for ongoing changes.</details>

**🧩 5. A PySpark job using a Python UDF to parse one column takes 2 hours; the rest of the job takes 5 minutes. What's happening and what do you do?**
<details markdown="1"><summary>Model answer</summary>The UDF moves every row between the JVM and Python and runs row by row, the same per-row cost Jetflow removed. Replace it with built-in functions (from_json, regexp_extract, etc.), or a pandas UDF that processes Arrow batches. Check the plan to confirm the UDF stage dominates.</details>
