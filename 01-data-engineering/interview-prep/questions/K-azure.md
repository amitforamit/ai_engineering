# K. Azure ★★

[← Question bank](../02-question-bank.md) · Platform map: [08-platform-map.md](../08-platform-map.md) · Your material: `I:\Learning\Azure\synechron training\adf sep 2024`, `I:\Learning\azure-databricks-spark-core-for-data-engineers`

---

### K1. What is the difference between Azure Data Lake Storage Gen2 and Blob Storage? ★★

**Short answer:** ADLS Gen2 *is* Blob Storage with the **hierarchical namespace** turned on. That gives real directories, atomic directory renames, and POSIX-style access control lists (ACLs) on folders and files, which makes it the right storage for analytics engines.

**Example of why the namespace matters:** a Spark job writes output to a temporary folder, then renames it to the final folder.
- **Flat Blob Storage:** "folders" are just name prefixes. Renaming a folder of 10,000 files means copying and deleting 10,000 blobs: slow, and not atomic, so readers can see a half-renamed folder.
- **ADLS Gen2:** one metadata operation renames the directory instantly and atomically.

**Access control example:** give the finance team read access to `/lake/gold/finance/` only, using ACLs on that directory. With flat Blob Storage, permissions are mostly at container level.

**When plain Blob is fine:** application files, backups, images served to websites, anything not processed by analytics engines.

---

### K2. How would you design a cost-efficient pipeline in Azure using ADF, Databricks and ADLS? ★★

**Short answer:** ADF orchestrates and does simple copies; Databricks does heavy transformations on job or serverless compute that shuts down when finished; ADLS stores everything with lifecycle tiers; and every load is incremental.

**Example architecture:**
```mermaid
flowchart LR
    S[(On-prem SQL /<br/>SaaS APIs)] -->|ADF Copy<br/>incremental| B[ADLS: bronze/]
    B -->|Databricks job<br/>job cluster, auto-terminate| SV[ADLS: silver/ Delta]
    SV --> G[ADLS: gold/ Delta]
    G --> P[Power BI via<br/>Databricks SQL serverless]
    T[ADF trigger 02:00] -.-> B
```
**Where the savings come from:**
- **Job clusters / serverless jobs**, not all-purpose clusters: you pay only while the job runs, and job compute costs less per DBU.
- **Incremental loads** (watermarks, Auto Loader): process 0.5% of the data each day, not 100%.
- **Spot instances** for worker nodes on fault-tolerant batch jobs.
- **ADLS lifecycle rules:** move Bronze data older than 90 days to the Cool or Archive tier.
- **Right file layout** (OPTIMIZE, clustering), so queries read less.
- **Photon** only where the workload is CPU-bound; it costs more per hour.
- **Tags and budgets** on every resource, reviewed monthly.

---

### K3. How does ADF connect to storage without keys? (Managed identity) ★

**Short answer:** ADF has its own Microsoft Entra ID (Azure AD) identity, a **managed identity**. You grant that identity a role on the storage account (for example *Storage Blob Data Contributor*), and ADF authenticates as itself. There are no keys or passwords to store, rotate or leak.

**Example setup:**
1. ADF → Properties: note its managed identity (created automatically).
2. Storage account → Access control (IAM) → Add role assignment: *Storage Blob Data Contributor* → select the ADF managed identity.
3. In ADF, create a linked service to ADLS Gen2 with authentication method **System-assigned managed identity**.

**Follow-up:** *"What about secrets that do need storing, like a SaaS API key?"* Put them in **Azure Key Vault**, give ADF's managed identity *get* permission on the vault, and reference the secret from the linked service. Databricks reads Key Vault the same way, through a secret scope.
