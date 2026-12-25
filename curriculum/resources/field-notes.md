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
| 13 | From posts (December 2026, batch 3): Unity Ontology, async report queues, when not to use Spark (DuckDB), the stuck last task, replaceWhere, what not to hand to AI, TOON, persistent agents, pricing by tokens, the slow MERGE, Databricks → Fabric, career signals, Palantir Foundry | 1, 3–5, 12, 19–22 | RQ-013, Days 5, 22, 25, 30, 82, 135, 152 |
| 14 | From posts (December 2026, batch 4): a fundamentals checklist (Parquet to Rust) mapped to the course; a 100-question Databricks interview deck; five production postmortems; interview gaps at 3–7 years; Stanford agent lectures; 15 engineering case studies; on-prem ingestion; DuckDB 2.0; a systems reading list; reproducible models | 1–24 | Days 11, 12, 40, 43, 67, 68, 78, 81; [question log](../interview-question-log.md) |
| 15 | From posts (December 2026, batch 5): copy-on-write vs merge-on-read (deletion vectors, Iceberg delete files); six levels of AI coding agents; volunteering sites; GCCs in India (unverified); two interview reports (incl. Mastercard); DuckDB on Athena; ClickHouse real-time pipeline; tables to ontology and Databricks' funding; who validates what agents build; search optimization; agents in production; Polars CLI; VS Code to a scheduled job; an FDE JD (JD-05); 18 repeated questions with Python solutions; context layer vs semantic layer (Cube's test); mergeSchema; Delta layout; an SCD2 merge broken by source reversals; 35 tips for juniors; the slow MERGE again and SCD2's NULL trap; Barclays, Big Four and AI system-design question lists; LangChain/LangGraph/LangSmith; Agent Bricks + Unity Gateway; ontology wars; database fundamentals; AI certifications; a recruiter on the 2026 market | 2–7, 12, 17–20, 26 | Days 8, 12, 17, 23, 24, 32, 61, 64, 66, 127, 27, 30, 33, 81, 115, 136, Week 26; [question log](../interview-question-log.md) |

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

---

## 13. From posts (December 2026, batch 3)

Two batches of posts you shared on 23 December 2026 (the job description in them is logged in the [JD coverage map](jd-coverage-map.md) as JD-04). Each one was checked against a primary source where one exists; numbers that couldn't be checked are marked *as reported*.

### 13.1 Unity Ontology: the context layer for agents

**The post:** an architect asks what's new about Databricks' Unity Ontology (announced 16 December), using a consumer-goods question: *"Which promotions drove incremental sales for my brand across Walmart last quarter?"* Data engineering joins product, retailer, sales and promotion data; an **ontology** says how products, brands, retailers and promotions relate; the **semantic layer** gives governed metric definitions; an analytical model estimates sales without the promotion; an agent puts it together.

**Checked against Databricks' [announcement blog](https://www.databricks.com/blog/introducing-unity-ontology-open-governed-context-layer-enterprise-ai) (16 Dec 2026):**
- Unity Ontology grew out of Genie Ontology and is described as an open, governed **context layer** for enterprise AI, built into Unity Catalog: it inherits Unity Catalog's domains, tags and permissions.
- It combines knowledge **learned** from data and documents with **governed** definitions: Domains, Pages and **Metric Views** (so the semantic layer of Day 81 is one input to it).
- **Ontology Manager** (generally available) is the control plane; agents read and contribute through MCP tools and APIs; agent-drafted Pages go to a steward's review queue before they're published.
- Import and export with RDF and OWL (the classic ontology standards); an initial open-source implementation sits in Unity Catalog OSS.

**Where the semantic layer ends and the ontology begins (interview answer):** a semantic layer answers *how is this number calculated?* (revenue = net of refunds, in INR, by order date). An ontology answers *what things exist and how are they related?* (a brand owns products; a promotion runs at a retailer for a period) plus business knowledge that isn't a metric (what "incremental" means here, who owns the definition). Your dimensional model is still the foundation: dimensions become entities, foreign keys become relationships. A dedicated graph database is still worth it for deep multi-hop graph queries (fraud rings, supply-chain paths) or formal reasoning; for an agent's business context, a governed catalog-level layer is usually enough.

**In the course:** Day 81 (semantic layer, metric views), Day 128 and SD-19 (context for agent tools), AI FDE Week 3 Day 3 (enterprise context layer).

### 13.2 Async report queues: Zerodha's throwaway result tables

**The post:** Zerodha (an Indian stockbroker) creates millions of PostgreSQL tables a day and throws them away at night. Report requests go into a queue; a small Go service runs each query when there is capacity; each result is saved as its own table in a separate Postgres; users sort and filter that small table; at night the results database is stopped, its disk swapped for an empty one, and restarted.

**Checked against Zerodha CTO Kailash Nadh's [IndiaFOSS 2024 talk slides](https://nadh.in/files/indiafoss-2024-dungbeetle.pdf):** the middleware is the open-source **DungBeetle** (formerly sql-jobber, about 1,700 lines of Go). Users download millions of reports a day and thousands can arrive at the same instant; source databases hold hundreds of billions of rows; queries take from 10 ms to 10 s or more. Named queues cap concurrency per job type (e.g. a "heavy" queue with 10 workers). Results go to a new table per job; on "a random day" the results database held **~7 million tables**, ~1 TB on disk with ~60 GB of catalog metadata, and it's wiped every night by swapping the volume. The post's "Redis was considered and rejected" is *as reported*; the slides don't mention it.

**The patterns to take away:**
- **A queue in front of an expensive database** turns a traffic spike into a wait instead of an outage (backpressure).
- **Materialise the result once, then let users slice it**: re-sorting a 5,000-row result is cheap; re-running a 10 s query for every click isn't.
- **Throwaway by design:** the results store is a cache, so wiping it nightly is cheaper than managing millions of tables (no VACUUM, no index bloat).
- **Fix the query first:** indexes, a rewritten query and pagination solve most products' problems before any of this is needed.

**In the course:** Day 82 (serving patterns), Week 12 Day 7 mock (design: "users download heavy reports on demand"). The same idea on Databricks: a job writes per-request results to a small table or Lakebase, and the app reads from there instead of hitting a SQL warehouse per click.

### 13.3 When not to use Spark

**The post (a real interview, as reported):** for a ₹32 LPA data engineering role, a candidate was asked how they'd process a **500 MB CSV every morning with PySpark**. They asked about transformations, growth and deadline (dedupe, validate a few columns, load to a warehouse before 9 AM), then said they probably wouldn't use PySpark: load it into a staging table and transform with SQL. The interviewer was testing judgement, not Spark syntax.

**Checked with real numbers:** a 519.5 MB CSV (8 million rows, 9 columns, ~1.3% duplicate keys, some NULL prices) generated and processed with DuckDB 2.0 on a 4-core VM: read, filter invalid rows, keep one row per `order_id` with a window function, and write Parquet took **2.6 seconds** (8,000,000 → 7,899,210 rows). A Spark cluster would spend longer than that starting up.

**How to answer:** ask the same questions the candidate did (size today and in a year, transformations, SLA, where it lands, what the team already runs). Under a few GB on one machine: warehouse `COPY INTO` + SQL, DuckDB or Polars. Choose Spark when data is tens of GB and growing, joins with big tables, or the platform is already Databricks, where a small serverless job or `COPY INTO` is cheap and keeps one stack. Saying "it depends" is fine only if you then say *on what*.

**More posts on the same theme, same day:**
- **DuckDB vs Spark** (an infographic): DuckDB for up to a few hundred GB on one machine (in-process, no cluster, reads Parquet, Iceberg and Delta directly), Spark for multi-TB joins, fault tolerance and streaming. Rule of thumb: *use DuckDB when one machine is enough, Spark when it truly isn't*. Two claims checked: "distributed DuckDB on Athena" is real: DuckLabs announced **DuckDB Scales**, an extension that spreads one query across machines, debuting in a public preview of Amazon Athena powered by DuckDB ([DuckLabs, 1 Dec 2026](https://ducklabs.com/press/ducklabs-introduces-duckdb-scales/)); the "EMR and Redshift in 2027" line is *as reported* in press coverage, not in the announcement. "50M rows in 0.1 s" depends entirely on the query and hardware; the 2.6 s measurement above includes parsing a 519 MB CSV. A Databricks employee's reply was "just use Databricks SQL": on a platform you already pay for, a serverless warehouse is the same judgement call.
- **"Postgres is slow" was really N+1 at batch scale:** a nightly job asked Postgres "what did these users do last month?" batch by batch: thousands of queries, millions of random disk reads. The fix was to export history to Parquet on object storage once a day and let one DuckDB query build every user's history; workers read precomputed slices (the author reports seconds → milliseconds per batch). The lesson: **Postgres for lookups, columnar files + a columnar engine for scans**, which is the OLTP vs OLAP split of Week 12.
- **DuckDB straight on Azure Blob Storage:** DuckDB's `azure` extension reads Parquet and CSV from Blob/ADLS without loading them anywhere first, and a consultant paired it with an LLM to generate HTML reports. Cheap, fast exploration; but it isn't governed like Unity Catalog, so keep it to exploration and small internal reports.

Logged as [RQ-013](../interview-question-log.md#rq-013--process-a-500-mb-csv-every-morning-with-pyspark); practise on **Day 25**.

### 13.4 A learning order for Spark, and the stuck last task

**The post:** learn Databricks in this order: distributed computing basics → Spark architecture (driver, executors, cluster manager) → how Spark executes code (transformations vs actions, DAG, jobs/stages/tasks, shuffle) → map it to the SQL you know → optimisation by reading plans. Classic example: a job sits at **199/200 tasks** for minutes; 200 is the default `spark.sql.shuffle.partitions`, and one task is stuck because one join key has far more rows (skew). Fixes: AQE skew handling, repartition before a heavy join, coalesce before writing.

**Verdict:** the course already follows this order (Days 1–4, then Weeks 3–4). Two corrections worth making in an interview: `repartition(n)` alone doesn't fix skew, because all rows of the hot key still hash to the same partition; you need AQE's skew join, salting the key, or broadcasting the small side (Day 22). And on Databricks, AQE coalesces and splits shuffle partitions at runtime, and serverless manages partition counts, so "200" shows up mostly on classic clusters and local Spark. The 199/200 scenario is added to **Day 22**.

**Slow-job resources** (from another post; its shortened links are replaced with the official pages): Databricks' [Spark UI diagnosis guide](https://docs.databricks.com/aws/en/optimizations/spark-ui-guide) walks jobs timeline → [longest stage](https://docs.databricks.com/aws/en/optimizations/spark-ui-guide/long-spark-stage) → [skew or spill](https://docs.databricks.com/aws/en/optimizations/spark-ui-guide/long-spark-stage-page) → [is it I/O bound?](https://docs.databricks.com/aws/en/optimizations/spark-ui-guide/long-spark-stage-io) → [slow stage with little I/O](https://docs.databricks.com/aws/en/optimizations/spark-ui-guide/slow-spark-stage-low-io), plus Apache Spark's [SQL performance tuning](https://spark.apache.org/docs/latest/sql-performance-tuning.html) page (AQE, join strategies, partition tuning). The method is the one in Week 3: start at the stage that takes the most time and let its metrics tell you which page to open. Listed in [external resources](external-resources.md#weeks-34-spark-internals-and-performance) for Weeks 3–4 and lab A1.

### 13.5 replaceWhere: reload one date safely

**The post:** reloading one date with `mode("overwrite")` wiped the table's history; use `.option("replaceWhere", "order_date = '2026-12-19'")`, and make sure every incoming row matches the condition.

**Verdict:** correct, and already taught on **Day 5** (selective overwrite) and Day 6 (idempotent reruns). Added on Day 5: rows that don't match the condition fail the write with `DELTA_REPLACE_WHERE_MISMATCH` ([Databricks error reference](https://docs.databricks.com/aws/en/error-messages/delta-replace-where-mismatch-error-class.md)), and the overwritten data is still reachable by time travel until VACUUM.

### 13.6 What not to hand over to AI

**The post:** a data engineer uses Claude and GitHub Copilot daily for first drafts of PySpark, pytest cases, explaining stack traces and writing runbooks, but never hands over **business rules** (which records finance counts as "active"), **data correctness** (reconciliation of counts, sums and balances), **performance on real volumes** (clean-looking code can cause a huge shuffle) or **sensitive data** (approved tools only, never pasted production data). The skill that matters is knowing what correct looks like and checking it.

**Verdict:** this matches [§8](#8-interviews-in-the-ai-era) and the Day 180 migration lab, where AI converts the code and you prove it with reconciliation. Use the four items as a ready answer to "How do you use AI in your work?"

**Two more posts, same message:**
- **Agents that generate PySpark** (a senior data engineer building them): *specs matter more than prompts*: a clean source-to-target mapping improves the output more than clever wording; *split the work*: separate agents for code, orchestration and audit checks, each with one narrow job, drift less than one agent doing everything; *keep humans on validation*. Time moves from writing boilerplate to reviewing design. This is the same idea as the Day 180 lab and Week 20's multi-agent patterns.
- **"Is AI killing data engineering jobs?"** (14 years in data): AI took the first draft of a PySpark transform (reported as about 2 hours → 8 minutes), digging through a broken pipeline at night, and boilerplate documentation. It can't take deciding what "revenue" means when finance and sales disagree, owning the 3 AM failure, designing a platform that lasts, or earning the trust of the people who use the numbers. What to invest in: business context, data modelling and semantic layers, quality, governance and cost control, and using AI daily. The course maps to all four (Weeks 11–12, Day 81, Day 25, every week's AI-assisted practice).

### 13.7 TOON vs JSON: measure before you switch

**The post:** TOON (Token-Oriented Object Notation) cuts 30–60% of the tokens you send to an LLM compared with JSON, by declaring field names once (`products[3]{id,name,price}:` then one row per line). Use it for flat, tabular agent data; keep JSON for deeply nested or mixed structures.

**Checked against the [TOON README's own benchmark](https://cdn.jsdelivr.net/npm/@toon-format/toon@2.3.0/README.md)** (o200k_base tokenizer):

| Comparison | Flat tables | Mixed structures |
|---|---|---|
| TOON vs pretty JSON | −58.8% | −21.9% |
| TOON vs **compact** JSON | −35.3% | **+14.7%** (TOON larger) |
| TOON vs CSV | **+5.9%** (CSV smaller) | — |

On 209 retrieval questions across 4 models, TOON scored 76.4% vs 75.0% for pretty JSON and 73.7% for compact JSON, with large differences between models, and it did worse than JSON on semi-uniform event logs.

**So:** the 30–60% figure is against *pretty-printed* JSON on *flat* data. The fair baseline is minified JSON, and for a flat table CSV is already smaller (one of the post's own commenters said so). Real savings: send only the columns the model needs, and measure tokens **and** answer quality on your own eval set before changing formats. Models are also trained mostly on JSON, so structured *output* should stay JSON with schema validation (Day 103). Practise on **Day 152**.

### 13.8 Persistent agents

**The post:** "2024 agents, 2025 evals, 2026 AI security, 2027 memory." LangChain calls the next step *persistent agents*: they run for days, have goals rather than tasks, and serve many people. The hard parts: what one user teaches the agent should help the next without leaking one person's preferences to a teammate; whose credentials the agent uses per request; restoring state after a crash when compaction is itself an LLM call; token limits, permissions and escalation; evaluating long multi-user, multi-agent runs.

**Checked against LangChain's [Building persistent agents](https://www.langchain.com/blog/building-persistent-agents) (8 Dec 2026).** Its answers map well onto interview questions:

| Problem | Design answer |
|---|---|
| Shared learning without leaks | Memory **scoped** by user (private), agent (shared) and organisation (read-only policy); permissions checked per request |
| Whose credentials | Agent-owned connections for shared tools, **user-owned** for personal data; each run acts as the person who triggered it |
| Crashes | Durable execution with checkpoints so another worker resumes; capped retries; idempotent steps (see [AI FDE tips](../../ai-fde-forward-deployed-engineer-agentic-ai-architect/TIPS.md)) |
| Context growth | Summarise near the limit; offload large tool outputs to files and keep pointers |
| Guardrails | Enforced **outside** the prompt: gateway spend caps, tool approval, audit log, kill switch |
| Evals | Offline evals on saved production failures plus online scoring of live traces, judging the path, not just the final reply |

**In the course:** Day 135 (memory scopes), Day 137 (safety, credentials), Day 124 (online evaluation); AI FDE Week 2 Days 2–3. On Databricks: Lakebase for agent state, Unity Catalog permissions with on-behalf-of-user auth, Unity Gateway for limits.

### 13.9 Pricing by agents and tokens

**The post** (*as reported*: a Moneycontrol story about Chennai-based KaarTech that I couldn't find to check): a ~3,000-person IT services firm priced a ~$100 million outsourcing bid by estimating it would need about 40 AI agents, modelling how often they'd run and how many tokens they'd use. The same post cites Mint on Indian IT firms absorbing AI-driven price cuts at renewals (*as reported*). The point: "how many developers at what rate" is turning into "what outcome, how fast, and what will the agents cost to run".

**Why it matters for you:** cost modelling is now an engineering skill. You should be able to estimate an agent workflow's monthly cost: runs per day × steps per run × (input + output tokens) × price per token, plus retries, evaluation and human review, then cut it with caching, smaller models and routing. That's **Day 152** and **SD-22** (token-cost chargeback), and the AI FDE course's Week 3 Day 1 (solutions architect).

### 13.10 The 45-minute MERGE that changed 500 rows

**The post:** an hourly MERGE of 500 changed rows into an 800-million-row transactions table takes 45 minutes; the team wants a bigger cluster. Instead: (1) read `DESCRIBE HISTORY` and the MERGE's `operationMetrics`: 500 rows updated but ~1,280 files removed and added means the cost is **file rewriting**, not row count; (2) check the join key is unique and the source has no duplicate keys; (3) `OPTIMIZE`, and `ZORDER BY (transaction_id)` if lookups use that key.

**What holds and what to update:**
- ✅ Steps 1–2 are exactly right, and a good interview answer starts there. Duplicate source keys aren't just slower: if two source rows match one target row, MERGE **fails** (Day 30).
- ⚠️ **ZORDER is the old advice.** Databricks now says liquid clustering *replaces* partitioning and ZORDER, recommends it for all new tables, and notes that clustering and ZORDER can't be combined; existing ZORDER columns become clustering keys ([liquid clustering docs](https://docs.databricks.com/aws/en/tables/clustering)). Clustering by `transaction_id` also only helps if the 500 changed ids are close together; random ids still touch files everywhere.
- ➕ **Missing from the post:** (a) **narrow the search** by adding a condition the files can be pruned on, e.g. `AND target.txn_date >= current_date() - 3` when changes only arrive for recent dates (with clustering or partitions on that date); (b) **deletion vectors** let MERGE mark changed rows instead of rewriting whole files (with exceptions for some MERGEs on partitioned tables) ([deletion vectors docs](https://docs.databricks.com/aws/en/tables/features/deletion-vectors)); (c) small files from 24 hourly MERGEs a day are why auto-compaction and predictive optimization exist (Day 23).

Practise on **Day 30** (MERGE in depth) and **Day 27** (slow MERGE investigation).

### 13.11 Interview question lists: Tiger Analytics and "18 Databricks questions"

Two posts list questions: Tiger Analytics' Senior Data Engineer rounds (as reported: SQL duplicates, joins, window functions, NULLs, normalisation, indexing, JSON in Python, GROUP BY vs HAVING; ETL design, late data, partitioning, Spark tuning, batch vs real-time, data quality, top-K; project, production issue, stakeholders, "why us") and 18 Databricks questions grouped into Delta, Spark on Databricks, and platform and jobs. Both are mapped question by question in the [interview question log](../interview-question-log.md#question-lists-from-interview-reports-december-2026), so you can check each one has a lesson behind it. The second post's advice is worth keeping: *learn how things break and how you'd fix them, not every setting*.

### 13.12 From Databricks to Microsoft Fabric

**The post:** six things that change for a Databricks engineer moving to Fabric. In your own words, with what to say in an interview:

| On Databricks | In Fabric | Watch out for |
|---|---|---|
| Delta tables in Unity Catalog | Lakehouse tables (Delta in OneLake) | Same format; writes and table maintenance (OPTIMIZE, V-Order) work differently |
| Databricks SQL warehouses | SQL analytics endpoint | Read-only T-SQL over Lakehouse tables; its metadata syncs from the Delta log, so new data can show up with a delay |
| External locations | OneLake shortcuts | Read ADLS (or other clouds) in place without copying |
| Power BI Import / DirectQuery | Direct Lake | Power BI reads Delta files directly; falls back to DirectQuery in some cases |
| DBUs and cluster sizing | Capacity units (CUs) | One shared capacity: a heavy job can throttle everyone's reports |
| Git folders and Declarative Automation Bundles | Git integration + deployment pipelines | Different promotion model from dev to prod |

Fabric appears in two of your JDs (JD-03, JD-04). Many Azure shops run both: heavy engineering on Databricks, Power BI-centric analytics in Fabric over the same Delta data ([§9](#9-the-architecture-landscape)). Covered at "same layer, different name" level in **Week 12** (SD-12 serves Power BI).

### 13.13 Career and market signals

- **Elad Gil's "AI 10× acceleration in 2027"** (an investor's predictions, which he says are often wrong, summarised by a Fabric engineer): capability grows exponentially but adoption linearly; an AI-native minority pulls ahead; agent swarms become the default; cyber risk jumps and agent governance becomes its own category; more fields "suddenly work". The data engineer's takeaway in the post is the useful part: all of it runs on governed, well-modelled data. Predictions are cheap; trusted data isn't.
- **An 8-week "AI-era data engineering" programme** (an advert; useful only as a topic checklist): pipelines for AI search, chatbots and agents (RAG, vector stores, quality); lakehouse at scale (Delta/Iceberg, dbt, Airflow); streaming trade-offs; data system design; Senior → Staff (scope, influence, design docs). The course covers every item; the one it under-weighted was **writing design docs**, now added to Day 95 (a one-page design doc for one SD case study).
- **An end-to-end Databricks diagram** (connector contract → landing files → Bronze with all versions → quality rules and quarantine → Silver → PII masking → Gold, on classic or serverless compute) is a good one-picture summary of Weeks 1–11. Try drawing it from memory on Day 98.

### 13.14 Palantir Foundry beginner mistakes

**The post** (a Foundry forward-deployed engineer): modelling objects after source tables instead of real business things (Customer, Order, Machine); treating Foundry like a data lake and ignoring the Ontology; rebuilding full datasets when incremental would do; skipping data health checks until a dashboard breaks; building apps before asking what decision they support. "Foundry is a decision platform, not just a data tool."

Most of this is platform-independent: incremental over full rebuilds (Weeks 5–6), quality checks before dashboards (Day 6, Week 8), and modelling business entities is exactly what Unity Ontology ([13.1](#131-unity-ontology-the-context-layer-for-agents)) brings to Databricks. Foundry itself isn't in the course; the FDE angle is in the [AI FDE tips](../../ai-fde-forward-deployed-engineer-agentic-ai-architect/TIPS.md#from-posts-you-shared).

---

## 14. From posts (December 2026, batch 4)

Posts you shared on 24 December 2026. A Zepto "We're hiring | Data Engineer" post sat under it in the screenshot, but it was cut off after the title, so there is no JD to log.

### 14.1 Fifteen fundamentals that AI coding doesn't replace

**The post** (Vu Trinh, who writes the free [VuTrinh. newsletter](https://vutr.substack.com/) on data engineering internals): *"If you're a data engineer drowning in AI coding, learn these in your free time to get back to being human"*, followed by a list of one-line reasons, with an extra challenge to learn them without AI.

**What it means:** it's the same point as [13.6](#136-what-not-to-hand-over-to-ai). AI writes the code fastest when you already know *why* the data sits where it does; the list is a map of the layers underneath your PySpark. Use it as a checklist: for each item, can you explain it in two minutes without notes?

| From the post | Where it is in this course | Status |
|---|---|---|
| Parquet: how data is organised on disk | Day 12 (row groups, statistics, the CSV vs Parquet measurement), [12.1](#121-why-parquet-beats-csv-with-real-numbers) | Covered |
| Arrow: how data is organised in memory | Day 11 (Arrow behind pandas UDFs); the Day 12 measurement writes Parquet with PyArrow | Covered |
| Iceberg: how files become tables | Day 12 (Delta vs Iceberg, UniForm); Day 5 (the transaction log is the same idea) | Covered |
| S3: how data is written, replicated and protected | Day 12 now adds object storage: on S3 and flat-namespace Azure Blob, objects are immutable, so a "rename" is a copy and delete; ADLS Gen2 with [hierarchical namespace](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-namespace) (what lab A2 uses) renames directories as one atomic metadata operation, which is why Spark job commits are cheaper there; Azure replicates as LRS, ZRS or GRS; [12.2](#122-from-hdfs-and-self-managed-spark-to-cloud-storage-and-databricks) | Added |
| Spark: distributed processing | Weeks 1–4 | Covered |
| Kafka: absorbing events | Day 40 (topics, partitions, offsets, consumer groups; ☁️ A3 on Event Hubs' Kafka endpoint) | Covered |
| Flink: how stream processing works | Day 43 now compares Spark's micro-batches with Flink's record-at-a-time model, and Databricks' [real-time mode](https://docs.databricks.com/aws/en/structured-streaming/real-time) for Structured Streaming, the answer to "why not Flink?" for low latency | Added (concept) |
| Airflow: scheduling and backfills | Day 65 (backfills), [12.5](#125-airflow-and-snowflake) (Airflow + Snowflake) | Covered |
| Kimball: a data-modelling mindset | Day 78 now names Kimball's four steps (business process → grain → dimensions → facts); Days 31 and 60 (SCD2, star schema) | Covered |
| Cube: a semantic layer that helps agents | Day 81 (metric views, Genie) now compares open-source semantic layers such as Cube and dbt MetricFlow | Added (comparison) |
| GitHub Actions: CI/CD | Day 68, ☁️ A5 | Covered |
| Docker: packaging code | Day 68 now covers the basics: what serverless compute hides, and when a team still builds images | Added (concept) |
| Kubernetes: orchestrating containers | Day 68, same: why Databricks users rarely touch it, and what to say if asked | Added (concept) |
| Coding design patterns | Day 67 now covers patterns that make pipelines testable: pure transform functions, passing the SparkSession in, a factory for sources; Day 65's metadata-driven framework is the same idea at pipeline scale | Added |
| Rust: safer code | Not in the course. Rust matters to you as the language behind tools you already use (Polars, delta-rs, uv, Ruff), not as something to write | Left out |

**Talking point:** "Our tables are Delta, which is Parquet files plus a transaction log in object storage; Spark reads them into Arrow-like columnar batches, so column pruning and statistics decide most of the cost." One sentence that touches four items on the list shows you see the stack, not just the API.

### 14.2 A 100-question Databricks interview deck

**The post:** a 20-page deck, *Databricks Interview Q&A, Data Engineer Edition 2026* (Shrey Gupta, prepnplaced.com): 100 questions over platform and cost, Spark, joins and AQE, Delta internals, MERGE, maintenance, liquid clustering, medallion, Auto Loader, streaming, Lakeflow pipelines, CDC and SCD2, Unity Catalog, Jobs and CI/CD, a coding round, scenarios and a rapid-fire round. The deck is the author's work, so the course maps its questions to days instead of copying the answers: see the seven "Databricks Interview Q&A deck" rows in the [question log](../interview-question-log.md#question-lists-from-interview-reports-december-2026).

**What it means:** the deck is a good self-test for Weeks 1–11. Its answers match the course, and the 2026 names it uses (Lakeflow pipelines and Jobs, Declarative Automation Bundles, AUTO CDC, Git folders) are the ones in [field note 1](#1-databricks-product-names-in-2026). Checking it against the course found eleven topics the syllabus didn't name, now added to the days where they belong:

| Topic | Day |
|---|---|
| Account vs workspace vs metastore | 1 |
| `QUALIFY` for the latest row per key | 8 |
| The disk cache vs `cache()` | 19 |
| [Predictive optimization](https://docs.databricks.com/aws/en/optimizations/predictive-optimization) and when you still run `ANALYZE TABLE` | 23 |
| All-purpose vs jobs compute vs SQL warehouse; standard vs dedicated access mode | 25 |
| Row-level concurrency (deletion vectors + row tracking) | 29 |
| [VACUUM FULL vs LITE](https://docs.databricks.com/aws/en/delta/vacuum), the 0-hour retention trap, `UNDROP TABLE` | 33 |
| Lakeflow Connect managed connectors vs Auto Loader | 36 |
| [AUTO CDC FROM SNAPSHOT](https://docs.databricks.com/aws/en/ldp/cdc) for sources with no change feed | 53 |
| Migrating Hive metastore tables to Unity Catalog | 71 |
| [ABAC policies](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/policies) on governed tags | 72 |

**Three answers to sharpen when you practise:**

- *"When should you cache?"* On serverless compute (what Free Edition runs) `cache()` and `persist()` aren't the tool; the disk cache and Delta's file statistics do that work. Say which compute you mean before answering.
- *"Default shuffle partitions?"* 200 is the open-source default. Add that AQE coalesces them at runtime and that serverless tunes them for you, so the number rarely matters on Databricks.
- *"Rerun everything after task 7 of 9 failed?"* Repair run is the answer, but only because the tasks are idempotent. Lead with that condition, as Day 34's rerun test does.

**How to use it:** the deck's own advice is right: pick five questions, answer them aloud without notes, and the ones you stumble on are tomorrow's review. Do it on each Day 7 review from Week 3 to Week 11.

### 14.3 Five production failures worth reading

**The post** (Afaque Ahmad) lists five documented failures, each with a one-line lesson. The original postmortems, which are better reading than the summary:

| Failure | Original | The lesson | In the course |
|---|---|---|---|
| Hex: an ETL pipeline took down production | [We took down production by misconfiguring our ETL](https://hex.tech/blog/we-took-down-production/) | A CDC connector reads the source's write-ahead log. If the sync stalls, the replication slot keeps the WAL from being cleaned up until the source database runs out of disk. Alert on WAL size and sync failures on the *source*, too | Day 36 (CDC's load on the source), Day 40 |
| Cloudflare: about 55% of customer logs lost | [Incident on 14 November 2024, resulting in lost logs](https://blog.cloudflare.com/cloudflare-incident-on-november-14-2024-resulting-in-lost-logs/) | A bad config change, then a failsafe that had never been tested at full load made it worse. Test failsafes under load, and switch on the overload protection you already have | Day 47 (back-pressure, overload) |
| PostHog: one metric, three answers | *As reported*; the original postmortem wasn't found | A write that succeeded isn't readable on every replica yet. Check before you mark data ready | Day 61 (reconcile before you publish); "freshness" in Day 128 |
| GitLab: database recovery gone wrong (2017) | [Postmortem of database outage of January 31](https://about.gitlab.com/blog/2017/02/10/postmortem-of-database-outage-of-january-31/) | Several backup methods existed and none restored cleanly. A backup isn't a recovery plan until you've tested the restore | Day 75 (backups vs time travel) |
| Cloudflare: a data center lost power and failover fell short (Nov 2023) | [Post mortem on the control plane and analytics outage](https://blog.cloudflare.com/post-mortem-on-cloudflare-control-plane-and-analytics-outage/) | The backup site only works if everything the service depends on can move there too | SD case studies: list every dependency in the failure section |

**How to use it:** when you prepare your "hardest production issue" story (Week 14), write it in the same shape as these: what happened, impact with numbers, root cause, what you changed so it can't happen again.

### 14.4 Four gaps that sink 3–7-year candidates

**The post** (a data engineer now at Google, after loops at TCS, AFour, phData and UsefulBI): strong candidates fail because their answers sound like 10 MB laptop CSVs. The four gaps, and where the course closes each:

1. **SQL that works but explodes at 500M rows.** Interviewers watch for pruning, clustering keys, fewer shuffles, and why a self-join on a big unclustered fact table is slow and expensive. → Days 24, 26 and RQ-014's last follow-up.
2. **Treating PySpark like pandas on a bigger machine.** "Add executor memory" isn't an answer; skew, salting, broadcast limits, spill and the Spark UI are. → Days 17–22, [13.4](#134-a-learning-order-for-spark-and-the-stuck-last-task).
3. **Happy-path ETL with no failure recovery.** Duplicates, schema drift, records two days late: idempotent MERGE and backfills, watermarks, quality checks before downstream refresh. → Days 6, 30, 41, 46, 51, 65.
4. **Job duties instead of ownership.** "Worked on Airflow DAGs" says nothing; "redesigned an incremental pipeline and automated manual ops, cutting support effort by half" gets callbacks. → Week 14 résumé day, the [JD-driven prep worksheet](jd-coverage-map.md#jd-driven-interview-prep-worksheet).

A related post from a former BI developer makes gap 4's point from the other side: the tool skill fades, but knowing how the business runs, where the numbers come from and where they break, carries into the next role. Put that in your answers: say what decision your pipeline fed.

### 14.5 Count records per key without pandas

**The post:** a list of customer dicts; return how many belong to each city, without pandas. It's a warm-up, so answer in one line and then show you know the trade-off:

```python
from collections import Counter
counts = dict(Counter(c["city"] for c in customers))
# {'Patna': 2, 'Delhi': 2, 'Mumbai': 1}   (run on the post's five records)
```

The loop version (`counts[city] = counts.get(city, 0) + 1`) gives the same result and is what the interviewer may ask for next. Then connect it to the day job: this is `GROUP BY city`, and `Counter.most_common(k)` is the top-K question from the Tiger Analytics list in the [question log](../interview-question-log.md#question-lists-from-interview-reports-december-2026).

### 14.6 Six Stanford lectures on agents

**The post** recommends six lectures for AI engineer interviews. They come from Stanford's [CS329Z](https://cs329z.stanford.edu/) course on AI agents. Two video links were confirmed against the lecture titles; the other four are as the post gave them:

| Lecture | Link | Course week |
|---|---|---|
| RAG explained: from BM25 to agentic RAG (Diyi Yang) | [youtu.be/psLc-46GqY0](https://youtu.be/psLc-46GqY0) | 16–17 |
| How agents use tools: function calling and MCP (Diyi Yang) | [youtu.be/s0S38lz6O7M](https://youtu.be/s0S38lz6O7M) *(from the post)* | 19 |
| Agent design patterns: ReAct, CodeAct and more (Michael Ryan) | [youtu.be/JC_pLC5EX_w](https://youtu.be/JC_pLC5EX_w) | 19 |
| Multi-agent systems: when more agents help or hurt (Michael Ryan) | [youtu.be/TIX_ft_PQIM](https://youtu.be/TIX_ft_PQIM) *(from the post)* | 20 |
| LLM-as-a-judge: grading agents (John Yang) | [youtu.be/J61-q-mk9y0](https://youtu.be/J61-q-mk9y0) *(from the post)* | 18 |
| Agent safety: prompt injection and guardrails (Diyi Yang) | [youtu.be/svGRZtwuUs4](https://youtu.be/svGRZtwuUs4) *(from the post)* | 20 |

Watch each one in the week it belongs to, not as a binge: they're listed again in [external resources](external-resources.md#weeks-1920-agents).

### 14.7 Fifteen engineering case studies, read one a day

**The post** (José Siles) lists 15 company engineering write-ups to read one a day. Here are the originals instead of the post's short links, and the course week each one belongs to. Read each in the week shown and ask the system-design question: what was the constraint, what did they choose, what did it cost? Each one is now a full study page (explanation, diagram, trade-offs, challenges, interview questions) in [🏢 company case studies](../case-studies/README.md).

| Case study | Original | Week |
|---|---|---|
| OpenAI scales PostgreSQL for ChatGPT | [openai.com](https://openai.com/index/scaling-postgresql/) | 12 (serving, OLTP vs analytics) |
| Discord stores trillions of messages | [discord.com](https://discord.com/blog/how-discord-stores-trillions-of-messages) | 12, 13 |
| Netflix orchestrates workflows with Maestro | [Netflix Tech Blog](https://netflixtechblog.com/maestro-netflixs-workflow-orchestrator-ee13a06f9c78) | 10 |
| Shopify readies its data platform for Black Friday | [shopify.engineering](https://shopify.engineering/reliably-scale-data-platform) | 10, 13 |
| Notion builds its data lake | [notion.com](https://www.notion.com/blog/building-and-scaling-notions-data-lake) | 5–6 (CDC into a lake) |
| Spotify's data platform collects events | [Spotify Engineering, part II](https://engineering.atspotify.com/2024/5/data-platform-explained-part-ii) | 6–7 |
| Datadog's Husky queries trillions of events | [datadoghq.com](https://www.datadoghq.com/blog/engineering/introducing-husky/) | 4 (columnar storage, skipping) |
| Uber builds incremental data lakes with Hudi | [uber.com](https://www.uber.com/blog/ubers-lakehouse-architecture/) | 5–6 |
| Pinterest ingests databases with CDC | [InfoQ summary](https://infoq.com/news/2026/02/pinterest-cdc-db-ingestion/) (the original is on Pinterest's Medium blog) | 6, Day 36 |
| Stripe builds real-time analytics for Billing | [stripe.com](https://stripe.com/blog/how-we-built-it-real-time-analytics-for-stripe-billing) | 7 |
| Cloudflare builds Jetflow | [blog.cloudflare.com](https://blog.cloudflare.com/building-jetflow-a-framework-for-flexible-performant-data-pipelines-at-cloudflare/) | 3–4 (pipeline performance) |
| Slack moves its EMR pipelines off SSH | [slack.engineering](https://slack.engineering/from-ssh-to-rest-a-security-driven-modernization-of-slacks-emr-data-pipelines/) | 10–11 (orchestration, security) |
| Meta migrates its data ingestion systems | [engineering.fb.com](https://engineering.fb.com/2026/05/12/data-infrastructure/migrating-data-ingestion-systems-at-meta-scale/) (the closest match found for the post's title) | 26 (migration, SD-26) |
| Airbnb upgrades its warehouse to Iceberg | [Airbnb Engineering](https://medium.com/airbnb-engineering/upgrading-data-warehouse-infrastructure-at-airbnb-a4e18f09b6d5) | 2 (Day 12, table formats) |
| DoorDash processes real-time events with Kafka and Flink | [careersatdoordash.com](https://careersatdoordash.com/blog/building-scalable-real-time-event-processing-with-kafka-and-flink/) | 6–7 (Days 40, 43) |

### 14.8 Bringing on-premises SQL Server or Oracle into Databricks

**The post:** three routes, each with a rule of thumb: "ADF for orchestration, JDBC for custom code, Lakeflow Connect for CDC."

| Route | How it works | Choose it when | Watch out for |
|---|---|---|---|
| ADF + self-hosted integration runtime | An agent inside the network pushes data out to ADLS; Databricks picks it up (Auto Loader → bronze) | The company already runs ADF; many sources driven by a metadata table; no inbound ports allowed | Two services to run and monitor; the runtime machines are yours to patch |
| Spark JDBC over VPN/ExpressRoute | Databricks reads the database directly | A few tables, custom logic, network already connected | Parallel reads need `partitionColumn`/`numPartitions`, or one task reads everything; the load lands on the source |
| Lakeflow Connect | Managed connectors with incremental CDC into Unity Catalog tables. Databricks documents [SQL Server](https://docs.databricks.com/gcp/en/ingestion/lakeflow-connect/sql-server-reference) and [Oracle](https://docs.databricks.com/aws/en/ingestion/lakeflow-connect/oracle-reference) connectors | You want CDC with little to run, on Unity Catalog | Check the connector's limits page for your version and edition; CDC still loads the source ([14.3](#143-five-production-failures-worth-reading), Hex) |

In an interview, start from the constraint (network rules, team skills, CDC needed or not), not the tool. This is now part of Day 36.

### 14.9 DuckDB 2.0 and when you don't need Spark

**The post** is an infographic on DuckDB 2.0. Checked against DuckDB's [2.0.0 announcement](https://duckdb.org/2026/10/21/announcing-duckdb-200) (21 October 2026, an LTS release): the headline changes are a client-server mode and an extensible SQL parser. The other items on the graphic (async I/O, VARIANT, triggers, an agent output mode, NEAREST joins) are *as reported*; check the release notes before quoting them.

Its size guide ("up to ~100 GB DuckDB, 100 GB–1 TB test both, over 1 TB usually Spark") is one author's rule of thumb, and the graphic itself says limits depend on hardware, queries and concurrency. The course's own measurement is in [13.3](#133-when-not-to-use-spark): 519.5 MB in 2.6 s on 4 cores. The interview answer stays the same: ask about size, growth, joins and the platform already in use, then choose.

### 14.10 A reading list: the systems behind your tools

**The post** (a principal data engineer) lists 15 papers and engineering write-ups: LinkedIn's Kafka, Google's MapReduce and Dremel (BigQuery), Berkeley's Spark RDDs, Meta's Presto and Scuba, Snowflake's separation of storage and compute, Amazon's "Redshift re-invented", Netflix's Iceberg and Keystone, Uber's Michelangelo, Flink's stateful streaming, Cloudflare's ClickHouse analytics, dbt's analytics engineering workflow, and Twitter's Storm and the Lambda architecture. The post's links weren't visible.

Don't read them all at once. One per related week is enough: **Spark RDDs** with Week 3 (it explains lazy evaluation and lineage), **Dremel** with Day 12 (columnar nested storage, the idea behind Parquet), **Kafka** with Day 40, **Flink** with Day 43, **Snowflake** with Day 1 (storage and compute separation, the lakehouse's ancestor), **Lambda architecture** with SD-14. The interview value is one sentence of history: "Spark replaced MapReduce because keeping data in memory between steps avoided writing to disk after each one."

### 14.11 You don't own a model you can't rebuild

**The post:** a model is the output of four inputs: a data snapshot, a code commit, an exact environment, and a config with its random seeds. Lose one and debugging a bad retrain is guesswork. Record an immutable snapshot ID, pin the environment (lockfile, image digest), register the run (commit, config, seeds, metrics). GPUs aren't bit-for-bit reproducible, so aim for *statistical* reproducibility: retrain on a few seeds and check the new result falls inside the known variance band.

On Databricks this is a Delta table version or timestamp for the data, the Git commit and pinned requirements for code and environment, and MLflow for config, seeds and metrics. It's now part of Day 166 (Week 24).

### 14.12 Also in this batch

- **Ramu G's 18 Databricks questions** are the same 18 already mapped in the [question log](../interview-question-log.md#question-lists-from-interview-reports-december-2026) ("18 Databricks questions" rows), so nothing new was added.
- **A BI and Fabric analyst's year in review:** an AI assistant built as a side project ran in a real business for a year, and Claude Code with MCP sped up Power BI work. The lesson matches 14.4: AI speeds up the work, but understanding the question, trusting the numbers and getting people to use the result didn't change.

---

## 15. From posts (December 2026, batch 5)

Posts you shared on the evening of 24 December 2026.

### 15.1 Copy-on-write vs merge-on-read: why a small MERGE rewrites so much

**The post** (Pravin Yadav, data engineer): Parquet files can't be edited, so updating one row in Delta or Iceberg can rewrite a whole ~1 GB file. If 500 changed rows sit in 500 files, the MERGE reads and rewrites all 500 files (*write amplification*). Merge-on-read fixes this: Delta **deletion vectors** or Iceberg **position deletes** record "skip row 42 in file A" in a small side file, readers apply that mask, and a later `OPTIMIZE` cleans up. Trade-off: copy-on-write gives the fastest reads (append-heavy and BI tables); merge-on-read gives fast MERGE/DELETE with a small read cost until compaction (CDC and frequent updates). The text says such a MERGE takes "several minutes"; the graphic's title says 40.

This is the same story as [13.10, the 45-minute MERGE](#1310-the-45-minute-merge-that-changed-500-rows). What this post adds is the name for the two strategies and the Iceberg side.

**What holds and what to update:**
- ✅ The mechanism and the trade-off are right. "Check how many files the MERGE rewrites before scaling the cluster" is the same first step as 13.10: compare `numTargetRowsUpdated` with `numTargetFilesRemoved`/`numTargetFilesAdded` in `DESCRIBE HISTORY` (Day 30).
- ⚠️ **"Copy-on-write is the default" is only partly true on Databricks.** Delta tables need deletion vectors turned on (`delta.enableDeletionVectors = true`), but a workspace setting can turn them on automatically for new tables created from SQL warehouses or Databricks Runtime 14.x and above. Its default varies by region, and Databricks says the default is moving to "all new tables". **Iceberg v3 tables on Databricks have deletion vectors by default** ([deletion vectors](https://learn.microsoft.com/azure/databricks/delta/deletion-vectors), [workspace setting](https://docs.databricks.com/aws/en/admin/workspace-settings/deletion-vectors)). So on Databricks, check the table: `SHOW TBLPROPERTIES t` and `DESCRIBE DETAIL t` (table features).
- ⚠️ **Iceberg has two merge-on-read formats.** v2 writes *position delete files*, which pile up and slow reads. v3 replaces them with one binary *deletion vector* per data file, stored in a Puffin file. In open-source Spark, Iceberg uses copy-on-write unless you set `write.delete.mode`, `write.update.mode` and `write.merge.mode` to `merge-on-read` ([AWS on Iceberg v3 deletion vectors](https://aws.amazon.com/blogs/big-data/accelerate-data-lake-operations-with-apache-iceberg-v3-deletion-vectors-and-row-lineage)).
- ➕ **GDPR deletes need one more step.** A deletion vector only *hides* the row: the old Parquet file still holds it. To remove it physically, run `REORG TABLE t APPLY (PURGE)`, then `VACUUM` once the retention period has passed. Databricks also warns that ordinary compaction doesn't guarantee every soft-deleted row gets rewritten (Day 33).
- ➕ **Merge-on-read doesn't fix a MERGE that has to search everywhere.** If the ON clause can't prune files, the engine still *reads* the whole table to find the 500 rows. Deletion vectors only make the *write* smaller. Pruning predicates and clustering (13.10) are still the first fix.
- ➕ **Client support matters.** Turning deletion vectors on upgrades the table protocol, so older readers can't open the table. On Databricks without Photon, MERGE uses them from Runtime 14.3 LTS.

**Interview angle:** "A MERGE of 500 rows takes 40 minutes. Walk me through it." A good answer goes metrics → pruning → duplicate keys → deletion vectors (and what they cost on reads) → compaction. Practise on **Day 30** (MERGE in depth), **Day 27** (slow-MERGE lab) and **Day 33** (REORG PURGE, VACUUM); Iceberg delete files belong with **Day 12** (table formats).

### 15.2 Six levels of working with an AI coding agent

**The post** (author cut off in the screenshot) describes six levels:
1. Copy and paste between a chat window and your notebook.
2. Pair with the agent inside your repo: point it at schemas and models, agree a plan, review every diff.
3. Give one agent a repeatable workflow: conventions in `CLAUDE.md`, reusable skills for tasks such as building or reviewing a data model, and hooks that run checks after edits so the agent fixes its own work before opening a PR.
4. Close the loop across agents: an orchestrator hands implementation, testing and review to sub-agents; a validation agent checks the combined result and sends specific findings back.
5. Agents decide how to delegate: the lead agent picks skills and starts sub-agents, independent branches run in parallel Git worktrees, then return changes and test results.
6. A dedicated harness: the ticket queue, repos and CI connect to a persistent runtime that keeps state across runs, scopes tool permissions, runs evals, limits retries, and separates what ships automatically from what needs a person's approval.

The author puts themselves between levels 4 and 5 and runs several agents at once, each in its own worktree.

**How to use it in this course:**
- This repo is already a level 3 example: `CLAUDE.md` holds the conventions, `tools/templates/` are the reusable task shapes, and `tools/build_html.py` printing `broken: 0` is the check that runs before every commit. Say that in an interview: *show* level 3 before claiming level 5.
- Levels 4–6 are the multi-agent patterns from **Day 136** (supervisor, router, handoffs) applied to code. Level 6 is the same list as a production agent platform: durable state, scoped permissions, evals, retry limits and human approval gates (Weeks 19–20, Week 18 evals).
- What interviewers probe: how you **verify** an agent's work (tests, reconciliation, review), how you **limit** what it may touch, and when you'd *not* add more agents. Higher levels mean more parallel work, but also more cost and more chances for a wrong change to slip through.

### 15.3 Five volunteering sites for real AI project experience

**The post** (Jean Lee, describing herself as an ex-Meta hiring manager; slide 7 of 7 wasn't in the screenshots): to break the "no experience, no job" loop, volunteer on real projects:

| Site | What it offers (from the post, checked against each site) |
|---|---|
| [DataKind](https://www.datakind.org) | Data science and AI projects for nonprofits, led by DataKind staff |
| [Idealist](https://www.idealist.org) | A volunteer job board: search "AI engineer" or "data engineer" and filter by remote |
| [Catchafire](https://www.catchafire.org) | Short, scoped skills-based projects with nonprofits |
| [UN Volunteers](https://app.unv.org) | Online UN volunteer assignments, including data and tech roles |
| [Omdena](https://www.omdena.com) | Team AI projects for social good, including local chapters |

**How to use it:** treat a volunteer project as a portfolio project with a real user. It gives you what Week 26 asks for: a README, an architecture diagram, a results table and a story about trade-offs ([§10](#10-market-signals-and-your-portfolio)). Pick one that needs a *data pipeline* plus an AI piece (RAG, classification, extraction), not only a notebook model. Many listings are US-based or ask for a time commitment, so filter for remote and check the hours before you apply.

### 15.4 GCCs opening in India, 2026–2027 (unverified)

**The post:** an infographic titled "Top 100 companies setting up GCCs in India (2026–2027)", grouped by city, with no source. It shows about 60 logos, not 100, and its "operational / announced / watchlist" colour key isn't applied to the logos. **Treat it as a list of leads, not facts.**

For Pune it shows Generac, Syensqo, QAD, Wacker, SonicWall, Infinite Electronics, ArcelorMittal, Mizuho, Jefferies and Hershey. Before you target any of them, check for the company's own announcement or a news report, and look for data or AI roles on their careers page. Global capability centres often hire for Databricks, Azure and data platform work, so the [JD coverage map](jd-coverage-map.md) process fits each JD you find.

### 15.5 Two more interview reports

Both lists are mapped question by question in the [question log](../interview-question-log.md#question-lists-from-interview-reports-december-2026). What stands out:

- **A 15-question data engineer round** (company and author cut off in the screenshot): the Spark questions are all *scenarios with numbers*: one of 200 partitions takes 35 minutes, 100 GB in and 2 GB out, 600 GB in 4 hours. Practise answering with the same method each time: measure (task time distribution, input and shuffle sizes), name the cause, change one thing, re-measure (Day 20). It also asks about **Amazon Redshift**: COPY vs INSERT, and sort keys. The course doesn't teach Redshift, but the ideas carry over: bulk-load many similar-sized compressed files in parallel rather than inserting rows (Databricks `COPY INTO`, Day 36), and sort keys do the job that data skipping and liquid clustering do on Delta (Day 24).
- **Mastercard Data Engineer II / Senior** (33 questions "reported by candidates"; the post's salary figures are the author's claim, and its paid kit is left out): heavily Azure (ADLS, ADF, Synapse, RBAC vs SAS), plus Spark, SQL coding and system design. Two to prepare specially: **pivot with dynamic columns** (now on Day 8) and **"ADF copies 100 files, 50 fail: retry only the failed ones"** (lab A4: log each file's status in a control table and rerun from it; in Lakeflow Jobs, *repair run* reruns only the failed tasks). "ADLS Gen1 vs Gen2" is now history: Gen1 was retired in 2024, so say that and explain Gen2 (Blob storage with a hierarchical namespace).

### 15.6 DuckDB on AWS: Athena preview and the EMR/Redshift plan

**The post** (Vinit Jain): stop starting a Spark cluster for a 50 GB dataset. The graphic says DuckDB handles "up to a few 100 GBs", "50M rows in 0.1 s", reads S3/Parquet/Iceberg/Delta directly, and is "now distributed on AWS Athena (preview)", with EMR and Redshift in 2027. Rule of thumb: DuckDB when one machine is enough, Spark when it isn't.

This is a different post from [14.9](#149-duckdb-20-and-when-you-dont-need-spark). What checks out:
- ✅ **Athena powered by DuckDB is in preview**, and Athena can spread one DuckDB query over many serverless workers when it's too big for one ([AWS docs](https://docs.aws.amazon.com/athena/latest/ug/use-duckdb.html)). AWS calls the distributed plugin *DuckDB Scales* and says it will be open-sourced in 2027. AWS plans to bring DuckDB to **EMR and Redshift "through 2027"** ([The New Stack](https://thenewstack.io/aws-duckdb-athena-redshift-emr/)).
- ⚠️ "50M rows in 0.1 s" depends entirely on the query, the hardware and whether the data is already in memory: treat it as marketing. The course's own measurement is in [13.3](#133-when-not-to-use-spark).
- ➕ Interview angle: "single-node vs distributed" is no longer one engine versus another. The same engine (DuckDB) now comes in both forms, and on Databricks, serverless compute already removes the "wait 5 minutes for nodes" part. So the honest answer is about data size, concurrency, and where the data and governance already live.

### 15.7 Real-time analytics with ClickHouse

**The post** (Muhammad Jawwad): ClickHouse, an open-source columnar OLAP database, in a Source → Kafka → Flink → Kafka → ClickHouse pipeline for event and observability data. A commenter (a Cloudera field CTO) asks: why not write Flink's output straight to ClickHouse?

**The design question is worth practising:**
- **Writing back to Kafka first** lets many consumers read the processed stream (ClickHouse, alerting, a lakehouse table, another team), lets ClickHouse ingest at its own pace through its Kafka table engine, and lets you replay into ClickHouse after an outage or schema change without rerunning Flink. It's the streaming version of keeping a Silver layer.
- **Writing directly** removes a hop, a copy of the data and some latency. That's fine when ClickHouse is the only consumer and you can rebuild from the raw topic.
- Either way, watch **duplicates** (Flink restarts replay events; use idempotent inserts or ReplacingMergeTree-style dedup) and **small inserts** (ClickHouse wants batched writes).

On Databricks the same shape is Kafka → Structured Streaming / Lakeflow pipeline → Delta, served by a SQL warehouse; a dedicated real-time OLAP store (ClickHouse, Pinot, Druid) earns its place when you need sub-second queries for many concurrent users. See [CS-07 (Datadog)](../case-studies/CS-07-datadog-husky.md) and [CS-15 (DoorDash)](../case-studies/CS-15-doordash-iguazu.md), and Week 7.

### 15.8 From tables to ontology, and Databricks' bet on the context layer

**Two posts on the same theme:**
- **"From tables to ontology"** (head of engineering at BigHammer.ai; name partly cut off): a `customer_id` column doesn't tell a platform what a customer *is*, how customers relate to orders, accounts or claims, or which business rules apply. An ontology models those concepts and relationships separately from the physical tables, the way object-oriented programming models entities. Unity Ontology is a step that way; schema-to-ontology mapping is the start, and the value comes from capturing and refining business knowledge.
- **"Databricks' biggest bet isn't on LLMs"** (author not visible): the 16 December funding goes into Genie and Unity Ontology. Models are interchangeable, context (definitions, permissions, relationships, decision history) isn't: Data → Context → Models → Actions.

**What checks out:** Databricks raised **$4 billion at a $236 billion valuation** on 16 December 2026 (TPG led), with annualised revenue over **$8 billion** and **more than 70%** year-on-year growth in Q3; the money goes partly into Genie and Unity Ontology, which launched the same day ([SiliconANGLE](https://siliconangle.com/2026/12/16/databricks-raises-4b-following-latest-revenue-growth-milestone/)). The Ali Ghodsi quote ("your data and how your business runs are now your most valuable IP") is *as quoted in the post*; the coverage checked here quotes him on building "a horizontal context layer" instead. "Genie could become a spinoff" is the author's prediction, nothing more.

**For the course:** this is the same idea as [13.1](#131-unity-ontology-the-context-layer-for-agents) and the semantic layer on Day 81. In an interview, connect it to work you can show: table and column comments, governed tags, metric views and certified KPIs are the context an agent (Genie, or your own via MCP) needs before it can be trusted to act.

### 15.9 "Data engineering is dead": who validates what agents build?

**The post** (author not visible): picture development, testing, deployment and monitoring agents running the whole data stack. Someone still has to check that the design meets the business need, that integrity, partitioning, performance and security are right, that the right data flows, and that quality, lineage and governance hold. Generating something that *runs* isn't the same as it being *correct*. The author expects smaller teams with higher expectations, less hand-coding, more weight on architecture, governance and quality, and engineers acting as orchestrators and reviewers of AI work.

This matches [14.1](#141-fifteen-fundamentals-that-ai-coding-doesnt-replace), [14.4](#144-four-gaps-that-sink-37-year-candidates) and the agent levels in [15.2](#152-six-levels-of-working-with-an-ai-coding-agent). The practical takeaway for interviews: describe **how you verify** generated work: reconciliation counts and sums (Day 180), data tests and expectations (Days 67, 51), reviewing the query plan, and checking access rules. That's the skill that becomes more valuable as more code is generated.

### 15.10 Search optimization: text lookups without Elasticsearch

**The post** (Ali Ghodsi, Databricks CEO): Databricks "will be able to" run very fast needle-in-a-haystack queries (find one IP address in security logs, or one span in a trace) on lakehouse data, a job that used to need OpenSearch or Elasticsearch. You enable search on a column and call `search_substring()` or `search_word()`.

**What checks out** ([docs](https://docs.databricks.com/aws/en/optimizations/search-optimization), [Databricks blog](https://databricks.com/blog/accelerating-full-text-search-lakehouse-search-optimization)): the feature is **generally available** (the blog is dated 17 December 2026), so "will be able to" undersells it.
- Enable it per column: `ALTER TABLE logs ALTER COLUMN message ENABLE SEARCH OPTIMIZATION;` (`SUBSTRING` mode is the default; add `WORD` for whole words and phrases).
- `SUBSTRING` mode speeds up `search_substring`, `contains`, `startswith`, `endswith`, `LIKE` and `ILIKE` for literal patterns of at least 5 characters. `WORD` mode speeds up `search_word` for words of at least 3 characters.
- Requirements: Databricks Runtime 19 or above; a Unity Catalog **managed** Delta or Iceberg table with row tracking and predictive optimization on, and partitioned or clustered (a table that isn't partitioned or clustered by a date or timestamp must be 1 TB or less). Not for streaming tables, materialized views, or tables with row filters or column masks.
- Predictive optimization builds the index in the background on serverless compute, billed to you. The "up to 95% lower latency" figure is Databricks' own.

**How it works, in the course's terms:** it's data skipping for text. File statistics (min/max) can't tell you which files contain `ERR-2471`; a search index maps tokens to the files and rows that contain them, so the query reads only those files and then checks the matches. Learn it on **Day 24** next to liquid clustering. Interview angle: "Would you keep Elasticsearch for log search?" Answer with the trade-off: search optimization avoids copying logs into a second system and keeps Unity Catalog governance, but a dedicated search engine still wins for relevance ranking, fuzzy matching and sub-second interactive search for many users.

### 15.11 Agents in production: the follow-up questions

**The post** (Anita Kumari, ending with a free workshop promotion): a candidate says he has built three AI agents. "How many are in production?" Silence. Then: what happens when a tool call fails, how does it recover midway, how do you stop it looping all night, who finds out when it's wrong?

These four questions are now [RQ-017](../interview-question-log.md#rq-017--your-agent-is-in-production-what-happens-when-a-tool-call-fails) with a model answer, and stopping conditions are on Day 127. The lesson is the one in [15.2](#152-six-levels-of-working-with-an-ai-coding-agent): a demo shows the happy path; an interview for an agent role tests retries, checkpoints, limits, tracing and evaluation. Project 3 (Week 21) is where you build an agent you can answer these questions about.

### 15.12 Polars from the command line

**The post** (Khuyen Tran, CodeCut): `polars -c "SELECT * FROM 'foods.csv' WHERE cal > 200"` runs SQL on a CSV, Parquet or NDJSON file with no Python, so teammates who know SQL but not Python can use Polars.

**What checks out:** Polars released a new CLI on 1 December 2026, a compiled Rust binary installed with `uv tool install polars-cli` (or downloaded from GitHub), with `-c` for the query and `--format csv` for output ([Polars announcement](https://polars.io/posts/announcing-agentic-polars-cli/)). It was designed partly for AI agents: exit codes, error messages with hints, and examples in `--help`. Delta Lake and Iceberg are planned, not there yet. (An older `polars-cli` repository was archived in 2025, so use the new one.)

**For the course:** it sits with DuckDB in the single-machine toolbox ([13.3](#133-when-not-to-use-spark), [15.6](#156-duckdb-on-aws-athena-preview-and-the-emrredshift-plan)). Use either to check a file before it reaches the lakehouse (count rows, find bad values), and keep Spark for data that doesn't fit one machine.

### 15.13 From VS Code to a scheduled Databricks job

**The post** (author cut off; only slides 5 and 6 of 8 were in the screenshots): turn a laptop script into a daily Databricks job from VS Code: create a free account, install the Databricks extension and CLI, log in, check the connection, write the script (`requests.get(url).json()` → `spark.createDataFrame(rows)` → save a table), put it in a job defined in a small YAML file (task 1 runs the script, task 2 runs a pipeline that removes duplicates), deploy with one command, run it, then switch on the schedule. The point beginners miss: the laptop only sends the code. Databricks runs the job, calls the API and saves the data, so it still runs with the laptop closed.

This is **Day 66** (Declarative Automation Bundles, deployed with `databricks bundle deploy`) and **Day 64** (Lakeflow Jobs: task dependencies, schedules). Two things to add when you build it: keep the API key in a secret scope, not in the script, and make the load idempotent (MERGE on a key, or overwrite the day's slice), so a rerun doesn't duplicate rows and the dedup step isn't hiding a bug.

### 15.14 A Forward Deployed Engineer JD that is really a senior Databricks role

A recruiter post for **Suvinix Tech** (5 FDE positions, 9+ years, Pan India) is logged as [JD-05](jd-coverage-map.md#jd-05--suvinix-tech-forward-deployed-engineer-recruiter-post). Despite the title, it asks for no agent or LLM work: Spark internals and Spark UI debugging, Databricks with Unity Catalog and Lakeflow Jobs, SQL and SCDs, streaming, cloud, Kafka, CI/CD with Terraform or bundles, and client-facing consulting. The title "FDE" now covers two different jobs: a customer-facing senior data engineer (this one), and an engineer who builds agentic AI for customers (the [AI FDE course](../../ai-fde-forward-deployed-engineer-agentic-ai-architect/COURSE-PLAN.md)). Read the skills, not the title. The recruiter's contact details are left out.

### 15.15 Eighteen questions that keep coming back

**The post** (Shubham D.; it ends by selling a "DE kit", left out): a friend's technical rounds at 15 companies, including Deloitte, KPMG, PwC, EY and TCS, repeated the same three skills: SQL, Python and PySpark, with "70–80%" of questions repeating (*as reported*). The 18 are mapped in the [question log](../interview-question-log.md#question-lists-from-interview-reports-december-2026). The SQL and PySpark ones are already practised in Weeks 1–3 and drills 1.1–1.4. The six Python puzzles weren't in the course, so here are tested solutions (output checked with `python3`):

```python
from collections import Counter, OrderedDict

def is_anagram(a, b):                      # "Listen", "Silent" -> True
    return Counter(a.replace(" ", "").lower()) == Counter(b.replace(" ", "").lower())

def reverse(s):                            # no slicing: "spark" -> "kraps"
    out = []
    for i in range(len(s) - 1, -1, -1):
        out.append(s[i])
    return "".join(out)

def first_non_repeating(s):                # "swiss" -> "w"
    counts = Counter(s)
    return next((ch for ch in s if counts[ch] == 1), None)

def flatten(items):                        # [1, [2, [3, 4]], [], 5] -> [1, 2, 3, 4, 5]
    for x in items:
        if isinstance(x, list):
            yield from flatten(x)
        else:
            yield x

class LRUCache:                            # capacity 2: put a, put b, get a, put c -> keeps a, c
    def __init__(self, capacity):
        self.capacity, self.data = capacity, OrderedDict()
    def get(self, key):
        if key not in self.data:
            return None
        self.data.move_to_end(key)
        return self.data[key]
    def put(self, key, value):
        self.data[key] = value
        self.data.move_to_end(key)
        if len(self.data) > self.capacity:
            self.data.popitem(last=False)

def duplicates(nums):                      # [3, 1, 3, 2, 1, 5] -> {1, 3}
    seen, dups = set(), set()
    for n in nums:
        (dups if n in seen else seen).add(n)
    return dups
```

Say the complexity out loud: anagram, first non-repeating and duplicates are O(n) time with O(k) extra memory for k distinct values; the LRU cache is O(1) per operation. On "minimal memory": if the list can be changed and the values are 1..n, you can mark seen values by negating `nums[abs(v) - 1]` for O(1) extra memory; otherwise sorting first gives O(1) extra memory at O(n log n) time. Run them with `course python file.py`.

### 15.16 Ontology or context layer: what's actually new?

**The post** (Julien Gagnet, distinguished engineer at Michelin, on a 10-minute *Small Data FM* episode): in seven weeks Snowflake, AWS, Starburst and Databricks all announced an ontology or context layer for AI agents. Compared with a semantic layer, "not that much" is new. The part worth keeping is a test by Cube: an agent given a 4 KB text file of business rules got 17–23 points more accurate. Cube sells a semantic layer, so allow for that; but it's a text file anyone can write. Advice: keep your definitions in your own repo and treat the vendor's copy as a copy. The episode also mentions a vector type coming to Iceberg v4.

**What checks out:**
- ✅ Cube's [benchmark](https://cube.dev/blog/why-semantic-layers-make-llm-analytics-reliable-a-paired-benchmark-across-three-frontier-models): its "semantic layer" condition was a **4 KB hand-written markdown file** of measures, conventions and disambiguation rules pasted into the prompt. Accuracy rose from 45–51% to 68–69% across three models (+17.2 to +23.2 points). Vendor-run, one dataset.
- ⚠️ **Iceberg vector type:** proposed, not accepted. The spec version it lands in isn't settled, and it waits on Parquet deciding its own `VECTOR` logical type ([summary of the dev-list discussion](https://datalakehousehub.com/blog/iceberg-native-vector-type/), a single author's account). Don't say "Iceberg v4 has vectors" in an interview.

**For the course:** this sharpens [13.1](#131-unity-ontology-the-context-layer-for-agents) and [15.8](#158-from-tables-to-ontology-and-databricks-bet-on-the-context-layer). The cheapest context layer is a version-controlled file of metric definitions and rules, the same content as Day 81's metric views and Unity Catalog comments. Write it once in the repo, then publish it to whichever tool needs it (metric views, Genie instructions, an MCP server). Measure before and after with an eval set (Week 18).

### 15.17 A new column breaks the Delta write

**The post** (Prerna Vashisht): the source added a column, and the Delta append now fails because Delta enforces the table schema. Fix: `.option("mergeSchema", "true")` on the write adds the new column. It won't fix incompatible type changes.

**What holds and what to add (Day 32):**
- ✅ Correct, and failing is the *right* default: it stops an upstream change from silently reshaping a table.
- ➕ Decide on purpose rather than leaving `mergeSchema` on everywhere: a typo'd column name would also be added. In Auto Loader, `cloudFiles.schemaEvolutionMode` (`addNewColumns` by default, or `rescue`, `failOnNewColumns`, `none`) and the `_rescued_data` column make the choice explicit (Day 36).
- ➕ Type changes: Delta **type widening** handles safe changes such as INT → BIGINT when the table feature is enabled; anything else (STRING → INT) needs a cast in your code or a rewrite.
- ➕ Renames and drops need **column mapping**, not `mergeSchema`. For a MERGE, schema evolution is `MERGE WITH SCHEMA EVOLUTION`.
- Interview angle: "A producer added a column" is the Day 32 question; a good answer covers enforcement, the evolution options, and who gets alerted.

### 15.18 Delta layout in three stages

**The post** (Jakub Lasak), as a joke: stage 1, partition by `user_id` and own 4 million folders with one tiny file each; stage 2, partition by date and defend it in a 40-message Slack thread; stage 3, write `CLUSTER BY`, ship it, and stop having opinions about folders.

It's the Day 24 lesson in three lines. Partitioning on a high-cardinality column creates the small-file problem (Day 23); date partitions help only when queries filter on date and each partition holds about a gigabyte or more; liquid clustering (or `CLUSTER BY AUTO` with predictive optimization) is Databricks' current recommendation for new tables. Keep the nuance for interviews: partitioning still has uses, such as dropping or overwriting whole date ranges and very large append-only tables.

### 15.19 A textbook SCD2 merge that was still wrong

**The post** (Quais Raza Zaidi): a senior DE job listed PySpark, Delta, SCD Type 2 and "hands-on Claude Code, strongly preferred". An agent can write a decent SCD2 merge and its tests in a minute. But in the author's old job, a textbook SCD2 merge (history kept, `is_current` flags right) still gave the business wrong values, because the **source system reversed transactions after they'd been loaded** and the logic didn't know. An agent would have written the same merge and passed the same tests, because nobody had told it either. It was found when **reconciliation** started failing and was traced back layer by layer.

**For the course:** this is why Day 61 reconciles against the source independently of the pipeline (counts, then sums, then row hashes, stored per run), and why "learn the source system" is a real skill. In a design answer, ask the source questions: can records be updated or reversed after the fact? Is there a change feed, or only snapshots (then AUTO CDC FROM SNAPSHOT, Day 53)? How late can corrections arrive? Pair it with [15.9](#159-data-engineering-is-dead-who-validates-what-agents-build): agents write the SQL; you need to know when it's wrong.

### 15.20 Thirty-five tips for junior engineers in the AI era

**The post** (a senior engineering manager at Atlassian with 13 years' experience; it ends with a paid 1:1 link, left out). The ones that map straight onto this course:
- **Fundamentals:** learn one language well; get strong at SQL; know what happens between a button click and a database write; keep data structures and algorithms warm (Weeks 1–4, the Python track).
- **Working with AI:** write code without AI for a few hours a week; read every line AI writes before the PR; if you can't explain it, it isn't ready; ask "why does this work?" more than "fix this"; keep a list of where AI gets things wrong; decide the test cases yourself (15.2, 15.9).
- **Production:** debug with logs and traces before asking AI; learn how your service fails; join incident calls; read old postmortems ([14.3](#143-five-production-failures-worth-reading), the case studies).
- **Design and communication:** start system design early (the weekly SD case studies); ask what a design costs per month; write one-page design docs (Day 95); explain your work in two minutes (every Day 7 mock).
- **Career:** finish one project before starting the next; keep one side project running for six months; volunteer for the migration nobody wants (Day 180); write down wins monthly; after a failed interview, write down every question you missed. That last one is what the [question log](../interview-question-log.md) is for.

Closing line worth keeping: *AI will keep getting better at writing code; your job is to get better at knowing whether that code is right.*

### 15.21 The 45-minute MERGE again, and SCD2 in one MERGE

**The slow MERGE post** (Azure Databricks, 800 million rows, 500 changed rows an hour, 45 minutes) is the same scenario as [13.10](#1310-the-45-minute-merge-that-changed-500-rows), with the same numbers (500 rows updated, ~1,280 files removed and added). Two of its claims need the corrections already in 13.10 and [15.1](#151-copy-on-write-vs-merge-on-read-why-a-small-merge-rewrites-so-much):
- ⚠️ "Duplicate source records… can produce unexpected MERGE behaviour": not unexpected. When several source rows match one target row for an UPDATE or DELETE, Delta **fails** the MERGE with a "multiple source rows matched" error. Deduplicate the source first (latest row per key).
- ⚠️ `OPTIMIZE … ZORDER BY (transaction_id)` is the older advice: use liquid clustering for new tables, add a pruning predicate (e.g. recent dates) to the ON clause, and use deletion vectors so the 500 rows don't rewrite 1,280 files.

**The SCD2 post** (Sachin Dhotre) shows the classic one-MERGE trick: the source is the staged rows (keyed by `customer_id`, which close the current row) `UNION ALL` the changed rows again with a `NULL` merge key (which can never match, so they're inserted as the new current row). It works, with one bug worth knowing for interviews: the change test `s.state <> d.state` is never true when either side is NULL, so a change **to or from NULL is silently missed**. Checked in DuckDB: `'NJ' <> NULL` is NULL, while `'NJ' IS DISTINCT FROM NULL` is true. Use `NOT (s.state <=> d.state)` in Spark SQL (or `IS DISTINCT FROM`), or compare a hash of all tracked columns. Also add a sequence or timestamp guard so an older change arriving late doesn't close a newer row, which is why Day 53 teaches AUTO CDC with `sequence_by`. Practise on **Day 30** and in **SD-05**.

### 15.22 Barclays: twelve questions on payments, Kafka and Java

**The post** (salary range and paid kits left out) lists scenario questions; they're mapped in the [question log](../interview-question-log.md#question-lists-from-interview-reports-december-2026). The system-design six are all about **correctness under retries and late changes**, which is what the course's MERGE, idempotency and reconciliation days train. Short answers to practise from:

1. **Trade amendments and cancels hours later:** key every event by trade ID with a version or sequence number; keep the latest version per trade (MERGE with `WHEN MATCHED AND s.version > t.version`, or AUTO CDC with `sequence_by`); cancels are deletes or a status. Reports read the "latest version" table, so a replay re-applies the same versions and changes nothing.
2. **10× balance checks on salary day:** serve reads from a cache or read replica that the ledger feeds, never from the ledger's write path; show "available balance" from the ledger's committed state with a clear timestamp, and rate-limit or queue rather than overload the core. Never compute balances from a stale, partial view.
3. **50,000 payments, job dies at 31,000:** give each payment an idempotency key (client batch ID + line number), record each send in a status table in the same transaction as the decision, and on rerun send only keys not marked sent. The receiving side also rejects duplicate keys, so "exactly once" is really "at least once + idempotent".
4. **Card hold of £500, bill £320, settlement in 3 days:** model holds (authorisations) separately from postings: available = ledger balance − active holds. At settlement, post £320 and release the £500 hold in one transaction; expire holds that never settle.
5. **8 hops × 30 ms token checks:** validate the user's token once at the edge, then pass a short-lived signed token (e.g. a JWT checked locally with a cached public key) or use mutual TLS between services, so each hop verifies without a network call. Authentication stays as strong; only the round trips go.
6. **37 breaks between ledger and settlement file:** a reconciliation job that matches on a stable key, classifies each break (missing on one side, amount differs, timing), writes breaks to a table with status and owner, and is idempotent so a rerun doesn't create or fix anything twice (Day 61, SD-09).
7. **Kafka consumer identity:** the broker authenticates clients with SASL (SCRAM, Kerberos or OAuth) or mutual TLS, and authorises with ACLs per principal on topics and consumer groups (on Azure Event Hubs: Entra ID with RBAC roles, lab A3).
8. **Ordering broken despite the same key:** ordering holds only within a partition and per producer. It breaks if the producer retries without idempotence (`enable.idempotence`), if the partition count changed (the key now maps elsewhere), if events came from different producers or topics, or if the consumer processes in parallel threads.
9. **HMAC on top of TLS:** TLS protects the connection in transit; an HMAC proves *this message* came from the partner and wasn't altered, even after it leaves the TLS session (stored, queued, forwarded), and with a timestamp or nonce it blocks replays.
10. **`count++` on a volatile int:** `volatile` gives visibility, not atomicity, so increments are lost (use `AtomicInteger` or a lock); and `main` prints before the threads finish (call `join()` first).
11. **Kafka event sent, then the DB commit fails:** downstream believes a debit that never happened. Fix with the **transactional outbox**: write the event to an outbox table in the same DB transaction, and a relay (or CDC such as Debezium) publishes it after commit.
12. **Static HashMap rewritten every second while 200 threads read:** `HashMap` isn't thread-safe; readers can see half-updated or inconsistent data. Build a new immutable map and swap the reference atomically (`volatile` or `AtomicReference`), or use `ConcurrentHashMap` for per-key updates.

Java isn't taught in this course; questions 10–12 are here so you aren't surprised if a bank's DE loop includes a backend round.

### 15.23 Ten AI system design questions

**The post** (Naresh Edagotti; it sells an interview kit, left out): an interviewer said only "design an AI system for me" and probed where documents live, how retrieval works, latency, what happens if the model provider goes down, and how to evaluate after deployment. The ten questions are mapped in the [question log](../interview-question-log.md#question-lists-from-interview-reports-december-2026); the course answers them across Weeks 16–18 and 22. Two that are easy to miss: **provider outage** (a gateway with fallback models and timeouts, Day 150; cached answers for common questions; degrade to retrieval-only results with a clear message) and **caching** (three layers: exact-match response cache, semantic cache keyed by query embedding with a similarity threshold, and provider prompt caching for the stable prompt prefix, Day 152; invalidate when documents change). Practise by drawing the whole path from query to answer in **SD-17** and **SD-25**.

### 15.24 LangChain vs LangGraph vs LangSmith

**The post** (Eshwar Srinivasan, from interviewing candidates): LangChain builds LLM applications (models, prompts, tools, data sources); LangGraph orchestrates stateful, multi-step agents with branching, cycles and human-in-the-loop; LangSmith traces, debugs, evaluates and monitors them. That's accurate. On Databricks the same three jobs are your agent code (often LangGraph, Day 130), **Agent Framework** for packaging and serving (Day 129), and **MLflow tracing and evaluation** in place of LangSmith (Days 117, 121). Interview tip: say which layer a tool sits in, then why you'd pick it.

### 15.25 Agent Bricks with Unity Gateway

**The post** (a data engineer; it links to a write-up): in a demo, an agent answers in seconds; in production the questions are whose data it used, which model and tools it called, what it cost, and whether you can trace it. Agent Bricks builds the agents (Knowledge Assistant with citations, Information Extraction into Delta tables, a Supervisor Agent that routes to specialists); the gateway governs them (budgets, guardrails, rate limits, MCP tool governance, tracing). The post calls it "Unity AI Gateway"; the course uses the current name **Unity Gateway** (formerly AI Gateway, [§1](#1-databricks-product-names-in-2026)). Its seven-step approach is a good checklist for Project 3 and Day 150: ground in governed data, validate extracted structure, compose specialists behind a supervisor, route every model call through the gateway, govern tools and budgets, trace and evaluate with MLflow, and review traces, citations and cost before calling it production-ready. Same theme as [RQ-017](../interview-question-log.md#rq-017--your-agent-is-in-production-what-happens-when-a-tool-call-fails).

### 15.26 "Ontology wars": model first or let it emerge?

**The post** (author cut off): Palantir, Collibra, Snowflake Semantic Views, NVIDIA's Auto Ontology and Databricks Unity Ontology all sell "ontology", with very different bets. **Model first** means clean, governed models built up front (good governance, slow to change); **let it emerge** means inferring the context layer from databases, queries and usage (agile, but governance can be sidelined). The author's view: they have to meet. Assume there aren't enough data owners, so AI drafts the context layer and a steward approves it; data changes fast, so changes must be detected; business units carry data debt, so score them; and consumption is many-shaped (reports, feeds, agents), so use open specs and tool-agnostic design with central governance and federated ownership.

This adds a framework to [15.8](#158-from-tables-to-ontology-and-databricks-bet-on-the-context-layer) and [15.16](#1516-ontology-or-context-layer-whats-actually-new): in an interview, "how much do you model up front, and where does that meaning live so every agent can reuse it?" is the question to answer. The course's answer: model the core KPIs and entities first (metric views, Day 81), let AI draft comments and tags for the rest, and require an owner's approval before agents use them.

### 15.27 Database fundamentals worth knowing

**The post** (Phuong Le, VictoriaMetrics): fundamentals matter more in the AI era, because you can't instruct AI or judge its trade-offs without them. Using databases as the example: storage (pages, heap files, row vs columnar, compression, encoding), storage engines (B-tree, LSM tree, memtable, SSTable, compaction), indexes (clustered, secondary, covering, inverted, bloom filter), durability (WAL, fsync, checkpoints, crash recovery), memory (buffer pool, page cache, mmap, eviction), transactions (ACID, isolation levels, MVCC, snapshot isolation, write skew, deadlock), queries (planner, cost-based optimiser, cardinality estimation, predicate pushdown, vectorised execution), joins (nested loop, hash, merge), distribution (replication, sharding, partitioning, quorum, consensus, leader election), consistency (linearisability, eventual consistency, replication lag, CAP) and performance (write, read and space amplification, throughput, tail latency).

Most of these already appear in the course with a lakehouse twist: columnar storage and encoding (Day 12), Delta's log as a WAL plus checkpoints and optimistic concurrency (Day 29), predicate pushdown and joins (Days 17, 20), write amplification ([15.1](#151-copy-on-write-vs-merge-on-read-why-a-small-merge-rewrites-so-much)), bloom-style and inverted indexes ([15.10](#1510-search-optimization-text-lookups-without-elasticsearch)). For the rest (B-trees vs LSM trees, MVCC, replication and consensus), the reading list in [14.10](#1410-a-reading-list-the-systems-behind-your-tools) covers them.

### 15.28 A pyramid of AI certifications

**The post** (an infographic by Prasad Rao) ranks AI certifications from free badges up to expert level and says AWS ML Specialty, AI-900, AI-102 and DP-100 were retired in 2026. **Checked against the vendors' announcements:** AWS's last date for the Machine Learning – Specialty exam was 31 March 2026, and it added a Generative AI Developer – Professional ([AWS](https://aws.amazon.com/blogs/training-and-certification/big-news-aws-expands-ai-certification-portfolio-and-updates-security-certification)). Microsoft retired DP-100 (1 June 2026) and AI-900 and AI-102 (30 June 2026), replaced by AI-901, AI-103 (AI App and Agent Developer) and AI-300 (MLOps), alongside the AB-100, AB-730 and AB-731 business and architect exams ([summary of Microsoft's changes](https://vladtalkstech.com/microsoft-learning-and-credential-news/microsoft-certification-retirements-2026/)). Exam codes and beta labels move quickly, so check each vendor's page before booking. The graphic also has small errors: the NVIDIA Gen AI LLMs Professional (NCP-GENL) shows an Associate badge, and a Google ML Engineer badge appears twice.

**For this course:** the certifications that match the target roles are Databricks' own (Data Engineer Associate on Day 97, then Professional, and the Generative AI Engineer Associate), plus one cloud credential if a JD asks for it (for Azure jobs, the new AI-103). The pyramid's "start at the base, move up when your job needs it" is the right rule; a certification supports a portfolio, it doesn't replace one.

### 15.29 A recruiter on the 2026 data engineering market

**The post** (a data engineering recruiter; name cut off): tooling mattered less than expected: they placed engineers with no GCP experience into GCP teams and Databricks engineers into Snowflake shops, and companies that hire for engineering ability fill roles faster. Briefs split into two camps: data engineering moving toward **platform engineering** (owning infrastructure and tooling for others) and toward **product engineering** (owning the full lifecycle, building data products for external customers). For 2027 they expect more AI-adoption work to land on data engineers (making data reliable, accessible and meaningful enough for AI), more systems that directly power products (where a broken pipeline hits a customer, not a dashboard), and seniority judged more on architectural judgement, handling ambiguity, trade-offs and translating business problems.

This matches the market signals in [§10](#10-market-signals-and-your-portfolio) and JD-05. For interviews, describe your projects in **transferable** terms (incremental loads, idempotency, data quality, cost) rather than tool names, and have one story about a pipeline whose failure would hurt a customer, and how you designed for that.
