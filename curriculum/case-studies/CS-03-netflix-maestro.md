# 🏢 CS-03 — Netflix: orchestrating workflows with Maestro

| | |
|---|---|
| **Source** | [Maestro: Netflix's workflow orchestrator](https://netflixtechblog.com/maestro-netflixs-workflow-orchestrator-ee13a06f9c78) (Netflix Tech Blog) · [open-source repo](https://github.com/Netflix/maestro) · follow-up: [incremental processing with Maestro and Iceberg](https://netflixtechblog.com/incremental-processing-using-netflix-maestro-and-apache-iceberg-b8ba072ddeeb) |
| **Scale (as published)** | Hundreds of thousands of workflows · about 500,000 jobs a day on average, around 2 million on busy days · thousands of users |
| **Read it with** | Week 10 (Lakeflow Jobs, orchestration patterns, Days 64–65) |
| **The lesson in one line** | An orchestrator is a product: run strategies, for-each, parameters, retries and status rollups matter more than the scheduler itself. |

[← Case studies home](README.md) · [Curriculum home](../README.md)

---

## 1. The problem

Netflix's data and ML users (data engineers, scientists, analysts, ML engineers) all need to run pipelines on a schedule or when data arrives. With hundreds of thousands of workflows and job counts growing (the post reports executed jobs up 87.5% in a year), the orchestrator must scale horizontally, survive spikes, and still be safe for users who write their own parameter logic.

## 2. How they built it

Maestro is offered as **workflow-as-a-service**: users define workflows; Maestro handles queuing, retries and distributing work.

- **Workflows are DAGs of steps**, with **foreach** steps (run a sub-flow per item), **subworkflows** (reuse), and **conditional branches** evaluated at runtime.
- **Parameters and expressions** use **SEL**, a small safe expression language. A general-purpose language let users write an unbounded loop that could run a server out of memory, so Netflix built a restricted one.
- **Run strategies** decide what happens when a new run starts while an old one is running: sequential, strict sequential, first-only, last-only, or parallel with a concurrency limit.
- **Retries** distinguish platform failures from user failures, with exponential backoff.
- **Operability:** breakpoints for debugging, a step timeline, aggregated views across restarts, and **rollups** (the status of nested foreaches and subworkflows summarised up the tree).
- **Triggers:** time-based and **signal**-based (start when an upstream table or event is ready). Events are published to systems such as Kafka or SNS.

## 3. Diagram

```mermaid
flowchart TB
  U[Users: YAML, Python SDK, REST API] --> API[Maestro API]
  TT[Time trigger] --> ENG
  SIG[Signal service<br/>table ready, upstream done] --> ENG
  API --> ENG[Workflow engine<br/>horizontally scaled]
  ENG --> Q[(Internal job queue)]
  Q --> W1[Step runners<br/>Spark, SQL, Python, Kubernetes]
  ENG --> DB[(Workflow and run state)]
  ENG --> EV[Events out<br/>Kafka / SNS]
  EV --> MON[Rollups, alerts, UI timeline]
```

## 4. Design decisions and trade-offs

| Decision | Why | What it costs |
|---|---|---|
| Workflow-as-a-service | One platform, one place to see every run | The platform team carries everyone's reliability |
| Custom expression language (SEL) | User expressions can't crash the server | Users learn another small language |
| Explicit run strategies | Makes overlap behaviour a choice, not an accident | More options to explain |
| Separate platform vs user retries | Don't punish users for infrastructure blips; don't retry bad code forever | Classifying failures correctly is hard |
| Eventually consistent rollups | Cheap status for deeply nested runs | Status can lag behind reality briefly |

## 5. Implementation challenges

1. **Safety vs flexibility.** Users want to compute parameters; the platform can't let one expression take it down. SEL is the compromise.
2. **Nested status.** Foreach inside subworkflow inside foreach: knowing "is this run done, and what failed?" needs rollups, and keeping them accurate is complex.
3. **One warehouse, one orchestrator.** Because tables live in one warehouse, splitting workflows across orchestrators would break dependency tracking; Maestro must serve everyone.
4. **Incremental processing.** The follow-up post pairs Maestro with Iceberg so a run processes only new or changed data, instead of whole partitions.

## 6. On Databricks

**Lakeflow Jobs** gives you most of these ideas: tasks and dependencies, **for-each** tasks, **if/else** tasks, job parameters and task values, retries with timeouts, file-arrival and table-update triggers, and **repair run** to rerun only failed tasks (Days 64–65). Run strategies map to the job's max concurrent runs and queueing setting. The metadata-driven pattern (a control table drives a for-each) is Maestro's foreach applied to ingestion.

## 7. Interview questions

**🟢 1. What does an orchestrator do that cron doesn't?**
<details markdown="1"><summary>Model answer</summary>Dependencies between tasks, retries with backoff, data-aware triggers (start when a file or table arrives), parameters, backfills, concurrency control, run history and alerts, and rerunning only what failed. Cron only starts a command at a time.</details>

**🟡 2. A daily job is still running when tomorrow's run starts. What should happen?**
<details markdown="1"><summary>Model answer</summary>It's a choice per workflow. If runs write overlapping data, run sequentially (queue the new one) or skip it. If each run owns its own date slice and is idempotent, parallel runs with a limit are fine. Maestro makes this explicit with run strategies; in Lakeflow Jobs you set max concurrent runs and queueing.</details>

**🟡 3. Why classify failures as platform vs user?**
<details markdown="1"><summary>Model answer</summary>A lost node or a timeout talking to storage is transient and worth retrying automatically. A bug or bad input will fail every time; retrying wastes compute and delays the alert. Separate policies retry the first and fail fast on the second.</details>

**🔴 4. Design a backfill of two years of daily partitions through an orchestrator without hurting today's runs.**
<details markdown="1"><summary>Model answer</summary>Parameterise the workflow by date; make each date's write idempotent (replace that slice or MERGE). Launch the backfill as a for-each over dates with a concurrency cap, on separate compute or a lower-priority queue, newest first if consumers care about recent data. Track per-date status, retry failures, and reconcile counts and totals per date at the end.</details>

**🧩 5. Users can write arbitrary Python to compute job parameters, and one of them took the scheduler down. What do you change?**
<details markdown="1"><summary>Model answer</summary>Don't evaluate user code inside the scheduler process. Either restrict expressions to a safe language with limits on loops, memory and time (Netflix's SEL), or run user code in an isolated task whose output is passed as a task value. Add timeouts and resource limits, and alert on parameter-evaluation failures.</details>
