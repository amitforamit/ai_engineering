# 📰 Field notes: lessons from real-world posts and interview reports

Distilled from the LinkedIn and Instagram posts you shared (December 2026): practitioners' war stories, interview reports, job posts and platform news. Each lesson says **what it means**, **where it lives in the curriculum**, and how to **practise** it. Claims that were checked against official docs say so; claims that couldn't be checked are marked *as reported*.

[← Curriculum home](../README.md) · [Production AI concepts](ai-engineering-production-concepts.md) · [External resources](external-resources.md) · [Real interview question log](../interview-question-log.md)

| # | Lesson | Weeks | Practise |
|---|---|---|---|
| 1 | Databricks product names in 2026 | all | Use the new names in answers |
| 2 | Incremental loads done right | 5–6 | Drill 2.5, RQ-007 |
| 3 | Late data: three techniques, three problems | 6–7 | Drill 04 |
| 4 | SQL correctness traps | 1–2 | Drills 1.15–1.17 |
| 5 | Performance: fix the layout before the compute | 3–4 | Week 4 labs |
| 6 | Production debugging and operations | 3–4, 10 | RQ-010, Azure lab A1 |
| 7 | Self-healing pipelines and agentic data platforms | 21 | Project 3 |
| 8 | Interviews in the AI era | 14, 26 | Drill 1.16, RQ-011 |
| 9 | The architecture landscape | 8, 12, 23 | System-design weeks |
| 10 | Market signals and your portfolio | 14, 25 | Portfolio week |
| 11 | Startup ideas that fit your skills | — | Optional |
| 12 | From JDs and posts (December 2026, batch 2): Parquet vs CSV, HDFS → cloud, trusted data for agents, demonstrate don't recite, Airflow + Snowflake | 1–2, 10, 14, 19, 26 | Day 12 benchmark, [JD coverage map](jd-coverage-map.md) |

---

## 1. Databricks product names in 2026

Databricks renamed several products in 2026. **Checked against Databricks' official "Renamed and deprecated product names" page and release notes.** Old names still appear in older docs, code, APIs and in many interviewers' questions, so know both and answer with the current one.

| Current name | Former name(s) |
|---|---|
| Declarative Automation Bundles | Databricks Asset Bundles (CLI and config unchanged) |
| Databricks AI Search | Vector Search, Mosaic AI Vector Search |
| Unity Gateway | AI Gateway, Mosaic AI Gateway |
| OpenSharing | Delta Sharing |
| Genie Agents | Genie spaces |
| Genie Code | Databricks Assistant |
| Genie One | Databricks One |
| Lakeflow Jobs | Databricks Workflows |
| Lakeflow Spark Declarative Pipelines | Delta Live Tables (DLT), Lakeflow Declarative Pipelines |
| AUTO CDC | APPLY CHANGES |
| Git folders | Databricks Repos |
| Data + AI Platform | Data Intelligence Platform, Lakehouse Platform |
| Data profiling | Lakehouse Monitoring |
| Databricks Model Training | Mosaic AI Model Training |
| Foundation Model Fine-tuning | Foundation Model Training |
| Model Serving | Mosaic AI Model Serving |

> **Interview tip:** "In Delta Live Tables, now Lakeflow Spark Declarative Pipelines, I'd…" shows you're current without confusing an interviewer who learned the old names. A rename is usually not a breaking change.

---

## 2. Incremental loads done right

A very common design question (logged as **RQ-007**): *"Load only new and changed records daily from a source with millions of rows. How do you detect changes, and what if the pipeline fails halfway?"*

**The answer, as a sequence:**
1. **Find a reliable change signal:** a `last_updated` timestamp, an increasing ID, or (best) the source's change data capture feed. Ask whether the timestamp is set by the database or by the app (apps forget to update it).
2. **Keep a watermark in a control table:** the last successfully processed value, per table.
3. **Read with a lookback:** `last_updated > watermark - 1 day`, so records committed late with older timestamps aren't missed forever.
4. **Apply with MERGE (upsert) on the business key,** so re-reading the lookback window creates no duplicates: idempotent.
5. **Handle deletes:** hard deletes are invisible to a timestamp filter. Use CDC, or periodic full key comparisons, and keep them as **soft deletes** (`is_deleted = true`) so reports can exclude them and history survives.
6. **Advance the watermark only after the load commits,** ideally in the same transaction. Never before.
7. **Monitor** inserted/updated/deleted counts per run and alert on anomalies.

**Full load vs incremental:** don't over-engineer. A small dimension table that reloads in under a minute should simply be fully reloaded (truncate-and-load, or an atomic overwrite): simpler, and never stale. Incremental is for large, growing fact tables.

**On Databricks:** Auto Loader or Lakeflow Connect for ingestion, `MERGE INTO` on Delta, **AUTO CDC** in Lakeflow pipelines for change feeds, Change Data Feed for downstream consumers.

**Practise:** [drill 2.5](../../01-data-engineering/interview-prep/drills/README.md) (watermark + lookback + MERGE + soft delete + control table, graded after two runs) and RQ-002 / drill 2.1–2.4 (idempotency).

**🟡 Why must the watermark move only after a successful load?**
<details markdown="1"><summary>Model answer</summary>If the watermark advances first and the load then fails, the next run starts after records that were never loaded, so they're silently lost. Updating it in the same transaction as the load (or strictly after a confirmed commit) means a failure leaves the old watermark, and the rerun simply reprocesses the window. MERGE makes that reprocessing safe.</details>

**🧩 Your incremental job uses `updated_at > watermark`. Finance says some records changed in the source never reached the warehouse. Possible causes?**
<details markdown="1"><summary>Model answer</summary>(1) Late commits: a transaction started before the watermark time committed after the run, with an older `updated_at`, so add a lookback window. (2) The app updated rows without touching `updated_at`. (3) Hard deletes, which a timestamp can't see. (4) Clock or time zone differences between source and pipeline. (5) The watermark was taken from the run time instead of the max loaded value. Fix with a lookback + MERGE, CDC where possible, and a periodic reconciliation of counts/sums by key range.</details>

---

## 3. Late data: three techniques, three problems

They're complementary, not interchangeable:

| Technique | Answers | Where |
|---|---|---|
| **Watermark + allowed lateness** (streaming) | "When is this window complete, and how long do we accept corrections?" | Week 7, `withWatermark` |
| **Rolling lookback** (batch) | "Repair the last N days on every run" (needs idempotent writes) | [Drill 04](../../01-data-engineering/interview-prep/drills/README.md), exercise 4.3 |
| **Bitemporal model** | "What do we know *now* was true on Monday?" vs "What did we *believe* on Monday?" | Exercise 4.4; Delta time travel helps |

---

## 4. SQL correctness traps

Interviewers love queries that run without errors and return the wrong answer.

- **`NOT IN` with a NULL** returns nothing: `id NOT IN (1, NULL)` means `id <> 1 AND id <> NULL`, and the second part is UNKNOWN. Use `NOT EXISTS` or a left anti join. (**RQ-008**, drill **1.15**)
- **Latest record per key** (**RQ-009**, drill **1.17**): ROW_NUMBER over `ORDER BY updated_at DESC` is only half the answer. Expect follow-ups: ties (add a deterministic tie-breaker such as a record ID or sequence number), NULL timestamps (decide and write `NULLS LAST`), "why not MAX + join back?" (it returns every tied row), and "keep all rows sharing the latest timestamp" (RANK or DENSE_RANK = 1).
- **DISTINCT to hide duplicates** (drill **1.16**): `SELECT DISTINCT` or `SUM(DISTINCT …)` after a join usually hides a grain problem and can drop genuine rows. Fix the join: aggregate to the right grain first.

---

## 5. Performance: fix the layout before the compute

A theme across many posts: **most slow queries are storage-layout problems, not cluster-size problems.** Turning on Photon or a bigger cluster just makes bad layout more expensive.

**What to check, in order:**
1. **File count and size.** Thousands of tiny files mean slow metadata listing and task overhead, and can even cause out-of-memory errors at planning time. One reported case: ~300,000 files of ~25 KB in an unpartitioned Hive table; selecting fewer columns and adding LIMIT didn't help; rewriting into ~1,600 files did. On Delta: `OPTIMIZE`, auto compaction and optimized writes, or predictive optimization.
2. **Data skipping.** In the query profile, compare files pruned vs total files. If few are pruned, the layout doesn't match the filter. Use **liquid clustering** on the columns you filter by (`ALTER TABLE … CLUSTER BY (event_time)` then `OPTIMIZE`). Delta collects min/max statistics on the first 32 columns by default (`delta.dataSkippingNumIndexedCols`), so a filter column outside them can't skip.
3. **Sargable filters.** Don't wrap the filtered column in a function: `WHERE DATE(created_at) = '2026-12-01'` can't use statistics as well as `created_at >= '2026-12-01' AND created_at < '2026-12-02'`. Pass native TIMESTAMP parameters, not strings cast at query time.
4. **Legacy partitioning** that doesn't match today's filters, and **MERGE without a boundary** (a merge condition with no date/cluster predicate rewrites far more files than needed).
5. **Then** the query: read only needed columns (no `SELECT *` on wide tables), `UNION ALL` when duplicates are impossible (UNION adds a dedupe), aggregate before joining, `approx_count_distinct` for dashboards on billions of rows.

**The habit to build:** read the plan or query profile before guessing (`EXPLAIN`, `df.explain("formatted")`).

**🔴 A selective query on a billion-row Delta table takes minutes to return 10 rows. Walk through it.** (RQ-003)
<details markdown="1"><summary>Model answer</summary>Open the query profile: files read vs files pruned. If most files are read, it's layout: check file count/size (compaction), whether the filter column is clustered (liquid clustering + OPTIMIZE) and within the stats-collected columns, and whether the filter is sargable (no CAST or function on the column, native typed parameters). Only if pruning is good and it's still slow, look at compute (skew, spills). A bigger cluster doesn't fix reading 10,000 unnecessary files.</details>

---

## 6. Production debugging and operations

**"The pipeline failed (or has been running for 2 hours) at 2 AM. What do you check first?"** (**RQ-010**). Don't start by resizing the cluster. Be systematic:
1. **Locate it:** job run details: which task and stage, driver and executor logs, what changed since the last good run (code, data volume, schema, config).
2. **Read the plan:** `explain("formatted")` and the query profile / Spark UI: unexpected shuffles, a lost broadcast, an exploding join.
3. **Check for skew:** `groupBy(key).count()` ordered descending; in the Spark UI, uneven task durations, spill to disk, GC time, failed executors.
4. **Protect the data before rerunning:** did the failed run partially write? Is the write idempotent? Check the Delta history (`DESCRIBE HISTORY`).
5. **Recover safely:** fix the root cause, rerun from the right stage, reconcile the outputs.
6. **Prevent:** add the check or alert that would have caught it earlier.

A production failure often isn't a compute problem at all: duplicate source records, a bad join, a missing input file, or an orchestration issue.

**Deeper memory problems** (from a Databricks performance post): platform logs are transient, so set up **cluster log delivery** to storage; driver swapping and long GC pauses may need heap and thread dumps to diagnose; precise evidence (growth rates, dumps) gets support tickets resolved.

**Autoscaling vs auto-termination** (*as reported* in a post; check current docs for numbers): autoscaling changes worker count during a run (scale-down waits are shorter for jobs compute than for all-purpose compute); auto-termination shuts down an idle cluster. The post advises not combining Spark's own `spark.dynamicAllocation.enabled` with Databricks autoscaling, since two mechanisms then manage the same workers.

---

## 7. Self-healing pipelines and agentic data platforms

Two posts describe where data operations are heading, and they map directly onto **Project 3 (data incident agent, Week 21)**:

| Step | What the platform does | In your Project 3 |
|---|---|---|
| Detect | Spot failures, anomalies, reconciliation mismatches | Quality results, freshness/volume checks on system tables |
| Diagnose | Find root causes from logs, metadata, lineage, past incidents | Agent tools over job runs, lineage, query history |
| Assess | Work out downstream impact | Lineage-based blast radius |
| Resolve | Run predefined or AI-recommended fixes | Proposes actions; **human approves** (guardrails) |
| Validate | Re-check quality and source-to-target reconciliation | Reconciliation queries |
| Learn | Capture resolution patterns | Incident history becomes eval cases |

Another practitioner built an "agentic data platform" in public: Olist data → dlt → DuckDB → dbt (60 tests) → Dagster. An **independent Python reconciliation caught a time zone bug** that all 60 dbt tests missed. Their roadmap (inject incidents → compare rule-based diagnostics with an AI agent → move to Databricks → evaluate cost and business impact) is almost exactly Projects 1 and 3 of this curriculum. That's a good sign your portfolio story matches what the market finds interesting. Start with recurring, high-impact issues; the goal is less firefighting, not replacing engineers.

---

## 8. Interviews in the AI era

Reported interview patterns:
- **"Solve it another way."** Then cross-questioning to check you understand rather than recite (or use an AI tool live).
- **"Are you sure?"** after you call a query correct. They're testing whether you can defend your reasoning *and* spot what you missed. Re-check edge cases out loud: NULLs, duplicates, ties, empty input, time zones.
- **Review AI-generated code.** AI writes plausible SQL that misses edge cases, misreads business rules, or is inefficient. You're expected to find that.

Generating SQL is easy; generating SQL that respects **years of business logic** is the hard part. That's why documentation, metric definitions (semantic layers) and clean code matter more, not less, once AI writes code.

**Practise (RQ-011):** drill **1.16**. Then make it a weekly habit: ask an AI tool to solve one drill, and critique its answer before checking it. Write down the flaw you found.

**🟡 "AI can write SQL now. Why should we hire a data engineer?"**
<details markdown="1"><summary>Model answer</summary>Writing code was never the hardest part. The value is in designing reliable architectures, encoding business rules correctly, guaranteeing data quality and consistency, controlling performance and cost, and debugging production failures, plus knowing when generated code is subtly wrong. AI makes good engineers faster; it raises the bar on judgement and review.</details>

---

## 9. The architecture landscape

**dbt** (the T in ELT): SQL models + YAML sources/tests + macros. `ref()` and `source()` build the dependency graph; dbt compiles Jinja to SQL and runs it on the warehouse (Databricks, Snowflake, BigQuery, Postgres…). `dbt build` runs models *and* tests in order: if a test fails (e.g. duplicate `order_id` in `stg_orders`), downstream models like `fct_orders` are skipped. Why teams use it: Git history, lineage, tests, reusable SQL. dbt runs well on Databricks, and many job posts ask for it.

**Semantic layers and lock-in.** Define metrics once (dbt metrics, **Cube Core**, Databricks metric views) so every BI tool and AI agent gets the same "revenue". The debate: decoupled semantic layer (portable) vs one vendor's integrated stack (faster to change). The durable point: open storage (Delta / Iceberg / Parquet) + version-controlled semantics make the **compute engine swappable** (heavy jobs on Databricks or Snowflake; ad-hoc queries on DuckDB, which can now also query many external systems through extensions).

**Modelling depends on the engine.** Normalised schemas suit transactional databases; columnar engines such as ClickHouse favour wide, denormalised tables because joins are expensive and scans are cheap. Star schemas sit in between (Week 12).

**Databricks + Microsoft Fabric** are often complementary in Azure shops: heavy PySpark, streaming, ML/GenAI and Unity Catalog governance in Databricks; Power BI-centric analytics in Fabric, reading the same Delta tables through OneLake shortcuts (no copies).

**Same layers, different names**, across platforms (useful for "how would this work on X?"):

| Layer | Databricks | AWS | Azure / Fabric | GCP | Snowflake |
|---|---|---|---|---|---|
| Governance | Unity Catalog | Lake Formation / SageMaker Catalog | Purview | Dataplex | Horizon |
| Open table format | Delta Lake (+ Iceberg) | Iceberg | OneLake (Delta) | BigLake (Iceberg) | Iceberg (Open Catalog) |
| SQL engine | Databricks SQL | Redshift / Athena | Fabric Warehouse | BigQuery | Snowflake |
| Spark / Python | Spark (Photon) | EMR / Glue | Fabric Spark | Dataproc | Snowpark |
| Orchestration | Lakeflow Jobs / pipelines | Step Functions / MWAA | Data Factory | Composer / Dataform | Tasks / Dynamic Tables |
| AI platform | Mosaic AI / Agent Bricks | Bedrock / SageMaker | Azure AI Foundry | Vertex AI | Cortex |

**Same problems, new names.** Raw/stage/prod became bronze/silver/gold; validation became observability; documentation became context engineering. The hard problems haven't changed: agreeing what an "active customer" is, finance and sales reporting different revenue, unclear data ownership. Say this in interviews; it shows maturity.

**Other notes:**
- **Lakeflow Designer** (*as reported*): Databricks' visual, no-code data prep canvas with Genie Code assistance; it generates governed code engineers can review and schedule. Worth a look in Week 8.
- **Revolut's stack** (as shared by an employee): Iceberg lakehouse with Trino, auto-generated Airflow DAGs, Jupyter + Metabase, Looker on GCP, self-hosted open-weight LLMs. Before an interview, research the company's stack and ask why they chose it.
- **Azure Data Factory, beginner lesson:** connect to ADLS with a managed identity (no keys); build dynamic file names in the pipeline and pass them to the data flow as parameters (an expression typed straight into a sink is treated as text; a `/` in "Asia/Kolkata" even created a folder). Useful in Azure lab A4.
- **Python tooling** in data engineering, broadly: DuckDB, Polars, PyArrow, PySpark, dbt-core, Airflow/Dagster/Prefect, Pydantic, dlt. Koalas is deprecated (use the pandas API on Spark).

---

## 10. Market signals and your portfolio

What December 2026 job posts asked for (Databricks principal engineer, AI-infra data engineering in the EU, dbt/Snowflake finance data lead, NVIDIA GenAI solutions architect, entry-level data engineers in Pune):

| Signal | Where the curriculum covers it | Gap to consider |
|---|---|---|
| Databricks: Delta, Unity Catalog, DBSQL, Lakeflow Jobs/pipelines, streaming, OpenSharing | Weeks 1–14 | — |
| Kafka, CDC architectures | Weeks 6–7, 13; lab A3 (Event Hubs' Kafka endpoint) | Kafka fundamentals (partitions, consumer groups, lag) beyond Event Hubs |
| Vector databases, RAG pipelines over thousands of documents | Weeks 16–17, Project 4 | — |
| CI/CD: GitHub Actions, Azure DevOps; **Terraform**; Docker; Kubernetes | Week 10 (bundles, GitHub Actions) | Terraform for Databricks/Azure, Docker basics: optional extras |
| Airflow | Day 65 (added December 2026: Airflow basics and triggering Databricks) | — |
| dbt + Snowflake + Power BI | Week 12 (modelling, semantic layer) | Optional: dbt on Databricks lab |
| Agentic AI, MCP, multimodal, inference optimisation | Weeks 19–23 | — |
| Performance tuning, governance, cost | Weeks 3–4, 11, labs A1/A7 | — |

**Portfolio advice from the posts:**
- Build the project one EU recruiter described: a pipeline that processes thousands of documents, generates embeddings, and serves them to an LLM through a vector index. That's **Project 4**. In your CV, describe **architecture, technologies and deployment**, so employers can see how your data engineering transfers to AI work.
- **Don't use Titanic-style datasets.** Use local, real data that recruiters recognise: for India, [data.gov.in](https://data.gov.in) (Open Government Data Platform), RBI and state open-data portals. Use AI to explore, but verify every number yourself.

---

## 11. Startup ideas that fit your skills

From a widely shared list of 67 ideas Y Combinator says it wants founders to build (as shared in a post). The ones closest to your data engineering, AI engineering and WhatsApp Business API (Dev Hero) experience:

| Idea | Why it fits you |
|---|---|
| AI phone communication; AI-native agencies; AI-native services | Conversational automation on WhatsApp/voice for SMBs is close to Dev Hero's core |
| Organizational knowledge engines | Exactly Project 4: permission-aware RAG over company documents |
| Employee-built AI automation; software for AI agents; multi-agent infrastructure | Agent tooling, governance and evaluation (Weeks 19–22) |
| Offline enterprise AI; company-owned AI models | Self-hosted models + governed data pipelines (a theme in the Revolut stack too) |
| AI compliance; government fraud detection; government automation | Data quality, lineage, audit and anomaly detection: data-engineering-heavy problems |
| Self-maintaining APIs | Self-healing pipelines (section 7) applied to integrations |

Treat these as idea prompts, not validated markets; any one would also make a strong portfolio project.

---

## 12. From JDs and posts (December 2026, batch 2)

Three job descriptions and five posts you shared on 20 December 2026. The JDs are mapped skill by skill in the [JD coverage map](jd-coverage-map.md); the posts are below.

### 12.1 Why Parquet beats CSV, with real numbers

**The post's claim:** CSV is stored row by row, so reading one column out of 50 still reads all 50; Parquet is stored column by column, so it reads just that column, and similar values sitting together compress well. One line in pandas: `df.to_parquet("sales.parquet")` (needs `pyarrow`). For small files, CSV is fine.

**Checked, and it holds.** One million synthetic sales rows, 11 columns, run with pandas 3.1 and pyarrow 26 on a small Linux VM:

| | CSV | Parquet (snappy) |
|---|---|---|
| File size | **62.8 MB** | **17.7 MB** (3.5× smaller) |
| Sum one column (`amount`), best of 3 | ~0.07 s | ~0.007 s (~10× faster) |

Sizes are reproducible with the seed below; timings depend on your machine, the ratio is what matters. Two details the post skips:
- **Compression depends on the data.** `city` (8 distinct values) compressed to about 0.4 MB for a million rows, while near-unique `customer_id` barely compressed (7.8 MB → 4.8 MB). Low-cardinality columns are where columnar formats shine (dictionary encoding).
- **Parquet also skips rows, not just columns.** Each row group stores min/max statistics per column, so a filter like `order_date = '2026-03-01'` can skip whole row groups. CSV has no statistics. Delta adds a transaction log on top of Parquet files (Day 5), and data skipping and clustering build on these statistics (Week 4).

```python
# course python parquet_vs_csv.py   (needs: course pip install pyarrow)
import os, time, numpy as np, pandas as pd
rng = np.random.default_rng(42)
n = 1_000_000
cities = ["Pune","Mumbai","Delhi","Bengaluru","Chennai","Hyderabad","Kolkata","Ahmedabad"]
df = pd.DataFrame({
    "order_id": np.arange(1, n + 1),
    "order_date": pd.to_datetime("2026-01-01") + pd.to_timedelta(rng.integers(0, 365, n), unit="D"),
    "city": rng.choice(cities, n),
    "store_id": rng.integers(1, 401, n),
    "product_id": rng.integers(1, 5001, n),
    "qty": rng.integers(1, 6, n),
    "unit_price": rng.integers(50, 5000, n),
    "payment": rng.choice(["UPI", "Card", "Cash", "Wallet"], n),
    "channel": rng.choice(["store", "app", "web"], n),
    "customer_id": rng.integers(1, 200001, n),
})
df["amount"] = df.qty * df.unit_price
df.to_csv("sales.csv", index=False)
df.to_parquet("sales.parquet")
for f in ["sales.csv", "sales.parquet"]:
    print(f, round(os.path.getsize(f) / 1e6, 1), "MB")
t = time.perf_counter(); pd.read_csv("sales.csv")["amount"].sum(); print("csv", round(time.perf_counter() - t, 3), "s")
t = time.perf_counter(); pd.read_parquet("sales.parquet", columns=["amount"])["amount"].sum(); print("parquet", round(time.perf_counter() - t, 3), "s")
```

Expected: `sales.csv 62.8 MB`, `sales.parquet 17.7 MB`, and a Parquet time roughly a tenth of the CSV time. Practise on **Day 12**.

### 12.2 From HDFS and self-managed Spark to cloud storage and Databricks

**The post's picture:** engineers used to run HDFS (distributed storage) and Spark (distributed compute) themselves; now storage is a cloud service (S3, ADLS, GCS) and Spark is a managed service (Databricks), so engineers focus on building applications.

**What actually changed, and what to say in an interview:**

| Then | Now | What it means |
|---|---|---|
| HDFS on the same nodes as compute | Object storage, separate from compute | Scale storage and compute independently; clusters can be turned off without losing data |
| NameNode holds all file metadata | Cloud service handles metadata and durability | No NameNode memory limits or failover to manage, but listing millions of files is slow, so table formats track files in their own log |
| Data locality: move compute to the data | Data read over the network | Columnar formats, pruning and caching matter more |
| Atomic directory rename used to commit job output | Object stores historically had no atomic rename | Delta's transaction log gives atomic commits (Day 5, Week 5) |
| A platform team patches and tunes clusters | Serverless / managed compute | Engineers spend time on data models, quality and cost instead |

The skills don't disappear: someone still has to understand partitions, shuffles and file layout when a job is slow (Weeks 3–4). Migrating the old estate is its own job market (SD-26, Day 180, [JD-03](jd-coverage-map.md#jd-03--rplus-analytics-data-engineers-for-legacy-platform-modernisation)). Read with **Day 1** and again in **Week 26**.

### 12.3 Trusted data for AI agents

**The post's point** (*as reported*: Databricks raised a large round with a stated focus on giving AI agents trusted data and business context): a data engineer used to worry about bad data reaching a dashboard; now bad data can drive an agent's decisions. Quality, lineage, governance and business context matter more as companies automate decisions, so AI makes the data engineer's job bigger, not smaller.

**Why it's true, concretely:** a person looking at a dashboard may notice that revenue looks odd; an agent acts on the number. So:
- **Quality status travels with the data:** tools return freshness and completeness flags, and the agent says "data is 2 days old" instead of answering silently (Day 128).
- **Business context is explicit:** metric views define "revenue" once; table and column comments say which table is the source of truth (Day 81, SD-19).
- **Lineage gives the blast radius** when something upstream breaks (Day 73, Week 21).
- **Evaluation includes data failures:** inject a stale table and check the agent notices (Week 21, Project 3).

Interview question with model answer: [JD coverage map Q9](jd-coverage-map.md#likely-interview-questions-from-these-jds).

### 12.4 Prepare to demonstrate, not just to answer

**The post's advice:** before switching jobs, prepare to show you can handle the role. Read the JD, list its skills, and for each major skill have one example or project. Practise explaining architecture, data flow, trade-offs, failure handling and performance decisions. Make sure every technical claim on your CV survives a follow-up question. Communication counts: explain complex things clearly.

**How the course uses it:** the [JD-driven prep worksheet](jd-coverage-map.md#jd-driven-interview-prep-worksheet) turns each JD into a table of skill → your example → architecture → trade-off → failure → hardest follow-up. Fill it for one real JD on **Day 96** (Week 14) and for every JD you apply to in **Week 26** (Days 177 and 181). Each project's "defend it" day is the practice for explaining clearly.

### 12.5 Airflow and Snowflake

**The post:** a free Apache Airflow + Snowflake masterclass (*Data Stack with Prem*, as shared; the post's links are shortened LinkedIn links, so search the channel name instead of trusting them). Airflow and Snowflake appear often in JDs, so they're worth knowing even on a Databricks path.

**What you need for interviews (Day 65):**
- **Airflow:** a DAG is Python code that defines tasks and dependencies; **operators** do work (run SQL, call an API, trigger a Databricks job); **sensors** wait for something (a file, a partition); **XCom** passes small values between tasks; `catchup` and `start_date` control backfills.
- **Airflow + Databricks:** the Databricks provider's `DatabricksRunNowOperator` triggers an existing Lakeflow job; `DatabricksWorkflowTaskGroup` defines a Databricks job from inside the DAG ([provider docs](https://airflow.apache.org/docs/apache-airflow-providers-databricks/stable/operators/workflow.html)). Rule: let Airflow orchestrate across systems and Databricks do the compute, and don't stack retries in both.
- **Snowflake:** a cloud warehouse with separate storage and virtual warehouses (compute); see the [platform map](#9-the-architecture-landscape) for its equivalent of each Databricks layer. Many JDs accept "Databricks **or** Snowflake": answer with the shared ideas (separation of storage and compute, columnar storage, clustering, governance) and then the differences.
- **Optional weekend project:** run Airflow locally (Docker) with one DAG that loads a CSV to Snowflake's free trial and triggers a Databricks job, and compare it with doing the same in Lakeflow Jobs.
