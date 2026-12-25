# 🧭 Job-description coverage map

Every job description (JD) you share is checked against the course: which skills it asks for, where the course teaches each one, and what had to be added. Over time this becomes a **heat map of what the market asks for**, and the course follows it.

[← Curriculum home](../README.md) · [Syllabus](../SYLLABUS.md) · [Field notes](field-notes.md) · [Real interview question log](../interview-question-log.md)

**Status key:** ✅ covered · ➕ added to the course because of a JD · 🟡 covered at concept level only · ⛔ out of scope (with the reason)

---

## How a new JD is processed

1. **Log it** in the [JD log](#jd-log) with an ID (`JD-NN`), date, company, role, seniority and location.
2. **Split it into skills** and map each to a week/day. Use the existing rows of the [skill heat map](#skill-heat-map) where the skill is already there, and add a JD ID to its *Asked by* column.
3. **Decide each gap:** add it to an existing day (preferred), add a hands-on or SD nuance, or mark ⛔ with a reason. The 26-week shape only changes if several JDs ask for the same missing area.
4. **Add the questions it implies** to [likely interview questions](#likely-interview-questions-from-these-jds), with model answers.
5. Update the SYLLABUS row, the 📚 line, and this page; rebuild the site.

---

## Skill heat map

The more JDs ask for a skill, the more practice it deserves. *Asked by* also counts the five job posts summarised in [field notes §10](field-notes.md#10-market-signals-and-your-portfolio) as `M` (market posts, December 2026).

| Skill area | Asked by | Where the course covers it | Status |
|---|---|---|---|
| Spark, PySpark, Spark SQL, performance tuning | JD-01, JD-03, JD-04, JD-05, M | Weeks 1–4 | ✅ |
| Delta Lake, Auto Loader, CDC | JD-01, JD-04, JD-05, M | Weeks 5–6, AUTO CDC in Week 8 | ✅ |
| Medallion architecture, Lakeflow Spark Declarative Pipelines (formerly DLT) | JD-01, JD-04, JD-05 | Day 6, Week 8, Project 1 | ✅ |
| Lakehouse architecture and system design | JD-01, M | Weekly SD case studies, Weeks 14, 23, 26 | ✅ |
| Unity Catalog, governance | JD-01, JD-05, M | Week 11, labs A2 and A6 | ✅ |
| Performance tuning and troubleshooting (incl. Spark UI debugging) | JD-01, JD-05, M | Weeks 3–4, lab A1 (the Spark UI is only on classic compute, so practise it in the Azure lab), RQ-010 | ✅ |
| MLflow, LLMs, RAG, Databricks AI Search (formerly Vector Search) | JD-01, M | Weeks 15–18, 22, Project 4 | ✅ |
| Columnar file formats (Parquet vs CSV) | post | Day 12, [field notes §12.1](field-notes.md#121-why-parquet-beats-csv-with-real-numbers) | ➕ numbers and a lab step added |
| Legacy warehouse migration (Oracle, PL/SQL, stored procedures → Databricks) | JD-03 | SD-26, **Day 180 migration lab** | ➕ |
| AI-assisted code conversion (Lakebridge, Genie Code agentic converter, Claude Code, Codex) | JD-03 | Day 180, Day 102 | ➕ |
| Data quality and source-to-target reconciliation | JD-03, post | Day 6, Day 61, SD-09, Day 180, Week 21 | ➕ reconciliation levels added |
| Oracle / PostgreSQL as sources | JD-03 | Day 74 (Lakehouse Federation), Day 180 | ➕ |
| Informatica / Pentaho ETL | JD-03 | SD-26 (mapping inventory and conversion waves) | 🟡 concepts only: the tools themselves aren't available to practise |
| Power BI / Qlik | JD-03 | Week 12, SD-12 (Power BI) | 🟡 Qlik ⛔: same ideas as Power BI, no extra lesson |
| Cloudera / Snowflake / EMR / Glue / Dataproc / Fabric / BigQuery / Synapse | JD-03, JD-04, JD-05, M | [Platform map](field-notes.md#9-the-architecture-landscape), SD-26 (Hadoop exit) | 🟡 Databricks is the deep platform; others at "same layer, different name" level |
| Airflow orchestration (incl. Airflow + Snowflake) | post, M | **Day 65** (Airflow basics + triggering Databricks) | ➕ |
| Metadata-driven, reusable, cloud-agnostic pipelines | JD-04 | **Day 65** (control table + for-each task), Day 66 (bundles) | ➕ |
| Moving PySpark workloads between platforms | JD-04 | Day 180, SD-26, [platform map](field-notes.md#9-the-architecture-landscape), [Databricks → Fabric](field-notes.md#1312-from-databricks-to-microsoft-fabric) | ➕ portability rules in Q12 |
| CI/CD, automated testing, production deployments | JD-04, JD-05, M | Week 10, labs A4–A5 | ✅ |
| Terraform (infrastructure as code) next to Declarative Automation Bundles | JD-05, M | **Day 66** (what Terraform owns vs what bundles own), Q13 | ➕ concept + a small example; hands-on Terraform stays optional |
| Data modelling, data quality, lineage | JD-03, JD-04, JD-05 | Week 12, Day 6, Week 8, Day 73 | ✅ |
| Leading teams and owning client delivery | JD-04 | Day 96, Day 181 (STAR stories), Day 95 (design docs) | 🟡 behavioural practice only |
| Client-facing consulting: architecture trade-offs, stakeholder management (Forward Deployed Engineer roles) | JD-05 | Day 95 (design docs), Day 96, every SD case study's trade-off table, [AI FDE course](../../ai-fde-forward-deployed-engineer-agentic-ai-architect/COURSE-PLAN.md) | 🟡 practised through design docs and mock client conversations |
| Kafka / Event Hubs | JD-04, JD-05, M | Weeks 6–7, 13, lab A3 | ✅ (Kafka internals optional) |
| Trusted data for AI agents (quality, lineage, business context) | post | Day 128, SD-19, Week 21 | ➕ |
| Cloud AI platforms (Bedrock, Vertex AI) | JD-03 | [Platform map](field-notes.md#9-the-architecture-landscape), Day 100 | 🟡 |
| Continued pre-training (CPT), post-training (SFT, preference tuning), LoRA / QLoRA | JD-02 | Day 155 (decision), **new Week 24** (Days 162–166, hands-on on small models) | ➕ |
| Multimodal LLM architectures | JD-02 | **Day 167** (architecture, CLIP hands-on), Day 158 (documents) | ➕ |
| Model evaluation (benchmarks, regression after training) | JD-02 | Day 120, **Day 167** | ➕ model vs application evaluation |
| Training-data pipelines (dedup, PII, decontamination, versioning) | JD-02 | **Day 163, SD-24** | ➕ |
| Explaining architecture, trade-offs and failures clearly | post, JD-01 | Every Day 7 mock, Day 96, **Days 177 and 181** | ➕ JD-driven prep worksheet |

---

## JD log

### JD-01 · Zeldan Tech, Senior Databricks Trainer
- **Shared:** 20 Dec 2026 · 8+ years · remote · freelance / part-time, 1–2 hours a day (IST morning or evening)
- **The role:** 1-on-1 advanced training, hands-on, on real enterprise use cases.
- **Skills:** Databricks, Apache Spark, PySpark, Spark SQL · Delta Lake, Auto Loader, CDC · medallion architecture and DLT · lakehouse architecture and system design · Unity Catalog, tuning and troubleshooting · MLflow, Mosaic AI, LLMs, RAG, Vector Search.
- **Verdict:** every skill is already in the course (✅). The list is close to a summary of Weeks 1–24, which is a good sign the syllabus matches what Databricks roles ask for.
- **Name check:** "Mosaic AI" and "Vector Search" are older brand names. Databricks now says **Databricks AI Search** (formerly Mosaic AI Vector Search), **Model Serving** (formerly Mosaic AI Model Serving), **Databricks Model Training** (formerly Mosaic AI Model Training) and **Unity Gateway** (formerly Mosaic AI Gateway), per the official [product name changes](https://docs.databricks.com/aws/en/resources/product-name-changes) page. Answer with the new name and mention the old one.
- **What a trainer role adds:** you must *explain* each topic simply and debug a learner's mistakes live. The course's Day 7 "explain it in 2 minutes" and "defend it" habits are the practice for that.

### JD-02 · Multimodal LLMs, CPT, post-training and evaluation (company not named)
- **Shared:** 20 Dec 2026 · "seasoned professional"
- **Skills:** multimodal LLM architectures · continued pre-training (CPT) · post-training · evaluation.
- **Verdict:** this is a **model-building** role (research / ML engineering) rather than an AI *application* role. You chose to cover it with a full **new Week 24: Model training** (the course is now 27 weeks / 189 days). Hands-on training runs on small open models in free GPU notebooks (Kaggle or Colab), so the Azure budget is untouched; the training-data pipeline, the data engineer's part, runs on Free Edition and is SD-24.

### JD-03 · Rplus Analytics, data engineers for legacy platform modernisation
- **Shared:** 20 Dec 2026 · UK, hybrid (client sites) · 5–15 years DE · active SC clearance
- **The role:** move data from legacy (government) warehouses to modern platforms; **convert SQL, PL/SQL and stored procedures into modern, tested code using AI tools**; run **data quality and reconciliation checks** so migrated data can be trusted.
- **Skills:** one big-data platform (Cloudera, Databricks, Snowflake, AWS EMR or Microsoft Fabric) · one ETL tool (Pentaho or Informatica BDM) · strong SQL on Oracle and PostgreSQL, stored procedures · a reporting tool (Power BI, Qlik Sense or QlikView) · AI for data engineering (Amazon Bedrock, Google Vertex AI, OpenAI Codex or Claude Code).
- **Verdict:** the biggest gap was **migration as a skill**: converting procedural code and *proving* the result is right. Added as a Day 180 lab next to SD-26, plus reconciliation levels in Day 61.

### JD-04 · Lead Data Engineering, Product Engineering & Delivery (recruiter post, company not named)
- **Shared:** 23 Dec 2026 · 10+ years · lead role
- **The role:** build ETL/ELT pipelines and lakehouse solutions; create **reusable, metadata-driven, cloud-agnostic pipelines**; **migrate PySpark workloads across data platforms**; lead engineering teams and own client delivery.
- **Must have:** Python, PySpark, Spark, SQL and performance tuning · two or more of Azure Databricks, Microsoft Fabric, AWS Glue / EMR, GCP Dataproc / Dataflow · lakehouse and medallion architecture · Delta Lake, data modelling, data quality and lineage · CI/CD, automated testing and production deployments.
- **Good to have:** Snowflake, BigQuery, Synapse, Kafka, CDC.
- **Verdict:** the technical core is Weeks 1–12. Two gaps closed: **metadata-driven pipelines** (added to Day 65) and **portability across platforms** (Q12 below, Day 180). Leadership and client delivery are practised through STAR stories and design docs; they can't be taught by labs.

### JD-05 · Suvinix Tech, Forward Deployed Engineer (recruiter post)
- **Shared:** 25 Dec 2026 · 9+ years · Pan India · 5 positions, immediate joiners preferred
- **Must have:** Spark and PySpark internals, tuning, skew / shuffle / partitioning, **Spark UI debugging** · Databricks and Delta: medallion, Unity Catalog, Lakeflow Jobs (Databricks mandatory at L5; Iceberg / Hudi / Snowflake / BigQuery accepted at L4) · strong SQL: window functions, SCD Type 1 and 2 · batch and streaming pipelines, governance, security, lineage · Azure / AWS / GCP, Kafka / Event Hubs, CI/CD, **Terraform** / bundles · **client-facing consulting**: architecture design, trade-offs, stakeholder management.
- **Verdict:** in data-engineering terms this "FDE" is a senior Databricks consultant; it has no agent or LLM skills, unlike the [AI FDE course](../../ai-fde-forward-deployed-engineer-agentic-ai-architect/COURSE-PLAN.md). The technical core is Weeks 1–12. Two gaps: **Spark UI debugging** (Free Edition has no Spark UI, so lab A1 on classic compute is where you practise it) and **Terraform**, now in Day 66 (Q13). Consulting skill is practised by explaining every SD case study's trade-off table out loud, as if to a client.

---

## Changes made to the course from these JDs

| Where | Change |
|---|---|
| [SYLLABUS](../SYLLABUS.md) Day 12 | Row vs columnar storage; measure CSV vs Parquet size and read time |
| Day 61 | Reconciliation in levels: counts → aggregates → row hashes |
| Day 65 | Airflow basics (DAG, operator, sensor, XCom) and triggering a Databricks job from Airflow |
| Day 74 | Federate a PostgreSQL source with Lakehouse Federation |
| Day 96 | Fill the JD-driven prep worksheet for one real JD |
| Day 120 | Model evaluation (benchmarks, perplexity) vs application evaluation |
| Day 128 | Trusted data for agents: quality, lineage, business context |
| Day 155 | Decision framework only; the hands-on moved to Week 24 |
| Day 158 | Parse-then-text vs sending page images to a vision model |
| **New Week 24 (Days 162–168)** | Model training: training stack and compute, training-data pipeline, CPT, SFT with LoRA/QLoRA, DPO and serving a tuned model, multimodal architectures and model evaluation, review + mock. New **SD-24**: training-data pipeline for a domain LLM. Weeks 24–26 became 25–27 and Days 162–182 became 169–189 |
| Day 177, 181 | JD-driven prep: one project example per JD skill |
| Day 180 | **New migration lab:** convert a PL/SQL-style stored procedure to Spark SQL / PySpark with an AI assistant, then reconcile. The Data Engineer Associate refresh it replaced is already Day 97 |
| SD-26 | Adds Oracle PL/SQL, Lakebridge (analyzer, converters, reconciler) and the Genie Code agentic converter |
| [Field notes §12](field-notes.md#12-from-jds-and-posts-december-2026-batch-2) | Parquet vs CSV with real numbers, HDFS → cloud, trusted data for agents, JD-driven prep, Airflow + Snowflake |
| Day 65 (JD-04) | Metadata-driven pipelines: a control table drives a for-each task |
| Day 95 | Write a one-page design doc (Senior → Staff skill) |
| Day 66 (JD-05) | Terraform vs Declarative Automation Bundles: Terraform for workspaces, catalogs, permissions and storage; bundles for jobs, pipelines and code |

---

## JD-driven interview prep worksheet

From a post you shared: *prepare to show you can do the job, not just pass the interview.* For each JD you apply to, fill this in before the first call (copy the table into your notes):

| JD skill | My example (project, day or lab) | Architecture / data flow in 2 sentences | Trade-off I chose and why | Failure I handled | Follow-up I must survive |
|---|---|---|---|---|---|
| e.g. Auto Loader | Project 1 Bronze (Day 58) | 9 CSV feeds land in a volume; Auto Loader ingests with file metadata into Bronze Delta | Directory listing over file events: small volume, no extra setup | Schema change mid-stream → rescued data column | "What if the same file lands twice?" |

Rules: every technical claim on your CV must survive two follow-up questions; if a row is empty, that skill is your next weekend's practice.

---

## Likely interview questions from these JDs

How to use: answer aloud first, then open the model answer.

**🟢 Q1. Why is Parquet so much faster than CSV for analytics?** *(post, Day 12)*
<details markdown="1"><summary>Model answer</summary>

CSV stores data row by row as text, so reading one column still means reading and parsing every byte of every row. Parquet stores each column separately (in row groups), with types, compression and min/max statistics. A query reads only the columns it needs and can skip row groups whose statistics rule them out. Similar values sit together, so they compress well.

Measured on 1,000,000 synthetic sales rows × 11 columns (pandas 3.1, pyarrow 26): CSV **62.8 MB**, Parquet (snappy) **17.7 MB**; summing one column took ~0.07 s from CSV and ~0.007 s from Parquet on a small Linux VM (timings vary by machine; the ~10× gap is the point). For a few MB, CSV is fine. Delta adds a transaction log on top of Parquet. See [field notes §12.1](field-notes.md#121-why-parquet-beats-csv-with-real-numbers).
</details>

**🟡 Q2. You have 400 Oracle PL/SQL stored procedures. How do you move them to Databricks?** *(JD-03, Day 180, SD-26)*
<details markdown="1"><summary>Model answer</summary>

1. **Inventory and assess:** profile the estate (Lakebridge Analyzer) to count procedures, complexity, dependencies and dialect features; group into waves, easiest and most valuable first.
2. **Convert:** use a converter (Lakebridge transpilers, or the Genie Code agentic converter, which targets Databricks SQL or notebooks) or an AI coding assistant, then have engineers review. The real work is turning **row-by-row logic** (cursors, loops, per-row `UPDATE`) into **set-based** SQL: joins, window functions, `MERGE`.
3. **Map semantics:** sequences → identity columns; exceptions → explicit checks that fail the task; temp tables → temp views or staging Delta tables; `COMMIT` points → one idempotent Delta write per step; Oracle `DATE` has a time part, empty string is `NULL` in Oracle.
4. **Test:** unit tests on small fixtures, then **reconcile** each converted output against the legacy output on the same input (Q3).
5. **Parallel run** for several cycles, then cut over and decommission.

Why not "just let the AI convert it"? Generated code is plausible but misses business rules and edge cases (NULLs, time zones, rounding); reconciliation is what makes it trustworthy.
</details>

**🔴 Q3. How do you prove migrated data matches the source?** *(JD-03, Days 61 and 180)*
<details markdown="1"><summary>Model answer</summary>

Check in levels, cheapest first, and stop at the first level that fails:

| Level | Check | Catches |
|---|---|---|
| 1. Schema | Column names, types, nullability, precision | Truncated decimals, wrong types |
| 2. Counts | Row counts per partition (e.g. per business date) | Missing or duplicated loads |
| 3. Aggregates | SUM/MIN/MAX of money and dates, NULL counts, distinct keys per partition | Wrong filters, rounding, time zone shifts |
| 4. Rows | Hash of normalised columns per key; full outer join source vs target → *missing*, *extra*, *mismatched* | Single-row logic bugs |

Normalise before hashing (trim, same time zone, same decimal scale, NULL → a marker), agree tolerances for floats up front, and store each run's results in a table so mismatches trend to zero over the parallel run. Lakebridge's reconciler compares schema, row counts and data values and writes a dashboard.
</details>

**🟡 Q4. CPT vs fine-tuning (SFT) vs preference tuning vs RAG: when would you use each?** *(JD-02, Days 155 and 162–166)*
<details markdown="1"><summary>Model answer</summary>

| Method | What it changes | Data needed | Use when |
|---|---|---|---|
| Prompting / RAG | Nothing in the model; adds context at request time | Documents | Knowledge changes often or must be cited and permission-filtered |
| Continued pre-training (CPT) | Model's knowledge of a domain's language | Large unlabelled domain text (often billions of tokens) | The domain's vocabulary is far from general text (legal, medical, a low-resource language) |
| Supervised fine-tuning (SFT) | Behaviour: format, style, task skill | Thousands of prompt → ideal answer pairs | Consistent output format or a narrow task; cheaper model doing an expensive model's job |
| Preference tuning (RLHF, DPO) | Which of two answers the model prefers | Pairs of chosen vs rejected answers | Tone, helpfulness, safety after SFT |

Order in practice: prompt → RAG → SFT (often with **LoRA**, which trains small adapter matrices instead of all weights) → CPT only when the others fail. Risks of training: catastrophic forgetting (general skills drop), cost, and a model that must be retrained when facts change.
</details>

**🟡 Q5. How does a multimodal LLM "see" an image?** *(JD-02, Day 167)*
<details markdown="1"><summary>Model answer</summary>

A common design has three parts: a **vision encoder** (usually a Vision Transformer, often trained CLIP-style to put images and their captions close together in one embedding space) turns image patches into vectors; a **projector** maps those vectors into the LLM's token-embedding space; the **LLM** then reads them like extra tokens next to the text. Training usually first aligns the projector on image-caption pairs, then instruction-tunes on image + question → answer data. Trade-offs: each image costs hundreds or more tokens (latency and cost), small text in images needs high resolution, and for documents a parse-then-text pipeline (`ai_parse_document`, OCR) is often cheaper and easier to evaluate than sending page images.
</details>

**🔴 Q6. After continued pre-training on your domain, how do you know the model got better and not worse?** *(JD-02, Days 164 and 167)*
<details markdown="1"><summary>Model answer</summary>

Measure three things against the base model: (1) **domain fit:** perplexity on held-out domain text should drop; (2) **task quality:** your own eval set of real tasks, scored by exact match, rubric-based LLM judges or human review, should improve; (3) **regression:** general benchmarks and safety tests should not fall much (catastrophic forgetting). Keep eval data out of training data (contamination), fix decoding settings, and compare at the same cost. Application-level evals (Week 18) still decide whether the product improved.
</details>

**🟡 Q7. Airflow or Lakeflow Jobs for Databricks pipelines?** *(post, Day 65)*
<details markdown="1"><summary>Model answer</summary>

If everything runs on Databricks, **Lakeflow Jobs** is simpler: no extra servers, native task values, retries, file-arrival and table-update triggers, lineage and cost in system tables. Choose **Airflow** when the company already runs it and the DAG spans many systems (Snowflake, APIs, SFTP, dbt, Databricks). Then Airflow triggers Databricks with the Databricks provider (`DatabricksRunNowOperator` for an existing job, or `DatabricksWorkflowTaskGroup` to define a Databricks job from the DAG), while Databricks does the heavy compute. Avoid splitting retry logic across both tools.
</details>

**🟡 Q8. Why did teams move from HDFS and self-managed Spark to cloud storage and Databricks?** *(post, Day 1, SD-26)*
<details markdown="1"><summary>Model answer</summary>

HDFS tied storage to compute: to store more you bought more nodes, the NameNode was a scaling and availability risk, and upgrades and tuning took a platform team. Object storage (S3, ADLS, GCS) **separates storage from compute**: storage is cheap and durable, and compute can be started per job and scaled to zero. Managed Spark (Databricks) removes cluster operations. What you lose: data locality (reads go over the network) and, on object stores, the atomic directory rename that old Hadoop jobs relied on for commits. That's one reason table formats like Delta exist: the transaction log gives atomic commits on object storage.
</details>

**🧩 Q9. An agent answering "what was revenue last quarter?" gives a confident wrong number. The SQL it wrote ran fine. What do you check?** *(post, Day 128, SD-19)*
<details markdown="1"><summary>Model answer</summary>

The data, before the model: (1) was the gold table fresh and complete for that quarter (freshness and completeness checks)? (2) did the agent use the governed metric definition (a metric view) or invent its own revenue formula from raw columns (gross vs net, refunds, currency)? (3) did table and column comments tell it which table is the source of truth? (4) lineage: did an upstream change break the table? Prevention: expose curated tools or metric views instead of raw tables, put quality status in the tool's response, and add this question to the agent's eval set. Bad data used to break a dashboard that a person would question; an agent acts on it.
</details>

**🔴 Q10. Prepare 1 TB of domain text for continued pre-training. What does your pipeline do?** *(JD-02, Day 163, SD-24)*
<details markdown="1"><summary>Model answer</summary>

It's a data engineering pipeline with an unusual target:
1. **Ingest with provenance:** record source, licence and crawl date per document in Bronze; drop sources you can't legally train on.
2. **Extract and normalise:** text from HTML/PDF, Unicode normalisation, language ID.
3. **Deduplicate:** exact (hash of normalised text), then near-duplicates (MinHash + locality-sensitive hashing over shingles). Duplicates waste compute and make models memorise.
4. **Filter quality:** length, symbol and repetition ratios, boilerplate, optionally a small quality classifier.
5. **Scrub PII** (emails, phone numbers, IDs such as Aadhaar or PAN) and toxic content.
6. **Decontaminate:** remove documents that overlap the eval sets (n-gram overlap), or your evaluation results will be inflated.
7. **Tokenise, count and pack** into fixed-length sequences; plan the **mixture** (e.g. domain text plus replayed general text to limit forgetting).
8. **Version it:** each training run points at a Delta table version, so the run can be reproduced and a bad source can be traced and removed later.

Metrics to report per step: documents and tokens in/out, so you can explain where the 1 TB went.
</details>

**🔴 Q11. Design a metadata-driven ingestion framework for 200 source tables.** *(JD-04, Day 65)*
<details markdown="1"><summary>Model answer</summary>

Instead of 200 notebooks, one **control table** holds a row per source: connection or path, format, load type (full / incremental / CDC), watermark column, primary key, target table, schedule group, quality rules and an `enabled` flag. A job reads the control table and fans out with a **for-each task** that runs one parameterised notebook (or one pipeline flow) per row; each run writes its outcome, row counts and new watermark to an **audit table**. Adding a source becomes an insert into the control table plus a review, not new code.

Design points interviewers probe: idempotency (MERGE on the key or replace the slice, so a retry is safe); per-source failure isolation (one bad source doesn't fail the other 199; alert and retry it alone); concurrency limits so sources don't overload a shared database; schema drift handling (rescued data column, alert on new columns); the control table itself in Git and promoted through environments (bundles); and secrets referenced by name, never stored in the table. Trade-off: generic code is harder to debug for one odd source, so allow per-source overrides rather than forking the framework.
</details>

**🟡 Q12. You must move PySpark jobs from Databricks to AWS Glue or Fabric (or back). What makes code portable?** *(JD-04, Day 180)*
<details markdown="1"><summary>Model answer</summary>

Keep business logic in **plain PySpark functions** (DataFrame in, DataFrame out) with unit tests, and push platform specifics to thin edges: reading and writing tables, secrets (`dbutils.secrets` vs AWS Secrets Manager vs Key Vault), widgets/parameters, file paths and catalog names (three-level Unity Catalog names vs Glue Data Catalog vs OneLake). Put those behind a small config or adapter layer. Avoid platform-only APIs in the core (Databricks `dbutils`, Glue `DynamicFrame`, Fabric `mssparkutils`), and check engine differences: Spark version and ANSI mode, Delta vs Iceberg support, Photon-only behaviour, and features like Auto Loader or AUTO CDC that have no direct equivalent (you rewrite those as plain Structured Streaming or MERGE). Then prove the move like any migration: run old and new side by side on the same input and reconcile the outputs (Q3).
</details>

**🟡 Q13. Terraform or Declarative Automation Bundles: which manages what?** *(JD-05, Day 66)*
<details markdown="1"><summary>Model answer</summary>

They work at different layers and most teams use both. **Terraform** (the Databricks and cloud providers) owns long-lived *infrastructure*: workspaces, networking, storage accounts, Unity Catalog metastores, catalogs, external locations, groups and grants, cluster policies. It is changed rarely, by a platform team, with a reviewed plan. **Declarative Automation Bundles** (formerly Asset Bundles) own the *project*: jobs, Lakeflow pipelines, notebooks and Python code, with dev / staging / prod targets, deployed by the data team from CI on every merge (`databricks bundle deploy -t prod`). Splitting them keeps a pipeline change from needing infrastructure rights, and an infrastructure change from redeploying every job. Bundles were built on the Databricks Terraform provider (a direct deployment engine is replacing it), so the plan-and-apply model will feel familiar. Interview follow-ups: where state lives (remote backend for Terraform; the bundle keeps its own deployment state in the workspace), how secrets get in (a secret scope or key vault created by Terraform, referenced by the bundle), and what happens if someone edits a job in the UI (the next deploy overwrites it: that drift is the reason to deploy only from CI).
</details>
