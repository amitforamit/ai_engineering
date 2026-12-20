# Platform Map (explained)

The major data platforms have converged on the same architecture: object storage + an open table format + a catalog + SQL and Spark engines + orchestration + AI. Learn each **layer** once, then map the product names. This page explains what each layer does, gives each platform's name for it, and ends with the Azure stack common in Indian service companies.

---

## The layers, side by side

| Layer | Databricks | AWS | Azure (Fabric) | GCP | Snowflake |
|---|---|---|---|---|---|
| Workspace / UI | Databricks workspace | SageMaker Unified Studio | Fabric UI | BigQuery Studio | Snowsight |
| Governance / catalog | Unity Catalog | SageMaker Catalog / Glue Data Catalog | Purview | Dataplex | Horizon |
| Table format | Delta Lake | Iceberg | OneLake (Delta) | BigLake (Iceberg) | Native + Iceberg |
| SQL engine | Databricks SQL | Redshift / Athena | Fabric Warehouse / Synapse | BigQuery | Snowflake SQL |
| Spark / Python | Spark (+ Photon) | EMR / Glue | Fabric Spark | Dataproc | Snowpark |
| Declarative pipelines | Lakeflow Spark Declarative Pipelines (formerly DLT) | Glue jobs | Dataflows / Data Factory | Dataform | Dynamic Tables |
| Orchestration | Lakeflow Jobs (formerly Workflows) | Step Functions / MWAA (Airflow) | Data Factory | Cloud Composer (Airflow) | Tasks |
| Streaming ingest | Auto Loader, Structured Streaming | Kinesis / MSK | Event Hubs | Pub/Sub | Snowpipe Streaming |
| CDC | `apply_changes` / Auto CDC | DMS | ADF CDC | Datastream | Streams |
| AI / ML | Mosaic AI | SageMaker / Bedrock | Azure AI Foundry | Vertex AI | Cortex |
| AI assistant | Genie | Q Developer | Copilot | Gemini | Cortex Analyst |
| Low-code prep | Lakeflow Designer | Glue Studio | Dataflow Gen2 | Dataprep | — |

---

## What each layer does, with examples

**Governance / catalog:** one place that knows every table, who owns it, who can access it, and where its data came from (lineage).
*Example:* in Unity Catalog, `GRANT SELECT ON TABLE main.sales.orders TO analysts` works the same whether the query comes from SQL, a notebook or a BI tool, and the lineage view shows which dashboards break if `orders` changes.

**Table format:** turns files in object storage into reliable tables (ACID, MERGE, time travel). Delta and Iceberg are the two main open formats.
*Example:* Snowflake reading an Iceberg table that Spark wrote, on the same storage with no copy. That's the "open format" promise.

**SQL engine:** serves BI and analyst queries. *Example:* Power BI connects to a Databricks SQL serverless warehouse that starts in seconds and stops when idle.

**Declarative pipelines:** you declare the tables you want and their quality rules; the platform works out dependencies, retries and incremental processing.
*Example:* the labs' `CREATE OR REFRESH STREAMING TABLE silver AS SELECT … FROM STREAM(bronze)`. Snowflake's Dynamic Tables follow the same idea.

**Orchestration:** runs tasks in order on a schedule or trigger, with retries and alerts.
*Example:* a Lakeflow Job that runs the pipeline, then a quality notebook, then refreshes a dashboard, with a file-arrival trigger. The Airflow equivalent is a DAG of three operators.

**CDC:** captures inserts, updates and deletes from source databases.
*Example:* AWS DMS reads MySQL's binlog and lands change records in S3; Snowflake Streams track changes to a table so a Task can process only the new rows.

---

## Databricks name changes (the course uses the old names)

| Old name (in the labs) | Current name | What to do |
|---|---|---|
| Delta Live Tables (DLT) | Lakeflow Spark Declarative Pipelines ("Lakeflow pipelines") | Find it under **Jobs & Pipelines → ETL pipeline** |
| `import dlt` | still works; new API `from pyspark import pipelines as dp` | Existing lab code runs unchanged |
| `dlt.apply_changes()` | `create_auto_cdc_flow()` (the old name is still supported) | Both work |
| Workflows / Jobs | Lakeflow Jobs | Same feature |
| Community Edition | **Retired** (1 Jan 2026) | Use **Free Edition** |
| Z-ORDER | Liquid clustering preferred | `CLUSTER BY` for new tables |

In interviews, use the current name and mention the old one ("Lakeflow declarative pipelines, previously DLT"). It shows you're up to date and know the history.

---

## The Azure stack (very common in Indian service companies)

```mermaid
flowchart LR
    S[(Sources:<br/>SQL Server, SAP, APIs, files)] -->|ADF Copy<br/>incremental| L[ADLS Gen2<br/>bronze/]
    KV[Key Vault] -.secrets.-> ADF
    ADF[Azure Data Factory<br/>orchestration] -->|triggers| DB[Azure Databricks<br/>Delta: silver/, gold/]
    L --> DB
    DB --> P[Power BI / Synapse]
    UC[Unity Catalog] -.governs.-> DB
```

| Component | Role | Interview point |
|---|---|---|
| **ADLS Gen2** | Storage | Blob storage + hierarchical namespace: real folders, atomic renames, ACLs ([K1](questions/K-azure.md)) |
| **ADF** | Orchestration and copy | Lookup → Copy → watermark update for incremental loads ([C3](questions/C-pipeline-design.md)) |
| **Databricks on Azure** | Transformation engine | Reads ADLS through Unity Catalog external locations |
| **Managed identity** | Authentication | No keys; grant roles to ADF's identity ([K3](questions/K-azure.md)) |
| **Key Vault** | Secrets | API keys and passwords, referenced by ADF and Databricks |
| **Power BI / Synapse** | Serving | Power BI on Databricks SQL, or Synapse for SQL-centric teams |

**A lesson from a real beginner's first ADF pipeline** (from your LinkedIn feed): typing a file-name expression straight into the sink made ADF treat it as plain text, and the "/" in `Asia/Kolkata` created an unwanted folder. The fix was to build the file name in the *pipeline*, pass it to the data flow as a **parameter**, and keep the data flow responsible only for transformation. Keeping orchestration logic and transformation logic separate is a good principle to mention.

**Weekend exercise:** rebuild Lab 4 on Azure's free tier. Put `wine-prices.csv` in ADLS, create an ADF pipeline with a managed identity, and have it trigger a Databricks notebook that writes a Bronze Delta table. Your material: `I:\Learning\Azure\synechron training\adf sep 2024`.
