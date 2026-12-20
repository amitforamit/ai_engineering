# Data Engineering on One Page

Format: **problem → fix** (*why it works*). Read it daily in week 5. By week 8 you should be able to explain every line from memory.

## 1. Ingestion
- **Row-level changes in a source DB → CDC** (*you read the DB's change log instead of re-scanning whole tables*)
- **First load → full snapshot, then switch to incremental** (*a full backfill sets the baseline; deltas keep it current*)
- **Incremental loads → track a high-water mark** (last `updated_at` or max ID) (*each run starts exactly where the last one ended*)
- **Large API responses → paginate** (*bounded memory, resumable*)
- **API rate limits → throttle and retry with backoff** (*stay under quota and survive transient 429s*)
- **Traffic spikes → buffer in a queue** (Kafka, Event Hubs, Kinesis) (*decouples producers from consumers*)
- **Files landing in cloud storage → Auto Loader / file-arrival triggers** (*processes only new files and remembers what it has seen*)

## 2. Storage
- **Analytics data → columnar format** (Parquet, Delta) (*reads only the needed columns; compresses well*)
- **Raw data → keep it immutable** (Bronze) (*you can always reprocess when the logic changes*)
- **Small files → compact them** (`OPTIMIZE`) (*thousands of tiny files make metadata and listing slow*)
- **Frequent filters on a column → cluster on it** (liquid clustering; partition only on low-cardinality columns) (*lets the engine skip files*)
- **Expensive scans → select only the needed columns and push filters down**
- **Cold data → archive to a cheaper tier**
- **Need ACID, time travel or MERGE on a lake → Delta Lake or Iceberg instead of plain Parquet**

## 3. Modelling
- **Keep history → SCD Type 2** (new row per change, with `valid_from` / `valid_to` / `is_current`)
- **Latest value only → SCD Type 1** (overwrite in place)
- **Fact tables → define the grain first** ("one row per order line")
- **Missing dimension values → an "unknown" member row** (key -1) (*facts never drop out of joins*)
- **Many-to-many → bridge table**
- **Overlapping IDs from several sources → add the source to the key** (or use a surrogate key)
- **Reporting → star schema** (denormalised dimensions; fewer joins than snowflake)

## 4. SQL
- **Next / previous row → `LEAD()` / `LAG()`**
- **Rank without gaps → `DENSE_RANK()`; unique numbering → `ROW_NUMBER()`**
- **Latest record per ID → `ROW_NUMBER() OVER (PARTITION BY id ORDER BY ts DESC) = 1`**
- **Rows with no match → anti join** (`LEFT JOIN ... WHERE b.id IS NULL`, or `NOT EXISTS`)
- **Totals inflated after a join → check for duplicate join keys** (fan-out)
- **Running totals → `SUM() OVER (ORDER BY ... ROWS UNBOUNDED PRECEDING)`**

## 5. Spark
- **Small lookup table → broadcast join** (*no shuffle of the big side*)
- **Skewed joins → turn on AQE skew handling; salt hot keys if that's not enough**
- **Large shuffles → filter and project before joining**
- **Reused DataFrame → cache it, then unpersist when done**
- **Slow Python UDFs → use built-in functions** (*they stay in the JVM and get optimized by Catalyst*)
- **Too many or too few output files → `repartition` / `coalesce` before writing**
- **Narrow transformations** (map, filter) **don't shuffle; wide ones** (groupBy, join, distinct) **do**

## 6. Streaming
- **Late events → watermark plus allowed lateness**
- **Duplicate events → deduplicate by event ID within the watermark**
- **Non-overlapping intervals → tumbling windows; rolling metrics → sliding windows**
- **User sessions → session windows** (inactivity gap)
- **Ordering per user → partition the topic by user ID**
- **Exactly-once results → checkpoints plus an idempotent or transactional sink**

## 7. Late-arriving data: three tools for three problems
| Technique | Solves | Example |
|---|---|---|
| Watermark + allowed lateness | When is a streaming window "complete"? | Accept events up to 2 hours late, then finalise |
| Rolling lookback | Repair recent history in batch | Every run reprocesses the last 3 days, using idempotent MERGE |
| Bitemporal model | Audit: what did we *know* and *when*? | Store `valid_time` and `transaction_time` |

They complement each other; none replaces the others.

## 8. Data quality
- **Orphan rows → test foreign keys** (referential integrity)
- **Null keys → quarantine those rows** (don't silently drop them)
- **Missing feeds → freshness checks** (max timestamp vs now)
- **Schema drift → validate incoming schemas** (and alert on new columns)
- **Wrong totals → reconcile with the source** (row counts and sums)
- **Sudden volume drops → compare with historical row counts** (anomaly bands)
- **Tests passing doesn't mean the data is correct.** Also add an *independent* reconciliation. In one project, all 60 dbt tests passed while a timezone bug corrupted 3,639 date/state combinations.

## 9. Orchestration
- **Dependencies → define a DAG**
- **Hung jobs → timeouts**
- **Temporary failures → retry with exponential backoff**
- **Late files → event or file-arrival triggers instead of fixed schedules**
- **Overlapping runs → limit concurrency to 1 per pipeline/partition**
- **Long jobs → checkpoints so a restart resumes instead of starting over**

## 10. Failure recovery
- **Reruns → make writes idempotent** (MERGE on a key, or overwrite the partition)
- **Partial writes → atomic commits** (Delta transactions)
- **Missing dates → backfill only the affected partitions**
- **Bad deployment → roll back** (code via Git, data via Delta time travel / `RESTORE`)
- **Poison messages → dead-letter queue**

## 11. Monitoring
- **Slow jobs → profile each stage** (Spark UI, query profile)
- **Stale dashboards → track data age** (freshness SLA)
- **Stream delays → monitor consumer lag**
- **Broken reports → trace lineage** (Unity Catalog lineage)
- **Cost per pipeline → tag resources**
- **SLA risk → proactive alerts before the breach**

## 12. Load patterns
| | Full load | Incremental load | Idempotency |
|---|---|---|---|
| Meaning | Reload everything | Load only new or changed rows | Same input run twice gives the same result |
| Pro | Simple, self-healing | Fast, cheap | Safe retries and reruns |
| Con | Slow and costly at scale | Needs a watermark or CDC; can miss deletes | Needs keys / MERGE / partition overwrite |

Incremental *and* idempotent is the production standard.

## 13. Same ideas, new names (useful context in interviews)
Raw/Stage/Prod → Bronze/Silver/Gold · Data validation → data observability · Metadata → semantic layer → ontology · ETL jobs → pipelines → orchestration · Data marts → data products. The underlying problems are unchanged: one definition of each metric, clear data ownership, and numbers that reconcile.
