# 30-session roadmap

Every row is one 30-minute session. Lessons are developed together as you progress; Day 1 is ready now. Use checkpoint sessions to revisit weak areas before moving on.

| Day | Focus | Interview or coding outcome |
| --- | --- | --- |
| 1 | Names, objects, mutation, shallow copies | Deduplicate records without modifying input. |
| 2 | Lists, tuples, dictionaries, sets | Choose structures and explain expected lookup costs. |
| 3 | Equality, identity, hashing | Explain dictionary keys and mutable-key pitfalls. |
| 4 | Functions, scope, mutable defaults | Fix state leaking between function calls. |
| 5 | Iterables, iterators, generators | Process a large record stream lazily. |
| 6 | Comprehensions, sorting, grouping | Aggregate records and explain ordering assumptions. |
| 7 | Checkpoint: Python foundations | Timed exercise plus oral review of Days 1–6. |
| 8 | Exceptions and failure contracts | Separate malformed records from infrastructure failures. |
| 9 | Context managers and resource cleanup | Handle files safely during partial failure. |
| 10 | CSV, JSON, encodings, missing values | Parse records with an explicit validation policy. |
| 11 | datetime, time zones, Decimal | Handle timestamps and exact decimal amounts. |
| 12 | Type hints, dataclasses, interfaces | Model a validated pipeline record. |
| 13 | Modules, environments, dependencies | Explain imports and reproducible environments. |
| 14 | Checkpoint: robust ingestion | Design a small ingestion module and discuss tests. |
| 15 | Complexity and memory | Identify a quadratic transformation and improve it. |
| 16 | Profiling and benchmarking | Diagnose a bottleneck using measurements. |
| 17 | Threads, processes, the GIL | Choose an approach for I/O-bound and CPU-bound work; state runtime assumptions. |
| 18 | Async I/O, limits, cancellation | Explain bounded concurrent API ingestion. |
| 19 | Retries, timeouts, backoff | Distinguish retryable failures and duplicate side effects. |
| 20 | Idempotency, checkpoints, duplicates | Explain restart-safe incremental processing. |
| 21 | Checkpoint: resilient pipeline | Review a partial-failure and recovery scenario. |
| 22 | Unit tests, mocking, integration tests | Test behavior at system boundaries. |
| 23 | Logging and observability | Make failures diagnosable without leaking secrets. |
| 24 | Database access and transactions | Explain batching, parameterization, and transaction scope. |
| 25 | pandas and columnar processing concepts | Discuss dtypes, vectorization, chunking, and memory limits. |
| 26 | PySpark boundaries | Explain driver/executor behavior, serialization, and UDF tradeoffs. |
| 27 | SQL pushdown and incremental extraction | Choose where transformations should run. |
| 28 | Senior code review | Find correctness, maintainability, and reliability issues. |
| 29 | Mock interview | Timed Python exercise and production design discussion. |
| 30 | Final review and next plan | Revisit weak answers and choose the next practice cycle. |

## Review rubric

Score each dimension 0–2: 0 = needs help, 1 = partly independent, 2 = independent with a clear explanation.

- Correctness: handles the agreed contract and edge cases.
- Python reasoning: explains behavior rather than memorizing syntax.
- Complexity: explains time, memory, and input-size assumptions.
- Production judgment: identifies failure modes and appropriate tradeoffs.
- Communication: states assumptions and gives a concise answer.

Use scores to select practice, not as a hiring prediction. Revisit any dimension scored 0 before increasing difficulty.
