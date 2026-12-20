# Platform Map

The major platforms have converged on the same architecture. Learn the concepts once, then map the names.

| Layer | Databricks | AWS | Azure (Fabric) | GCP | Snowflake |
|---|---|---|---|---|---|
| Workspace | Databricks workspace | SageMaker Unified Studio | Fabric UI | BigQuery Studio | Snowsight |
| Governance / catalog | Unity Catalog | SageMaker Catalog / Glue | Purview | Dataplex | Horizon |
| Table format | Delta Lake | Iceberg | OneLake (Delta) | BigLake (Iceberg) | Iceberg / native |
| SQL engine | Databricks SQL | Redshift / Athena | Synapse DW / Fabric Warehouse | BigQuery | Snowflake SQL |
| Spark / Python | Spark (Photon) | EMR / Glue | Fabric Spark | Dataproc | Snowpark |
| Declarative pipelines | Lakeflow Spark Declarative Pipelines (formerly DLT) | Glue | Data Factory / Dataflows | Dataform | Dynamic Tables |
| Orchestration | Lakeflow Jobs (formerly Workflows) | Step Functions / MWAA | Data Factory | Composer | Tasks |
| Streaming ingest | Auto Loader, Structured Streaming | Kinesis / MSK | Event Hubs | Pub/Sub | Snowpipe Streaming |
| AI / ML | Mosaic AI | SageMaker / Bedrock | Azure AI Foundry | Vertex AI | Cortex |
| AI assistant | Genie | Q Developer | Copilot | Gemini | Cortex Analyst |
| Low-code prep | Lakeflow Designer | Glue Studio | Dataflow Gen2 | Dataprep | — |

## Databricks name changes (the course uses the old names)
| Old name (in the labs) | Current name |
|---|---|
| Delta Live Tables (DLT) | Lakeflow Spark Declarative Pipelines ("Lakeflow pipelines") |
| `import dlt` | still works; new API: `from pyspark import pipelines as dp` |
| `dlt.apply_changes()` | `create_auto_cdc_flow()` (old name still supported) |
| Workflows / Jobs | Lakeflow Jobs |
| Community Edition | **Retired.** Use Free Edition |
| Z-ORDER | Liquid clustering is preferred for new tables |

In interviews, using the current name shows you're up to date. Mentioning the old name too shows you know the history.

## Azure stack (common in Indian service companies)
- **ADLS Gen2:** Blob storage plus hierarchical namespace (real folders, ACLs, atomic rename).
- **ADF:** orchestration and copy (Lookup → Copy → watermark update for incremental loads). Data Flows for low-code transforms. Use pipeline parameters for dynamic file names instead of expressions typed directly into the sink.
- **Databricks on Azure:** the transformation engine, reading ADLS via Unity Catalog external locations.
- **Auth:** managed identity, not keys. Secrets go in Key Vault.
- **Typical interview stack:** ADF (orchestrate) → ADLS (store) → Databricks (transform, Delta) → Synapse / Power BI (serve).

Weekend exercise: rebuild Lab 4 on Azure's free tier. Put the CSV in ADLS and have ADF trigger a Databricks notebook.
