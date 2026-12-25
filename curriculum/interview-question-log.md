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
| RQ-013 | Process a 500 MB CSV every morning with PySpark (dedupe, validate, load by 9 AM) | ₹32 LPA DE interview (LinkedIn post) | Engine choice / judgement | 🧩 | [25](SYLLABUS.md#week-4--performance-tuning-and-data-layout) |
| RQ-014 | Top 3 customers by monthly transaction value | HSBC DE, 4 yrs, round 1 (LinkedIn post) | Window functions | 🟡 | [W2](SYLLABUS.md#week-2--spark-sql-semi-structured-data-and-tricky-types) · Day 8 |
| RQ-015 | Why can increasing Spark partitions sometimes make a job slower? | HSBC DE follow-up (LinkedIn post) | Partition sizing | 🧩 | [W3](SYLLABUS.md#week-3--spark-internals-how-your-code-actually-runs) · Day 16 |
| RQ-016 | A chat reaches message 200 and every reply gets slower and costlier: how do you manage conversation history? | HCLTech GenAI Engineer (LinkedIn post) | Context management / LLM cost | 🟡 | [W17](SYLLABUS.md#week-17--rag-applications) · Days 115, 135, 152 |
| RQ-017 | Your agent is in production: what happens when a tool call fails, how does it recover midway, how do you stop it looping, who finds out when it's wrong? | LinkedIn post on agent interview follow-ups | Production agents | 🔴 | [W19](SYLLABUS.md#week-19--agents-i) · Days 127, 128, 130, 137, 124 |
| RQ-018 | Visitors with at least one page impression on every day of the 7 days ending yesterday | LinkedIn post (question attributed to Airbnb) | Aggregation / duplicates trap | 🟡 | [W2](SYLLABUS.md#week-2--spark-sql-semi-structured-data-and-tricky-types) · Day 8 |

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
| **Tiger Analytics, Senior DE (Dec 2026 post):** duplicates in SQL · INNER/LEFT/FULL joins · ROW_NUMBER/RANK · NULLs · normalisation vs denormalisation · indexing · GROUP BY vs HAVING | Day 4, drills 1.1–1.4, 1.14–1.15, [W2](SYLLABUS.md#week-2--spark-sql-semi-structured-data-and-tricky-types), [W4](SYLLABUS.md#week-4--performance-tuning-and-data-layout) (indexing ↔ data skipping), [W12](SYLLABUS.md#week-12--data-modelling-and-serving) |
| **Tiger Analytics:** read and transform JSON in Python · top-K frequent elements | Day 9, Python track; top-K: `collections.Counter.most_common(k)` or a heap, then the same in SQL with a window |
| **Tiger Analytics:** design a large-scale ETL pipeline · late-arriving data · Spark partitioning · optimise Spark jobs · batch vs real-time · data quality and validation | [SD-01](system-design/SD-01-retail-pos-nightly-batch.md), [W3](SYLLABUS.md#week-3--spark-internals-how-your-code-actually-runs), [W4](SYLLABUS.md#week-4--performance-tuning-and-data-layout), [W6](SYLLABUS.md#week-6--incremental-ingestion-and-structured-streaming-basics), [W7](SYLLABUS.md#week-7--streaming-deep-dive), Day 6, drill 05 |
| **Tiger Analytics, hiring manager:** end-to-end project · hardest production issue · changing stakeholder needs · why us | Projects 1–2, [JD-driven prep worksheet](resources/jd-coverage-map.md#jd-driven-interview-prep-worksheet), [W14](SYLLABUS.md#week-14--data-engineering-interview-sprint) Day 96 |
| **18 Databricks questions (Dec 2026 post), Delta:** ACID on cloud storage · OPTIMIZE vs VACUUM · undo a bad write · schema enforcement vs evolution · slow MERGE · liquid clustering vs partitioning | Days 5, 29, 23, 33, 32, 30, 24 ([W4](SYLLABUS.md#week-4--performance-tuning-and-data-layout), [W5](SYLLABUS.md#week-5--delta-lake-deep-dive)); [slow MERGE field note](resources/field-notes.md#1310-the-45-minute-merge-that-changed-500-rows) |
| **18 Databricks questions, Spark:** what AQE changes at runtime · skew in a join · when caching makes a job slower · when a broadcast join fails · watermarks · how Auto Loader knows which files are new | Days 18, 22, 19, 17 ([W3](SYLLABUS.md#week-3--spark-internals-how-your-code-actually-runs), [W4](SYLLABUS.md#week-4--performance-tuning-and-data-layout)); [W7](SYLLABUS.md#week-7--streaming-deep-dive); Day 37 ([W6](SYLLABUS.md#week-6--incremental-ingestion-and-structured-streaming-basics)) |
| **18 Databricks questions, platform and jobs:** Unity Catalog vs Hive metastore · streaming table or materialized view · start a job when a file arrives · rerun only failed tasks · where to store a database password · job vs all-purpose compute | Day 71 ([W11](SYLLABUS.md#week-11--governance-and-security-unity-catalog)); [W8](SYLLABUS.md#week-8--lakeflow-declarative-pipelines-the-course-labs); Days 64–65 ([W10](SYLLABUS.md#week-10--orchestration-testing-and-cicd): file-arrival trigger, repair run); Day 75 + lab A4 (secret scopes / Key Vault); Day 25 |
| **Databricks Interview Q&A deck, 100 Qs (Dec 2026 post), platform and cost, Q1–10:** lakehouse vs lake vs warehouse · control vs compute plane · account / workspace / metastore · 2026 renames · which compute for which job · standard vs dedicated access · Photon · DBUs · bill jumped 40% | Day 1, Day 25, Day 73 (`system.billing`), [field note 1](resources/field-notes.md#1-databricks-product-names-in-2026), [W1](SYLLABUS.md#week-1--foundations-lakehouse-spark-and-delta-basics), [W4](SYLLABUS.md#week-4--performance-tuning-and-data-layout) |
| **Same deck, Spark and joins, Q11–20:** action → job → stages → tasks · laziness · narrow vs wide · repartition vs coalesce · reading the Spark UI · join strategies · AQE · a 60% hot key · spill · when to cache | Days 2, 15–19, 22 ([W3](SYLLABUS.md#week-3--spark-internals-how-your-code-actually-runs), [W4](SYLLABUS.md#week-4--performance-tuning-and-data-layout)); [stuck last task](resources/field-notes.md#134-a-learning-order-for-spark-and-the-stuck-last-task) |
| **Same deck, Delta and MERGE, Q21–42:** the table on disk · ACID on object storage · time travel and retention · UPDATE never edits Parquet · enforcement vs evolution · managed vs external · upsert that ignores late old records · "multiple source rows matched" · deletion vectors · slow MERGE · idempotent loads · small files · OPTIMIZE vs VACUUM · 0-hour VACUUM · FULL vs LITE · predictive optimization · ANALYZE · liquid clustering, keys, data skipping, when to still partition | Days 5, 12, 23, 24, 29, 30, 32, 33, 34 ([W4](SYLLABUS.md#week-4--performance-tuning-and-data-layout), [W5](SYLLABUS.md#week-5--delta-lake-deep-dive)); [slow MERGE](resources/field-notes.md#1310-the-45-minute-merge-that-changed-500-rows), [replaceWhere](resources/field-notes.md#135-replacewhere-reload-one-date-safely) |
| **Same deck, medallion and ingestion, Q43–53:** what each layer does and who reads it · why keep bronze · is medallion compulsory · reconcile counts per hop · right count, wrong revenue · Auto Loader, COPY INTO, evolution modes, listing vs file events, `_rescued_data` | Days 6, 13, 36, 37, 59, 61 ([W6](SYLLABUS.md#week-6--incremental-ingestion-and-structured-streaming-basics)); [reconciliation levels](resources/jd-coverage-map.md) |
| **Same deck, streaming and pipelines, Q54–69:** crash recovery · watermarks · triggers incl. real-time mode · output modes · upsert from a stream (the `dropDuplicates` trap) · deleting a checkpoint · Lakeflow pipelines, ST vs MV vs view, expectations, triggered vs continuous, when not to use one, an expectation suddenly drops 30% · CDC vs CDF · SCD1 vs SCD2 · AUTO CDC · fact-to-SCD2 join | Days 38, 39, 43, 47 ([W6](SYLLABUS.md#week-6--incremental-ingestion-and-structured-streaming-basics), [W7](SYLLABUS.md#week-7--streaming-deep-dive)); Days 50–53 ([W8](SYLLABUS.md#week-8--lakeflow-declarative-pipelines-the-course-labs)); Days 31, 33 |
| **Same deck, governance and jobs, Q70–80:** UC object model · SELECT but still denied · hide PII per team (masks, row filters, ABAC) · credential vs external location · lineage · what Jobs do beyond cron · repair run · Jobs or Airflow · bundles · a UI edit wiped by deploy · what to test before merge | Days 64–68 ([W10](SYLLABUS.md#week-10--orchestration-testing-and-cicd)); Days 71–73 ([W11](SYLLABUS.md#week-11--governance-and-security-unity-catalog)); [Airflow + Snowflake](resources/field-notes.md#125-airflow-and-snowflake) |
| **Same deck, coding, scenarios and rapid fire, Q81–100:** latest version per key (QUALIFY / `row_number`) · running total (ROWS vs RANGE) · `explode_outer` · 40 min → 3 h job · bad data in gold at 9 AM · concurrent-write conflicts · 5-minute files, hourly SLA · 40,000 tiny partitions · 500 Hive tables to UC · one-liners (shuffle partitions, clones, UDFs, generated columns, secrets, federation, UniForm, UNDROP) | Days 8, 9, 11, 27, 29, 33, 71, 74, 75; drills 1.1–1.4; [field note 14.2](resources/field-notes.md#142-a-100-question-databricks-interview-deck) |
| **HSBC Data Engineer, 4 yrs, 3 rounds (Dec 2026 post):** top 3 customers per month (RQ-014) · RANK vs DENSE_RANK vs ROW_NUMBER · SCD2 · repartition vs coalesce · ETL for millions of banking transactions · skewed joins · Delta ACID and time travel · incremental CDC with duplicates · your project end to end · a hard production issue · data quality in production · CTC and notice period | Days 8, 16, 22, 5, 29, 31, 36, 53; [SD-05](system-design/README.md#catalog) (bank SCD2 from CDC); [W14](SYLLABUS.md#week-14--data-engineering-interview-sprint) for the managerial round |
| **HSBC follow-ups:** a key with 80% of rows · the same CDC event processed twice · more partitions, slower job (RQ-015) · late records in SCD2 · slow MERGE on a big table · retries, backfills and recovery | Day 22; Days 30, 53 (sequence key + MERGE condition); Day 16; Days 31, 46; Day 30 + [slow MERGE](resources/field-notes.md#1310-the-45-minute-merge-that-changed-500-rows); Days 64–65 |
| **Data engineer interview, 15 Qs (Dec 2026 post; company not visible), Spark:** one of 200 partitions takes 35 min (find, confirm and fix skew) · 100 GB in, 2 GB out: control file count, repartition vs coalesce · 600 GB job in 4 h → 50–90 min: which configs · join vs partition optimisation · duplicates from your own project · workers idle, CPU low | Days 16, 18, 22, 23, 25 ([W3](SYLLABUS.md#week-3--spark-internals-how-your-code-actually-runs), [W4](SYLLABUS.md#week-4--performance-tuning-and-data-layout)), RQ-015 |
| **Same post, Databricks, quality, SQL, Redshift:** Databricks architecture · broadcast joins · Unity Catalog access control · validating data quality · five-table join takes 20 min (read the plan, cut scans) · Redshift: COPY vs INSERT for 100M rows a day, S3 file layout, sort keys · RANK vs DENSE_RANK, and DENSE_RANK vs ROW_NUMBER | Days 1, 17, 71, 6, 20, 8; Redshift has no lesson: COPY ≈ bulk loading many similar-sized files in parallel (`COPY INTO`, Day 36), sort keys ≈ data skipping and clustering (Day 24) ([field note 15.5](resources/field-notes.md#155-two-more-interview-reports)) |
| **Mastercard Data Engineer II / Senior (Dec 2026 post, "reported by candidates"), project and Azure, Q1–12:** end-to-end project · design an Azure pipeline · batch vs real time · ADLS Gen1 vs Gen2 · Synapse with ADF, ADLS and Power BI · RBAC vs SAS vs access keys · monitoring ADF · Azure cost · small files · Delta ACID · lakehouse vs warehouse · schema evolution | Projects 1–2, labs A2/A4, Days 5, 23, 29; Gen1 is retired, so the answer is "Gen2 = Blob storage + hierarchical namespace"; Synapse: Day 1 platform comparison |
| **Mastercard, Spark, coding and pipelines, Q13–24:** driver, executors, DAG · tuning · broadcast joins · skew · 2nd-highest salary per department · first purchase date per user · two large datasets · customers who bought the same product (self-join) · **pivot with dynamic columns** · ADF copies 100 files, 50 fail: retry only those · CDC from SQL Server to ADLS · filter CSVs among millions of files | Days 2, 15–22, 8, drills 1.1–1.4; dynamic pivot: Day 8 (collect the distinct values first, then `pivot(col, values)`); retry failed files: lab A4 and Lakeflow Jobs repair run; CDC: Week 6, [field note 14.8](resources/field-notes.md#148-bringing-on-premises-sql-server-or-oracle-into-databricks); file filters: `pathGlobFilter` / Auto Loader (Day 36) |
| **Mastercard, scale, design and testing, Q25–33:** size a cluster for 1 TB / 500M rows · partitioning Parquet output · caching · multi-region transaction ingestion · GDPR in a data platform · lineage with Purview or Collibra · quality before writing targets · testing PySpark jobs · schema drift in JSON | Days 25, 12, 19, SD-07/SD-14, Day 75 (and [15.1](resources/field-notes.md#151-copy-on-write-vs-merge-on-read-why-a-small-merge-rewrites-so-much) on REORG PURGE), Day 73 (Unity Catalog lineage), Days 6, 51, 67, 9 |
| **"18 questions that repeat" (Dec 2026 post: one person's technical rounds at 15 companies incl. Deloitte, KPMG, PwC, EY, TCS), SQL:** top 3 earners per department · joined in the last 6 months · running salary total · departments with more than 5 employees · delete duplicates without DISTINCT · earns more than the department average | Drills 1.1–1.4, Day 8 (windows, running totals), Day 3 (GROUP BY / HAVING); on Delta, "delete duplicates" means rewriting with `ROW_NUMBER() … = 1` (`INSERT OVERWRITE` or `CREATE OR REPLACE … AS`), since you can't delete one of two identical rows by key |
| **Same post, Python and PySpark:** anagram check · reverse a string without slicing · first non-repeating character · flatten a nested list · a basic LRU cache · duplicates with minimal memory · narrow vs wide · partitioning · missing values · window functions · cache vs persist · repartition vs coalesce | Python: tested solutions in [field note 15.15](resources/field-notes.md#1515-eighteen-questions-that-keep-coming-back) and the Python track; PySpark: Days 2, 15, 16, 19, 8, drill 1.15 |
| **Big Four Azure DE rounds (Dec 2026 post, "reported by candidates"), Deloitte and PwC:** metadata-driven ingestion in ADF · watermark incremental loads · skew in Azure Databricks · Delta MERGE use cases · repartition vs coalesce · broadcast vs sort-merge · remove duplicates in PySpark · 2nd-highest salary · SCD1 vs SCD2 · incremental pipeline with failure recovery | Day 65 and [JD Q11](resources/jd-coverage-map.md#likely-interview-questions-from-these-jds), lab A4, Days 22, 30, 16, 17, drills 1.1–1.4, Week 5, RQ-002 |
| **Same post, EY and KPMG:** large datasets in PySpark · ADF vs Databricks · NULLs in PySpark · Delta vs Parquet · medallion · slow Spark job · find duplicates in SQL · ADF debugging scenario · Lookup vs Get Metadata · parameterised ADF pipelines · failed activities and retries · Auto Loader | Weeks 3–4, lab A4 (ADF: Lookup returns rows from a query or file; Get Metadata returns file/folder properties such as child items or last-modified, typically feeding a ForEach), Days 3, 5, 6, 36; drill 1.15 |
| **Barclays (Dec 2026 post), system design:** latest version of each trade with amendments/cancels and replay-safe reports · salary-day read spike on balances · resume a 50,000-payment batch exactly once after dying at 31,000 · card holds vs settlement in a ledger · 8 hops × 30 ms auth proxy · end-of-day reconciliation with 37 breaks | [field note 15.22](resources/field-notes.md#1522-barclays-twelve-questions-on-payments-kafka-and-java), SD-09 (payouts and reconciliation), SD-14, Day 53 (sequence keys), Day 61, RQ-002 |
| **Barclays, Kafka, security, Java:** how a broker authenticates and authorises a consumer · per-key ordering still broken · HMAC on top of TLS · `count++` on a volatile int · DB commit fails after the Kafka event was sent · static HashMap rewritten while 200 threads read | [field note 15.22](resources/field-notes.md#1522-barclays-twelve-questions-on-payments-kafka-and-java); Kafka: Weeks 6–7, lab A3; Java is outside this course (short answers in the note) |
| **10 AI system design questions (Dec 2026 post; paid kit left out):** production RAG · RAG vs fine-tuning · cut latency without hurting quality · LLM provider down · evaluate an AI system · where to cache · prevent hallucinations · what to monitor · millions of documents · draw query → response | Weeks 16–18 (Days 107–118), Day 155, Day 152 (cost, caching), Day 150 (Unity Gateway fallbacks), Days 116, 124, SD-17, SD-25 |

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

### RQ-018 · Visitors active on every day of the last 7 days
- **Source:** LinkedIn post, question attributed to Airbnb (Dec 2026)
- **Level / topic / day:** 🟡 Intermediate · Aggregation, duplicates · Day 8 (drills 1.1–1.4)
- **Question:** "Identify visitors who generated at least one page impression on every calendar day during the 7-day period ending yesterday." Sample: yesterday = 2026-12-07; visitor 101 has one row a day for 1–7 Dec; 102 misses 5 Dec; 103 misses 7 Dec but has **two** rows on 6 Dec. Expected: 101.

**Model answer:** count *distinct days*, not rows. Visitor 103 has 7 rows in the window but only 6 different dates.
```sql
SELECT visitor_id
FROM page_impressions
WHERE impression_date BETWEEN date '2026-12-07' - INTERVAL 6 DAY AND date '2026-12-07'
GROUP BY visitor_id
HAVING COUNT(DISTINCT impression_date) = 7;
```
Checked in DuckDB on the post's sample: `HAVING COUNT(*) = 7` returns **101 and 103** (wrong); `COUNT(DISTINCT impression_date) = 7` returns **101** only. In production, write the window as `current_date() - 1` back to `current_date() - 7`, and if the column is a timestamp, cast it to a date first (and agree which time zone defines a "day"; Day 10).

**Follow-ups:** "What if there are a billion rows?" (filter to the 7 days first so partition or clustering pruning applies, then aggregate; Day 24) · "Longest streak of consecutive days per visitor?" (gaps and islands: `date - ROW_NUMBER() OVER (PARTITION BY visitor ORDER BY date)` is constant within a streak, after de-duplicating dates) · "Why did the sample test pass?" (a sample without duplicate days can't tell the two queries apart: add a duplicate row to your own test data).

### RQ-017 · Your agent is in production: what happens when a tool call fails?
- **Source:** LinkedIn post on agent interview follow-ups (Dec 2026): a candidate who'd built three agent demos couldn't answer them
- **Level / topic / day:** 🔴 Advanced · Production agents · Days 127, 128, 130, 137 (monitoring: Day 124)
- **Question:** "How many of your agents are in production? What happens when a tool call fails? How does the agent recover midway? How do you stop it looping all night? Who finds out when it gives a wrong answer?"

**Model answer:** treat the agent as a distributed system with a model in the loop.
1. **Tool fails:** tools return structured errors instead of raising (`{"error": "timeout", "retryable": true}`), so the model can choose to retry, use another tool or tell the user. The *code* retries transient errors with backoff a fixed number of times; the model never decides to retry forever. Tools that change things are idempotent (a request ID, or MERGE rather than INSERT), so a retry can't apply a change twice (Day 128).
2. **Recover midway:** keep state in a checkpoint after every step (LangGraph checkpointer, or a Delta / Lakebase table), so a crashed or restarted run resumes from the last completed step instead of starting again. Steps that touched the outside world are recorded, so they aren't repeated (Day 130).
3. **Stop loops:** hard limits outside the model: maximum steps, maximum tokens or cost per run, a wall-clock timeout, and detection of the same tool call with the same arguments repeating. When a limit is hit, the run stops, saves its state and hands over to a person (Days 127, 137).
4. **Wrong answers:** trace every run (MLflow tracing), run online evaluation with judges and rules on a sample of production traffic, collect user feedback, and alert on drops. Risky actions need human approval before they happen, not after (Days 124, 137).

**Follow-ups:** "What do you log?" (inputs, every tool call and result, tokens, latency, the final answer, the version of prompt and model) · "How do you test it before release?" (an eval set of real tasks including failure cases, rerun on every prompt or model change; Week 18) · "What's your answer if none are in production?" (say so, then explain what you *would* need before shipping: limits, checkpoints, tracing, evals and an approval step).

### RQ-016 · A chat reaches message 200: how do you manage conversation history?
- **Source:** LinkedIn post about an HCLTech GenAI Engineer interview (Dec 2026)
- **Level / topic / day:** 🟡 Intermediate · Context management and LLM cost · Day 115 (also Days 135, 152)
- **Question:** "A chat reaches message 200. Every new reply is slower and costlier than the last. How do you manage conversation history?"

**Model answer:** the model is stateless, so most chat apps resend the whole history every turn. Input tokens per call grow with the conversation, and the *total* cost of the chat grows roughly with the square of its length. The fix is to send a budget, not the history:
1. Keep the last few turns word for word (what the user is reacting to now).
2. Replace older turns with a running summary, updated every N turns rather than rebuilt each time.
3. Store durable facts, decisions and constraints separately (user preferences, IDs, "never do X") and always include them; retrieve older details by search only when the new message needs them (Day 135 memory, Day 110 retrieval).
4. Set a token budget per request and drop large tool outputs once they have been used.
5. Keep the system prompt, tools and summary at the start and stable, so prompt caching can reuse that prefix (Day 152).
6. Test it: build eval cases where an early constraint matters at turn 150, and check the summary didn't lose it (Week 18).

**Follow-ups:** "What goes wrong with summaries?" (they drop exact numbers and negative constraints; keep those as structured facts) · "When do you start a new conversation?" (when the topic changes; carry over only the facts) · "How do you measure it?" (tokens and latency per turn, cost per conversation, and the eval pass rate on long-chat cases).

### RQ-015 · Why can more Spark partitions make a job slower?
- **Source:** follow-up list in a LinkedIn post about an HSBC data engineer interview (Dec 2026)
- **Level / topic / day:** 🧩 Tricky · Partition sizing · Day 16 (also Days 18, 23)
- **Question:** "Why can increasing Spark partitions sometimes reduce job performance?"

**Model answer:** every partition is a task, and every task has a fixed cost: scheduling, serialising the task, opening files, and for a shuffle, one block per map task per reduce partition, so shuffle files grow as *maps × reducers*. Past the point where all cores are busy, more partitions add only that overhead. Tiny partitions also mean tiny output files, which slow every later read (Day 23). So aim for partitions of roughly 100–200 MB, about two to three times the core count for small jobs, and let AQE coalesce small shuffle partitions at runtime (Day 18). More partitions do help when partitions spill or one task is far bigger than the median, which is the case to name.

**Follow-ups:** "How do you pick the number?" (input size ÷ target partition size, then check the Spark UI's task time distribution) · "repartition or coalesce to reduce?" (coalesce avoids a full shuffle but can leave uneven partitions; Day 16) · "What does AQE change here?" (it merges small shuffle partitions after seeing real sizes).

### RQ-014 · Top 3 customers by monthly transaction value
- **Source:** LinkedIn post about an HSBC data engineer interview, 4 years' experience, round 1 (Dec 2026)
- **Level / topic / day:** 🟡 Medium · Window functions · Day 8
- **Question:** "Write a SQL query to find the top 3 customers by monthly transaction value."

**Model answer:** ask first whether ties count (a joint second place) and what "month" means (calendar month, in which time zone). Then aggregate first, rank second:

```sql
WITH monthly AS (
  SELECT date_trunc('month', txn_date) AS txn_month, customer_id, SUM(amount) AS total_value
  FROM txn GROUP BY 1, 2),
ranked AS (
  SELECT *, DENSE_RANK() OVER (PARTITION BY txn_month ORDER BY total_value DESC) AS rnk
  FROM monthly)
SELECT txn_month, customer_id, total_value, rnk FROM ranked WHERE rnk <= 3
ORDER BY txn_month, rnk, customer_id;
```

Run on ten sample transactions (DuckDB 2.0.1), November returned four rows: C1 950 (rank 1), C2 and C3 900 (both rank 2), C4 300 (rank 3). `DENSE_RANK` keeps both tied customers *and* still shows a third value; `RANK` would skip 3 and stop at the tie; `ROW_NUMBER` returns exactly three rows but drops one tied customer arbitrarily. Say which one the business wants. On Databricks, `QUALIFY rnk <= 3` removes the outer query.

**Follow-ups:** "Explain RANK vs DENSE_RANK vs ROW_NUMBER" (the tie behaviour above) · "Months with fewer than three customers?" (they return fewer rows; that's correct) · "Refunds?" (decide whether negative amounts net off before ranking) · "500M rows?" (filter the date range first so files are pruned; aggregate before the window so the shuffle is small).

### RQ-013 · Process a 500 MB CSV every morning with PySpark
- **Source:** LinkedIn post by an engineering leader about a mentee's ₹32 LPA data engineering interview (Dec 2026), after the coding round
- **Level / topic / day:** 🧩 Tricky · Engine choice / judgement · Day 25 (also Day 2, Week 14)
- **Question:** "How would you process a 500 MB CSV file every morning using PySpark?" (They need to remove duplicates, validate a few columns and load it into a warehouse before 9 AM.)

**Model answer:** ask first: how big will it get, what transformations, what deadline, where does it land, what does the team already run? With these answers, Spark isn't needed: 500 MB fits in one machine's memory. Load it with the warehouse's bulk load (`COPY INTO`) into a staging table and dedupe/validate in SQL, or use DuckDB/Polars in a small job. Measured: DuckDB read, validated, deduplicated and wrote a 519.5 MB, 8-million-row CSV to Parquet in 2.6 s on 4 cores ([field note](resources/field-notes.md#133-when-not-to-use-spark)). If the company already runs Databricks, a small serverless job or `COPY INTO` into a Delta table is also reasonable, because it keeps one platform, but don't build a cluster for it. Switch to Spark when volume grows to tens of GB, joins with big tables appear, or many such feeds share one platform.

**Follow-ups:** "What if it grows 100×?" (that's when Spark or a distributed warehouse pays off; keep the SQL portable) · "How do you make the load safe to rerun?" (replace that day's slice or MERGE on the key; Day 6) · "How do you validate?" (row counts, schema, NULL and range checks; quarantine bad rows; Day 13).

### RQ-002 · Rerun after a partial failure inflated revenue by 40%
- **Source:** LinkedIn post by a principal data engineer (Dec 2026)
- **Level / topic / day:** 🧩 Tricky · Idempotency · Day 6
- **Question:** "Yesterday's data pipeline failed halfway. You reran it this morning and suddenly the company's revenue went up by 40%. What went wrong, and how would you prevent it from happening again?"

**Model answer:** the write wasn't idempotent. The failed run had already committed part of the data (appends without one atomic transaction), and the rerun appended the full day again, so those rows were counted twice. To fix the data: remove the duplicates by replacing that date's partition from source, or restore the table to its version before the failed run (Delta `RESTORE`) and rerun once. To prevent it: write with `MERGE` on the business key, or atomically overwrite the date slice (`replaceWhere`); add a uniqueness check on `order_id` that fails the job; reconcile daily totals with the source.

**Follow-ups:** "How would you detect this automatically?" (uniqueness test + reconciliation) · "What if the source itself sends duplicates?" (deduplicate within the batch before the MERGE) · "Is overwrite always safe?" (only for the slice you fully reload).
