# 30-session learning roadmap

Each row is a 30-minute session. Day 1 is ready; subsequent lessons are developed as we progress and adapted to your runtime and experience.

| Day | Topic | Practical interview outcome |
| --- | --- | --- |
| 1 | Spark DataFrames, driver/executors, lazy evaluation | Filter and project records; explain where work runs. |
| 2 | Explicit schemas, types, null semantics | Handle missing values and casts deliberately. |
| 3 | Column expressions and built-in functions | Transform data without Python row loops. |
| 4 | Aggregations and grouping | Produce metrics and reason about shuffle. |
| 5 | Joins, duplicate keys, null keys | Prevent accidental row multiplication. |
| 6 | Window functions and deterministic deduplication | Choose the latest event with a tie-breaking policy. |
| 7 | Checkpoint: batch transformation | Solve a small pipeline task and explain the plan. |
| 8 | Partitions, tasks, stages, shuffles | Relate a query plan to distributed work. |
| 9 | explain and Spark UI metrics | Diagnose expensive operators using evidence. |
| 10 | Join strategies and broadcast tradeoffs | Choose a strategy from sizes and execution evidence. |
| 11 | Skew and adaptive query execution | Diagnose long-tail tasks and evaluate mitigation. |
| 12 | repartition, coalesce, output files | Balance parallelism, skew, and file sizes. |
| 13 | Caching, persistence, recomputation | Decide when reuse justifies memory cost. |
| 14 | Checkpoint: performance incident | Explain a slow job and propose a measurable experiment. |
| 15 | Delta Lake transactions and table history | Explain reliable table updates and isolation concepts. |
| 16 | MERGE and idempotent incremental loads | Handle duplicate source keys and replay safely. |
| 17 | Schema enforcement and evolution | Design a controlled schema-change policy. |
| 18 | Table layout and maintenance | Compare partitioning and available clustering options; discuss retention. |
| 19 | Incremental ingestion and Auto Loader concepts | Explain discovery, schema tracking, and recovery. |
| 20 | Structured Streaming fundamentals | Distinguish bounded and unbounded processing and triggers. |
| 21 | Checkpoint: incremental pipeline | Walk through replay, late data, and partial failure. |
| 22 | Event time, watermarks, streaming state | Explain lateness and state-growth tradeoffs. |
| 23 | Streaming checkpoints and sink guarantees | State assumptions behind processing guarantees. |
| 24 | Unity Catalog and storage access | Trace catalog/schema/table/volume access and identity. |
| 25 | Jobs, dependencies, retries, parameters | Design recoverable orchestration and observability. |
| 26 | Data quality, testing, deployment | Test transformations and define release checks. |
| 27 | Python UDFs, pandas UDFs, serialization | Compare built-in expressions with Python execution. |
| 28 | Senior system design | Design a batch/stream lakehouse with SLAs and cost constraints. |
| 29 | Mock interview | Timed coding, execution-plan review, incident discussion. |
| 30 | Review and next cycle | Revisit weak areas and build a targeted follow-up plan. |

For each answer, use: assumptions -> approach -> evidence -> failure modes -> tradeoffs. Avoid memorized tuning values and unsupported claims about exactly-once behavior or maximum concurrency.
