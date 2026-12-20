# Day 1 — The lakehouse and the Databricks platform

| | |
|---|---|
| **Phase · Week** | 1 · Data engineering — Week 1: Foundations |
| **Time** | 60 min (Learn 20 · Hands-on 25 · Interview 10 · Wrap-up 5) |
| **You'll need** | A browser; the file `wine-prices.csv` (in `I:\Learning\ai_engineering\01-data-engineering\databricks-course\data\`) |
| **By the end you can** | Explain what a lakehouse is and why it exists · describe how Databricks is built · navigate Unity Catalog · load a file and query it · spot your first real data-quality bug |

[← Curriculum home](../../README.md) · [Syllabus](../../SYLLABUS.md) · [Next: Day 2 →](day-002-how-spark-works.md)

---

## 🔁 Warm-up (5 min)

This is the first day, so the warm-up checks what you already know from SQL. Answer aloud, then reveal.

**1. You run `SELECT region, AVG(price) FROM wines GROUP BY region` on a 2 TB table in Postgres. Why might it be slow, even with an index on `region`?**

<details markdown="1"><summary>Answer</summary>

Postgres is a **row store**: to average `price` it has to read every full row (all columns) from disk, which means reading most of the 2 TB. An index on `region` helps *find* rows for one region, but an aggregation over all regions still scans everything. It also runs on **one machine**, so it's limited by that machine's disk and CPU. Analytical engines solve both problems with **columnar storage** (read only `region` and `price`) and **distributed processing** (many machines scan in parallel). That's what today is about.
</details>

**2. What's the difference between `COUNT(*)` and `COUNT(price)`?**

<details markdown="1"><summary>Answer</summary>

`COUNT(*)` counts rows. `COUNT(price)` counts rows where `price` is **not NULL**. Their difference is the number of NULL prices, a quick data-quality check you'll use today.
</details>

---

## 📖 Learn (20 min)

### 1. Three generations of analytics platforms

**What:** analytical data has been stored in three main architectures over 30 years. Interviewers like asking *why* each one replaced the last.

| | Data warehouse (1990s →) | Data lake (2010s →) | Lakehouse (2020s →) |
|---|---|---|---|
| Examples | Teradata, Oracle, later Snowflake, Redshift | Hadoop HDFS, then S3 / ADLS files | Databricks (Delta Lake), Iceberg-based platforms |
| Storage | Proprietary, inside the warehouse | Cheap open files (CSV, JSON, Parquet) in object storage | Open files in object storage + a **table format** with a transaction log |
| Schema | Enforced when writing | Applied when reading ("schema on read") | Enforced, but can evolve in a controlled way |
| Strengths | Fast SQL, reliable, ACID transactions | Cheap, any data type (logs, images), good for ML | Both: cheap open storage **and** ACID, fast SQL, governance |
| Weaknesses | Expensive; only structured data; lock-in; awkward for ML | No transactions, no updates, became "data swamps" | Needs discipline in file layout and governance |

**Why the lakehouse appeared:** companies were running *two* systems, a lake for raw data and ML plus a warehouse for BI, and copying data between them nightly. That meant two copies, two sets of permissions, numbers that didn't match, and double the cost. The lakehouse idea: keep **one copy** of the data in cheap, open object storage, and add a layer that gives it warehouse features.

**How:** the key invention is the **open table format** (Delta Lake, Apache Iceberg). Data stays in Parquet files, and a **transaction log** next to them records exactly which files make up the table at each version. That log is what makes ACID transactions, `UPDATE`/`MERGE`, time travel and schema enforcement possible on plain files. (Day 5 covers Delta in depth.)

**Example:** a retailer's POS transactions, website clickstream (JSON) and product images all land in object storage. The same Delta tables serve the finance dashboard (SQL), the demand-forecasting model (Python/ML) and the recommendation pipeline: one copy, one set of permissions.

> **Common mistake in interviews:** saying "a lakehouse is a data lake with SQL on top". SQL on files existed before (Hive, Presto). The real difference is **transactions and reliability on open storage**, provided by the table format.

---

### 2. How Databricks is built: control plane and compute plane

**What:** Databricks splits into two parts.

```mermaid
flowchart TB
    subgraph CP["Control plane (managed by Databricks)"]
        UI[Web UI, notebooks, SQL editor]
        JOBS[Jobs scheduler, pipelines]
        UC[Unity Catalog: metadata and permissions]
    end
    subgraph DP["Compute plane (where data is processed)"]
        SL[Serverless compute<br/>runs in Databricks' account]
        CL[Classic clusters<br/>run in YOUR cloud account]
    end
    subgraph ST["Cloud object storage (S3 / ADLS / GCS)"]
        F[(Parquet files + Delta logs<br/>= your tables and volumes)]
    end
    UI --> SL
    UI --> CL
    JOBS --> SL
    UC -. governs access .-> F
    SL --> F
    CL --> F
```

- **Control plane:** the "brain". It holds the web app, notebooks, job definitions and Unity Catalog's metadata (which tables exist, who can access them). It doesn't process your data.
- **Compute plane:** the "muscle", the machines that run Spark and SQL.
  - **Classic compute:** clusters (VMs) created in *your* cloud account. You choose node types and sizes.
  - **Serverless compute:** machines in Databricks' account, started in seconds, sized automatically, billed per use. **Free Edition is serverless-only.**
- **Storage:** your data lives as files in **cloud object storage** (S3, ADLS Gen2 or GCS), *not* inside Databricks. In Free Edition, Databricks provides this storage for you.

**Why this design:** separating storage from compute means you can scale them independently (store petabytes cheaply; spin up compute only when needed) and run many engines on the same data. Keeping the control plane separate lets Databricks run the platform while data stays in the customer's storage.

> **Interview tip:** "Where does my data physically live?" is a favourite question. The answer: in cloud object storage, as Parquet data files plus Delta transaction-log files. Databricks manages the metadata and compute; the files sit in storage.

---

### 3. Unity Catalog: how data is organised and secured

**What:** Unity Catalog (UC) is Databricks' governance layer: one place that defines **what data exists, who can access it, and where it came from** (lineage), across every workspace and every tool (SQL, Python, BI).

**The three-level namespace:**

```
catalog  .  schema  .  table / view / volume / function / model
workspace . default . wines_raw
```

| Level | Think of it as | Typical use |
|---|---|---|
| **Metastore** | The top container, one per region | Set up by admins; you rarely touch it |
| **Catalog** | A database server or environment | `dev`, `prod`, or a business unit (`finance`) |
| **Schema** (= database) | A folder of related objects | `bronze`, `silver`, `gold`, or a domain (`sales`) |
| **Table / view** | Structured data | `orders`, `daily_revenue` |
| **Volume** | Governed storage for **files** (CSV, JSON, images, PDFs) | Landing zone for raw files |
| **Function / model** | SQL/Python functions; ML models | Reusable logic; registered models |

**Free Edition comes with:**
- catalog `workspace` with schema `default`: where you'll create things;
- catalog `samples`: read-only sample datasets (e.g. `samples.nyctaxi.trips`).

**Volumes, explained:** a table is for rows and columns. A **volume** is for *files* before they become tables: the CSV someone uploads, the JSON an API drops. A volume has a path like:

```
/Volumes/<catalog>/<schema>/<volume>/<folder>/<file>
/Volumes/workspace/default/raw/wine-prices.csv
```
Access to that path is controlled by UC permissions, just like a table.

**Managed vs external tables:**

| | Managed table | External table |
|---|---|---|
| Who chooses the storage location | Unity Catalog (inside the schema's managed storage) | You (a path you register as an *external location*) |
| `DROP TABLE` | Deletes metadata **and the data files** | Deletes metadata only; files stay |
| Use when | Default choice; UC can auto-optimise it | Data shared with other tools that read the path directly; existing data you don't want to move |

> **Common mistake:** creating external tables "to be safe". Managed tables are the recommended default. They get automatic optimisation, and `UNDROP` can recover a dropped managed table within a retention window.

---

### 4. The data engineer's job in one picture

Everything in the next 27 weeks fits this flow:

```mermaid
flowchart LR
    S[Sources<br/>DBs, APIs, files, events] --> I[Ingest<br/>Auto Loader, CDC]
    I --> B[(Bronze<br/>raw, as received)]
    B --> SV[(Silver<br/>cleaned, typed, deduped)]
    SV --> G[(Gold<br/>business-ready)]
    G --> C[Consumers<br/>BI, ML, AI apps, APIs]
    Q[Quality checks] -.-> SV
    O[Orchestration + monitoring] -.-> I
    O -.-> G
    UCX[Unity Catalog governance] -.-> B
    UCX -.-> SV
    UCX -.-> G
```

Today you'll do the very first step by hand: put a raw file in a volume and turn it into a table.

> **Deep dive (optional):** Databricks' "Medallion architecture" docs page; and in your repo, [concepts guide §2 Storage](../../../01-data-engineering/interview-prep/01-concepts-cheatsheet.md#2-storage-how-data-is-kept).

---

## 🛠️ Hands-on (25 min)

**Goal:** set up your workspace, load the wine dataset into a volume, query it, create your first Delta table, and find a real data bug.

### Step 1 — Sign in to Databricks Free Edition (3 min)
1. Go to **databricks.com/learn/free-edition** and sign up (Google or email).
2. Look at the left sidebar. You'll use: **Workspace** (your notebooks and files), **Catalog** (browse data), **SQL Editor**, **Jobs & Pipelines**, and **New → Notebook**.

### Step 2 — Create a volume and upload files (5 min)
1. Click **New → Notebook**. Name it `day01_first_look`. At the top, set the language to **SQL**. It attaches to **Serverless** compute automatically.
2. In the first cell, run:
   ```sql
   CREATE VOLUME IF NOT EXISTS workspace.default.raw
   COMMENT 'Landing zone for raw files';
   ```
3. Open **Catalog → workspace → default → Volumes → raw**, click **Upload to this volume**, and upload `wine-prices.csv`, `2024-01-15.csv` and `2024-01-16.csv` (from `I:\Learning\ai_engineering\01-data-engineering\databricks-course\data\`).
4. Back in the notebook, list the files:
   ```sql
   LIST '/Volumes/workspace/default/raw/';
   ```
   **Expected:** three rows (path, name, size). `wine-prices.csv` is about 15 MB.

### Step 3 — Query the file directly, without loading it (5 min)
`read_files` reads files in a volume and infers a schema:
```sql
SELECT * FROM read_files(
  '/Volumes/workspace/default/raw/wine-prices.csv',
  format => 'csv',
  header => true
) LIMIT 5;
```
Now check the row count and the inferred column types:
```sql
SELECT COUNT(*) FROM read_files('/Volumes/workspace/default/raw/wine-prices.csv',
                                format => 'csv', header => true);
-- Expected: 32780

DESCRIBE QUERY
SELECT * FROM read_files('/Volumes/workspace/default/raw/wine-prices.csv',
                         format => 'csv', header => true);
```
🔎 **Look closely at the type of `price`.** It should be a number, but you'll see `STRING`. Keep that in mind for step 5. (If your workspace shows `DOUBLE`, a default may have changed. Run step 5's check anyway: checking is the habit being taught.)

### Step 4 — Create your first table (4 min)
```sql
CREATE OR REPLACE TABLE workspace.default.wines_raw AS
SELECT * FROM read_files('/Volumes/workspace/default/raw/wine-prices.csv',
                         format => 'csv', header => true);

DESCRIBE DETAIL workspace.default.wines_raw;
```
In the `DESCRIBE DETAIL` output, find:
- `format` → **delta** (every table you create is Delta by default);
- `location` → a cloud storage path (this is where the files physically live);
- `numFiles` and `sizeInBytes`.

Open **Catalog → workspace → default → Tables → wines_raw** and explore the *Columns*, *Sample data*, *Details* and *History* tabs.

### Step 5 — Investigate the bug: why is `price` a STRING? (8 min)
A column inferred as STRING usually means *some* values aren't numbers. Find them:
```sql
SELECT name, price
FROM workspace.default.wines_raw
WHERE try_cast(price AS DOUBLE) IS NULL
LIMIT 5;
```
**Expected:** rows where `price` contains *text*, such as `" a partnership between importer Dan Philips"`.

Count them:
```sql
SELECT COUNT(*) AS broken_rows
FROM workspace.default.wines_raw
WHERE try_cast(price AS DOUBLE) IS NULL;
-- Expected: 2265
```

**Think before revealing:** text from the *notes* column has ended up in *price*. What could cause columns to shift on some rows but not others?

<details markdown="1"><summary>Explanation and fix</summary>

Open the CSV in a text editor and search for a note containing quotes. You'll find something like:
```
...,"""The aim of this project, a partnership between importer Dan Philips, renowned ..."",...
```
The file follows the CSV standard (RFC 4180): a field containing commas is wrapped in quotes, and **a quote inside a quoted field is written as two quotes (`""`)**. Spark's CSV reader, which `read_files` also uses, defaults to backslash (`\`) as the escape character, not `"`. When it meets `""`, it thinks the quoted field has ended. The commas inside the note then split it into extra fields, pushing note text into the `price` column. That happens only on the 2,265 rows whose notes contain quotes, which is why most rows look fine.

**Fix:** tell the reader that quotes are escaped by doubling them:
```sql
CREATE OR REPLACE TABLE workspace.default.wines_raw AS
SELECT * FROM read_files('/Volumes/workspace/default/raw/wine-prices.csv',
                         format => 'csv', header => true, escape => '"');

DESCRIBE TABLE workspace.default.wines_raw;      -- price is now DOUBLE
SELECT COUNT(*) FROM workspace.default.wines_raw
WHERE try_cast(price AS DOUBLE) IS NULL;          -- 0
```
**The lesson:** the first read "worked": no error, the correct row count. Silent corruption is more dangerous than a crash. That's why you check types and value distributions, not just row counts, every time you load a new source. (The course's own `bronze.py` uses `escape='"'` for exactly this reason.)
</details>

### Challenge (if you have time)
Using the fixed `wines_raw` table, answer with SQL:
1. How many distinct `variety` values are there, and how many rows have no variety?
2. What's the average, minimum and maximum price?
3. Which wine is the most expensive?
4. How many wine names appear more than once?
5. What's odd about the `grape` column?

<details markdown="1"><summary>Solutions (verified on this dataset)</summary>

```sql
-- 1
SELECT COUNT(DISTINCT variety) AS varieties, COUNT(*) - COUNT(variety) AS no_variety
FROM workspace.default.wines_raw;                       -- 8 varieties, 358 rows with no variety

-- 2
SELECT ROUND(AVG(price), 2), MIN(price), MAX(price)
FROM workspace.default.wines_raw;                       -- 55.45, 9.0, 799.44

-- 3
SELECT name, price FROM workspace.default.wines_raw
ORDER BY price DESC LIMIT 1;                            -- Gramona III Lustros 2005, 799.44

-- 4
SELECT COUNT(*) FROM (
  SELECT name FROM workspace.default.wines_raw GROUP BY name HAVING COUNT(*) > 1
);                                                      -- 51 names (54 extra rows)

-- 5
SELECT COUNT(*) - COUNT(grape) AS grape_nulls, COUNT(*) AS total
FROM workspace.default.wines_raw;                       -- 32780 of 32780: the column is completely empty
```
Each of these is a real data-quality finding you'll deal with in later days: missing categories (1), duplicates (4), and useless columns to drop (5).
</details>

### Optional: explore the samples
```sql
SHOW TABLES IN samples.nyctaxi;
SELECT * FROM samples.nyctaxi.trips LIMIT 10;
```

---

## 🎯 Interview questions (10 min)

Answer each aloud in under a minute, then reveal the model answer.

### 🟢 Easy

**E1. What is a lakehouse?**
<details markdown="1"><summary>Model answer</summary>

A lakehouse stores data once, in open file formats in cheap cloud object storage (like a data lake), and adds a table format with a transaction log, such as Delta Lake, which gives warehouse features: ACID transactions, updates and MERGE, schema enforcement, time travel, governance and fast SQL. That lets BI, data engineering and ML all work on the same copy of the data instead of copying between a lake and a warehouse.
</details>

**E2. What is a volume in Unity Catalog, and how is it different from a table?**
<details markdown="1"><summary>Model answer</summary>

A volume is governed storage for **files** (CSV, JSON, images, PDFs), addressed by a path like `/Volumes/catalog/schema/volume/file.csv`. A table holds structured rows and columns with a schema. Volumes are typically the landing zone for raw files before they're loaded into tables, and access to both is controlled by Unity Catalog permissions.
</details>

**E3. Explain the three-level namespace.**
<details markdown="1"><summary>Model answer</summary>

`catalog.schema.object`. A catalog is the top-level container, often an environment or business unit (`prod`). A schema groups related objects (`sales` or `silver`). Objects are tables, views, volumes, functions and models. Example: `prod.sales.orders`. Permissions can be granted at each level and are inherited downwards.
</details>

### 🟡 Medium

**M1. Managed vs external tables: what's the difference, and which would you use?**
<details markdown="1"><summary>Model answer</summary>

For a **managed** table, Unity Catalog controls the storage location, and dropping the table deletes the data files too. For an **external** table, you specify a storage path (a registered external location); dropping it removes only the metadata, and the files stay. I default to managed tables: they're simpler to govern, Databricks can optimise them automatically, and a dropped managed table can be recovered with `UNDROP` within the retention period. I'd use external tables when other systems need to read the files directly at a known path, or when registering data that already exists and shouldn't be moved.
</details>

**M2. What are the control plane and compute plane in Databricks?**
<details markdown="1"><summary>Model answer</summary>

The control plane is the Databricks-managed backend: the web UI, notebooks, job scheduler, and Unity Catalog's metadata and permissions. The compute plane is where data is actually processed. With classic compute, clusters run in the customer's own cloud account; with serverless, they run in Databricks' account and start in seconds. The data itself sits in cloud object storage. Separating them lets storage and compute scale independently and keeps data in the customer's storage.
</details>

**M3. Why might you choose a lakehouse over a traditional data warehouse for a new platform?**
<details markdown="1"><summary>Model answer</summary>

Four reasons: (1) **one copy of the data** for BI, ML and AI, instead of copying between a lake and a warehouse; (2) **open formats** (Delta/Parquet), so there's no lock-in and other engines can read them; (3) **all data types**, including semi-structured and unstructured data like JSON logs and documents; (4) **cost**, since storage is cheap object storage and compute scales independently. The trade-off is that you need discipline around file layout, governance and table maintenance. A warehouse can still be simpler for a small, purely BI workload.
</details>

### 🔴 Hard

**H1. What exactly makes Delta Lake "transactional" if the data is just Parquet files in object storage?**
<details markdown="1"><summary>Model answer</summary>

The `_delta_log` folder. Each write adds a new numbered JSON commit file listing which Parquet files were **added** and **removed**. A reader builds the table's current state by replaying the log (with periodic checkpoint files summarising it), so it only sees files from completed commits. A crashed job never writes its commit file, which makes its partial files invisible: that's **atomicity**. Concurrent writers use **optimistic concurrency**: each tries to write the next version number, and if two writers conflict on the same data, one fails and retries. That gives isolation. Old versions stay readable until VACUUM removes their files, which is how time travel works. (Day 5 and Week 5 go deeper.)
</details>

**H2. A colleague says: "Our data is in Databricks, so if Databricks goes down we lose access to it." Is that right?**
<details markdown="1"><summary>Model answer</summary>

Partly. The data files themselves live in cloud object storage, as Parquet plus Delta logs, in an open format. If the Databricks control plane were unavailable, the files would still exist, and other engines that read Delta (Spark outside Databricks, DuckDB, Trino, or Iceberg readers via UniForm) could read them. What you'd lose temporarily is Databricks compute, the UI, jobs and Unity Catalog's permission enforcement. That's a practical advantage of open table formats over proprietary warehouse storage. One caveat: for managed tables you'd need storage-level access to the location, which is normally controlled through UC.
</details>

### 🧩 Tricky scenario

**T1. A new CSV source loads with no errors and the right row count, but a week later finance says average prices on the dashboard are wrong. What could have happened, and how would you have caught it on day one?**
<details markdown="1"><summary>Model answer</summary>

A silent parsing problem, exactly what you saw in today's hands-on. A quoting or escape mismatch (or a delimiter inside a field) shifts columns on *some* rows. The load succeeds and the row count is correct, but values land in the wrong columns; when cast to numbers, they become NULL or garbage. Averages are then computed over a subset of rows, or over wrong values.

To catch it on day one: (1) check **inferred types**, since a numeric column inferred as STRING is a red flag; (2) profile values: `COUNT(*) WHERE try_cast(price AS DOUBLE) IS NULL`, plus min, max and distinct counts; (3) use an **explicit schema** with a bad-record setting (rescued data or a corrupt-record column), so bad rows are captured rather than silently nulled; (4) **reconcile** a key total against the source system. To fix it here: `escape => '"'` for RFC 4180 CSVs.
</details>

---

## 🎯 Interview drill+ (extra practice)
**How to use:** in today's 10-minute interview slot, do the questions above plus **any 3** from here. Finish the rest on Day 7 or in the Week 14 interview sprint. Say each answer out loud before opening it. In a real interview, *how you reason* scores as much as the final answer.

**What interviewers are really testing today:** whether you understand *where data lives and who controls it* (storage vs metadata vs compute), and whether you notice silent data problems instead of trusting 'no errors'.

### 🧩 Tricky scenarios
**S1. Someone dropped a production table 2 hours ago. What happens to the data, and how do you recover? Does it matter whether it was managed or external?**
<details markdown="1"><summary>Model answer</summary>

**Managed table (Unity Catalog):** the data is removed with the table, but UC keeps dropped managed tables recoverable for a limited window (7 days): run `UNDROP TABLE catalog.schema.table` (`SHOW TABLES DROPPED IN schema` lists candidates). After that window the files are purged.
**External table:** `DROP` removes only the metadata; the files remain at the external location, so you recreate the table over the same path (`CREATE TABLE … LOCATION '…'`) and the Delta log brings back its full history.
**Interview bonus:** prevention: restrict `MANAGE`/ownership on prod schemas, run prod changes via CI/CD under a service principal, not personal accounts.

</details>

**S2. An analyst can see a table in Catalog Explorer but `SELECT` fails with PERMISSION_DENIED. Why?**
<details markdown="1"><summary>Model answer</summary>

Reading needs privileges on the **whole path**: `USE CATALOG` on the catalog, `USE SCHEMA` on the schema, and `SELECT` on the table. Seeing the name only requires metadata visibility (e.g. `BROWSE`). The usual miss is a `SELECT` grant without `USE SCHEMA`/`USE CATALOG`. Best practice: grant to **groups**, not individuals, and grant at schema level where appropriate (privileges inherit downwards).

</details>

**S3. A notebook query `SELECT * FROM default.wines` works for you but fails in a scheduled job with TABLE_OR_VIEW_NOT_FOUND. Same table, same code. What's going on?**
<details markdown="1"><summary>Model answer</summary>

Two-level names resolve against the **current catalog**, which can differ between your interactive session and the job (workspace default catalog, the job's settings, or a `USE CATALOG` run earlier in your notebook). Fix: **always use three-level names** (`workspace.default.wines`) in pipeline code, or set the catalog explicitly at the start of the job. Also check the job's run-as identity has the grants.

</details>

**S4. Raw files from a vendor arrive in a cloud storage path that dozens of people can read directly with storage keys. Security asks you to govern access. What do you propose?**
<details markdown="1"><summary>Model answer</summary>

Bring the path under Unity Catalog: create a **storage credential** (e.g. an Azure managed identity via an access connector) and an **external location** or a **volume** on that path, grant `READ VOLUME`/`READ FILES` to the groups that need it, then **remove direct storage access** (rotate keys, remove broad IAM roles). Now access is granted, audited (`system.access.audit`) and visible in lineage. Governance that can be bypassed at the storage layer isn't governance.

</details>

### 🔍 Predict the output / spot the problem
**P1. Which of these creates a managed table and which an external one? `CREATE TABLE a AS SELECT …` and `CREATE TABLE b (…) LOCATION 'abfss://raw@acct.dfs.core.windows.net/b'`**
<details markdown="1"><summary>Model answer</summary>

`a` is **managed**: UC chooses and owns the storage location; dropping it deletes the data (after the recovery window). `b` is **external**: you specified the location; dropping it leaves the files. Databricks recommends managed tables by default (UC can optimise them automatically); external when other systems must own or read those files.

</details>

**P2. Spot the problem: `spark.read.csv('/Volumes/workspace/default/raw/wine-prices.csv', header=True, inferSchema=True)` on a file whose notes contain text like `""crisp"" finish`.**
<details markdown="1"><summary>Model answer</summary>

The file uses **RFC 4180 doubled quotes** to escape quotes inside fields, but Spark's CSV reader defaults to backslash as the escape character. Rows with doubled quotes get split in the wrong places and **columns shift**: `price` ends up holding text, so it's inferred as STRING or becomes NULL under an explicit schema. Fix: `.option("escape", '"')`. Second issue: `inferSchema=True` reads the data an extra time and guesses types; production loads should use an explicit schema.

</details>

**P3. A colleague says: "I'll just upload the CSVs to DBFS root, it's simpler." What do you say?**
<details markdown="1"><summary>Model answer</summary>

Storing data in the DBFS root isn't recommended: it isn't governed by Unity Catalog grants, so anyone in the workspace can typically reach it, and it isn't auditable per object. Use a **UC volume** for files (`/Volumes/catalog/schema/volume/…`): same simplicity, plus permissions, lineage and audit.

</details>

### 🔗 Follow-up chain (an interviewer keeps digging)
**F1. Level 1: "Where is your data physically stored in Databricks?" → Level 2: "So who can read those files without going through Databricks?" → Level 3: "How would you prove who read a sensitive table last month?"**
<details markdown="1"><summary>Model answer</summary>

**L1:** in cloud object storage in *your* cloud account (ADLS Gen2 on Azure), as Parquet data files plus the Delta transaction log. Databricks compute reads and writes it; the control plane holds metadata, not your table data.
**L2:** anyone with storage-level permissions (account keys, SAS tokens, broad RBAC roles) can bypass UC. So you lock storage down to the UC access connector's managed identity and route all access through UC.
**L3:** query the audit system table (`system.access.audit`) for actions on that table, filtered by date, and use lineage (`system.access.table_lineage`) to see which jobs/notebooks read it. This works only because access was forced through UC in L2.

</details>

### ⚡ Rapid-fire (answer in one breath, then click)

**R1. What's the top-level container in Unity Catalog?**
<details markdown="1"><summary>Answer</summary>The **metastore** (one per region per account), then catalog → schema → table/view/volume/function/model.</details>

**R2. Delta vs plain Parquet in one line?**
<details markdown="1"><summary>Answer</summary>Delta = Parquet files + a transaction log that adds ACID commits, versioning, schema enforcement and MERGE/UPDATE/DELETE.</details>

**R3. Why separate catalogs per environment (dev/test/prod)?**
<details markdown="1"><summary>Answer</summary>Isolation and simple permissions: the same code points at a different catalog per environment; prod grants stay tight.</details>

**R4. Volume vs external location?**
<details markdown="1"><summary>Answer</summary>An external location authorises a storage path for UC; a volume is a governed object inside a schema that exposes files under `/Volumes/…` paths. Volumes are what users usually read and write.</details>

**R5. What does 'serverless' mean in Databricks?**
<details markdown="1"><summary>Answer</summary>Databricks manages the compute in its account; it starts in seconds, scales automatically and bills per use. No cluster to configure.</details>

## 🏗️ System design (10 min): SD-01 part 1
Read **Monday — WHY: the business problem** of [SD-01: nightly sales from 400 stores](../../system-design/SD-01-retail-pos-nightly-batch.md#-monday--why-the-business-problem-10-min). Guess first, then read.

## 📌 Key takeaways
1. A lakehouse = **open files in object storage + a transactional table format** (Delta), so BI, ML and AI share one governed copy of the data.
2. Databricks = **control plane** (UI, jobs, Unity Catalog) + **compute plane** (serverless or classic). Data lives in **cloud object storage**.
3. Unity Catalog organises everything as **catalog.schema.object**, and governs tables *and* files (volumes).
4. Every table you create is **Delta** by default; managed tables are the default choice.
5. A load with no errors can still be **silently wrong**: always check types and values, not just row counts.

## ✅ Checklist
- [ ] Free Edition workspace created
- [ ] Volume `workspace.default.raw` holds the 3 CSV files
- [ ] `wines_raw` table created **with** `escape => '"'`, and `price` is numeric
- [ ] Answered the 5 challenge questions
- [ ] Answered the 8 interview questions aloud
- [ ] Logged today in [progress.csv](../../progress.csv)

## 🔗 Go deeper
- Concepts guide: [storage and Delta](../../../01-data-engineering/interview-prep/01-concepts-cheatsheet.md#2-storage-how-data-is-kept) · Question bank: [C6 lake vs warehouse](../../../01-data-engineering/interview-prep/questions/C-pipeline-design.md), [F1 Delta vs Parquet](../../../01-data-engineering/interview-prep/questions/F-delta.md), [F4 managed vs external](../../../01-data-engineering/interview-prep/questions/F-delta.md)
- Your course material: `I:\Learning\Databricks-Certified-Data-Engineer-Associate\3. What+is+Databricks.pdf` and `1- Databricks Lakehouse Platform\`
- Databricks docs: "What is a data lakehouse?", "What is Unity Catalog?", "What are Unity Catalog volumes?"

**Tomorrow:** how Spark actually runs your code: driver, executors, partitions and lazy evaluation. [Day 2 →](day-002-how-spark-works.md)
