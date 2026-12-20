# 🏗️ SD-01 — Retail chain: nightly sales from 400 stores into a lakehouse

| | |
|---|---|
| **Week** | 1 (matches: lakehouse, Spark, Delta, medallion) |
| **Industry** | Retail / grocery chain |
| **Pipeline type** | Batch file ingestion, daily |
| **The nuance this week teaches** | A file is a *version of a store-day*, not a pile of rows. Corrected and late files must **replace** data, not add to it. |
| **Time** | ~10 min a day, Mon–Fri · ~20 min build on Saturday · 10 min defence on Sunday |

[← System design home](README.md) · [Curriculum home](../README.md)

**How to use this:** read one part per day (they're marked 📅). Before reading each part, spend one minute guessing what it will say; interviewers reward people who reason, not people who recall.

---

## 📅 Monday — WHY: the business problem (10 min)

**The company.** "FreshKart", a grocery chain with **400 stores** across Maharashtra, Karnataka and Gujarat. Each store's point-of-sale (POS) system writes the day's sales to a CSV after the store closes, and uploads it overnight.

**Who needs the data, and for what:**

| Stakeholder | Needs | By when | What happens if it's wrong or late |
|---|---|---|---|
| Regional managers | Yesterday's sales by store and category | **8:00 AM** daily | They walk into the morning call blind |
| Replenishment team | Units sold per SKU per store | 9:00 AM | Wrong reorders: empty shelves or rotting stock |
| Finance | Sales that **match the store's own till totals** | Month-end, but checked daily | Audit findings; revenue restated |
| Category managers | Trends, promotions | Weekly | Bad promo decisions (slower damage) |

**Why it's hard (the real-world mess):**
1. Stores upload between 11 PM and 6 AM, and **some are late**: bad network, a closed manager's laptop. A few arrive the next afternoon.
2. Stores sometimes **re-send a corrected file** for a past day (a cashier voided a wrong bill; returns posted late).
3. Uploads can be **interrupted**, leaving a half-written file.
4. Each store's POS vendor version differs slightly, so columns occasionally change.
5. Finance trusts the **till total**, not your dashboard. If they disagree, you're wrong until proven otherwise.

**The one sentence to remember:** the goal isn't "load CSVs"; it's "publish a *trustworthy* picture of yesterday by 8 AM, and *fix it correctly* when the truth changes."

> **Interview habit:** always start a design answer with *who uses the data, by when, and what a wrong number costs*. It decides every later trade-off (freshness vs completeness, cost vs latency).

---

## 📅 Tuesday — WHAT: requirements and numbers (10 min)

### Functional requirements
- Ingest one sales file per store per business day, plus a small **manifest** (line count and total amount) that the POS writes **after** the sales file.
- Produce: clean line-level sales (Silver), daily store × category sales (Gold), and SKU × store units (Gold).
- Handle **late** files (recompute that day) and **corrected** files (replace that store-day).
- Flag **missing stores** instead of silently showing lower sales.

### Non-functional requirements
| Requirement | Target |
|---|---|
| Freshness | Gold ready by **8:00 AM** for files that arrived by 6:00 AM |
| Correctness | Silver totals per store-day **equal the manifest totals** exactly (money uses DECIMAL, never DOUBLE) |
| Idempotency | Re-running any day, any number of times, gives the same result |
| Completeness visibility | Dashboard shows "**392 / 400 stores reported**" for each day |
| Auditability | Every row traceable to its source file; past versions recoverable |
| Cost | Small: a few dollars a day at most |

### Back-of-the-envelope sizing (always do this out loud)
- 400 stores × ~5,000 line items per day = **~2 million rows/day**.
- ~150 bytes per row as CSV → **~300 MB/day**, ~110 GB/year raw. As Delta/Parquet, roughly 5–10× smaller.
- Gold daily store × category: 400 stores × ~40 categories = **16,000 rows/day**. Tiny.

**What the numbers tell you:** this is *small data*. One modest cluster (or serverless) handles a day in minutes. The difficulty is **correctness and operations**, not scale. Saying this in an interview shows judgement: you won't propose Kafka and 50 nodes for 300 MB a day.

---

## 📅 Wednesday — HOW: the architecture (10 min)

```mermaid
flowchart LR
  subgraph Stores["400 stores"]
    POS["POS writes<br/>sales.csv + manifest.csv"]
  end
  POS -->|"SFTP / AzCopy upload"| LAND["ADLS landing<br/>/pos/business_date=…/store=…/"]
  LAND --> BRZ["🥉 Bronze<br/>raw rows as strings<br/>+ file path, arrival time"]
  BRZ --> SLV["🥈 Silver<br/>typed, deduped<br/>REPLACE per store-day"]
  SLV --> REC{"Reconcile vs<br/>manifest"}
  REC -->|match| GLD["🥇 Gold<br/>store × category,<br/>SKU × store"]
  REC -->|mismatch| QUAR["Quarantine +<br/>alert"]
  CTRL[("Control table<br/>expected vs received<br/>per store-day")] -.-> GLD
  GLD --> BI["Power BI / Databricks SQL<br/>8 AM dashboard"]
  JOB["Lakeflow Job<br/>06:00 main run<br/>+ 10:00, 14:00 catch-up runs"] -.-> BRZ
```

**Component by component: what it is and why it's there**

| Layer | What | Why this choice |
|---|---|---|
| **Landing (ADLS)** | Files land in a folder per business date and store. Never modified. | Immutable raw copy = you can always reprocess. Folder layout encodes the *business date*, so the data says which day it belongs to, not when it arrived. |
| **Manifest** | Written *after* the sales file: `store_id, business_date, line_count, total_amount` | A **completion marker** (don't read a half-uploaded file) *and* a **reconciliation target** (prove totals match). |
| **Bronze** | Append raw rows, all columns as STRING, plus `_metadata.file_path` and arrival time | Never lose data to a type error; keep lineage to the exact file version. |
| **Silver** | Typed (DECIMAL money), deduplicated, **one current version per store-day** via `replaceWhere` | A corrected file must *replace* that store-day. Appending would double-count. |
| **Reconciliation** | Silver sums vs manifest per store-day | Finance trusts till totals; you prove you match before publishing. |
| **Control table** | Expected stores × date, with received / reconciled flags | Turns "missing data" into a visible fact ("8 stores missing") instead of a silent dip. |
| **Gold** | Aggregates, recomputed **only for affected dates** | Cheap, and late or corrected files automatically fix past days. |
| **Job** | Main 06:00 run, plus catch-up runs at 10:00 and 14:00 | Meets the 8 AM SLA for most stores; late stores get folded in the same day. |

**The data flow for one file, in words:** store S123's file for 5 Jan lands → its manifest arrives → the job sees a new manifest → Bronze appends the raw rows → Silver *replaces* store S123 / 5 Jan with the typed, deduplicated rows → reconciliation compares to the manifest → if it matches, Gold recomputes 5 Jan and the control table marks S123 as reported.

---

## 📅 Thursday — NUANCES: the tricky details (10 min)

### Nuance 1: a corrected file is a *new version*, not *more rows*
If S123 re-sends 5 Jan with one bill voided, appending gives you the old rows **plus** the new rows: double sales. The unit of truth is the **store-day**.
- **Fix:** overwrite exactly that slice: `replaceWhere "store_id = 'S123' AND business_date = '2026-01-05'"`.
- Delta then guarantees the replace is atomic: readers see the old version or the new one, never half of each.

### Nuance 2: three different "dates"
| Date | Example | Use it for |
|---|---|---|
| **Business date** (when the sale happened) | 5 Jan | Partitioning, reporting, replace keys |
| **File arrival date** | 6 Jan, 02:14 | Monitoring lateness |
| **Processing time** | 6 Jan, 06:03 | Debugging, lineage |

The classic bug: partitioning or filtering by **arrival date**, so a late file for 5 Jan gets reported under 6 Jan and *both* days are wrong.

### Nuance 3: don't read a file that's still being written
A 300 KB file read mid-upload looks perfectly valid, just shorter. Solutions, best first:
1. **Manifest or `_SUCCESS` marker written last:** process a store-day only when its manifest exists.
2. Upload to a temp name, then rename (rename is atomic on ADLS with the hierarchical namespace).
3. "File unchanged for N minutes" heuristics: fragile; avoid.

### Nuance 4: wait for completeness, or publish on time?
At 8 AM, 392 of 400 stores are in. Options:
- **Wait for all 400:** never on time; one broken store blocks the whole chain.
- **Publish 392 silently:** looks like an 8-store sales drop. Managers panic, or worse, don't notice.
- ✅ **Publish with a completeness flag:** "392/400 stores; missing: S017, S088…", then auto-refresh when the late files arrive.

That's a *product* decision as much as an engineering one; good engineers surface it to stakeholders.

### Nuance 5: returns, voids and negative lines are real data
Returns show up as negative quantity and amount. Quality rules like `amount > 0` would **quarantine legitimate returns** and overstate net sales. The rule must be domain-aware (`amount <> 0`, and `qty < 0` only allowed with a return type).

### Nuance 6: recompute Gold incrementally, but completely for that day
When a late or corrected file touches 5 Jan, recompute **all of 5 Jan** in Gold (`replaceWhere business_date = '2026-01-05'`), not "add this store's numbers". Re-aggregating one day is cheap (16,000 output rows) and removes a whole class of drift bugs.

---

## 📅 Friday — FAILURE MODES, TRADE-OFFS, COST (10 min)

### What breaks, and what the design does about it
| Failure | Symptom | Defence in this design |
|---|---|---|
| Half-uploaded file | Lower sales for one store, no error | Process only after the manifest; reconciliation catches mismatches |
| Corrected file re-sent | Double sales for that store-day | `replaceWhere` per store-day |
| Same file uploaded twice | Duplicates | Replace semantics + dedupe on `(store_id, business_date, receipt_id, line_no)` |
| Job re-run after a crash | Duplicates in naive pipelines | Every step is a replace of a known slice → idempotent |
| Store never uploads | Silent dip in sales | Control table: expected vs received; alert after the 10:00 run |
| POS vendor adds a column | Read failures or silently dropped data | Bronze keeps everything as strings; Silver uses an explicit schema; new columns raise a review, not a crash |
| Wrong data published, discovered later | Bad decisions | Delta time travel to compare/restore; re-run the day |
| Money as DOUBLE | Totals off by paise; finance mismatch | DECIMAL(12,2) end to end |

### Trade-offs you should be able to argue both ways
| Decision | Option A | Option B | This design picks |
|---|---|---|---|
| How to apply a store-day | `replaceWhere` overwrite | `MERGE` on line keys | **replaceWhere.** The file *is* the full truth for that store-day, so rows missing from the new file must disappear. A MERGE wouldn't delete them unless you add `WHEN NOT MATCHED BY SOURCE … DELETE`, scoped carefully to that store-day. |
| Detecting new files | List folders / control table (batch) | Auto Loader (incremental) | **Batch now; Auto Loader in Week 6.** At 800 files/day either works. Auto Loader scales better and tracks processed files for you. |
| Table layout | Partition by `business_date` | Liquid clustering on `(business_date, store_id)` | **Liquid clustering** on new tables (Databricks' current recommendation); date partitioning is still fine at this size. |
| Freshness vs completeness | Wait | Publish with a flag | **Publish with a flag** + catch-up runs |
| Compute | All-purpose cluster | Jobs compute / serverless jobs | **Jobs compute or serverless:** cheaper, nothing left running |

### Cost, roughly
~300 MB/day of input; a full day's run takes a few minutes on a small job cluster or serverless. Three runs a day ≈ **well under $1/day** at list prices. Storage: ~110 GB/year raw, much less as Delta. The expensive mistake here isn't compute; it's a **wrong number in front of finance**.

---

## 📅 Saturday — BUILD A SLICE (~20 min, Free Edition)

You'll prove nuances 1 and 4 for yourself: **append double-counts a corrected file; `replaceWhere` doesn't**, and a control table exposes a missing store. Use the volume from Day 1 (`/Volumes/workspace/default/raw/`).

### Cell 1: simulate the landing zone (3 stores, 2 days; S003 is late for 6 Jan)
```python
base = "/Volumes/workspace/default/raw/pos_landing"
hdr = "receipt_id,line_no,sku,category,qty,amount\n"
files = {
  "2026-01-05/S001.csv": hdr + "R1,1,MILK1L,dairy,2,120.00\nR1,2,BREAD,bakery,1,45.00\nR2,1,RICE5KG,staples,1,520.00\n",
  "2026-01-05/S002.csv": hdr + "R1,1,OIL1L,grocery,1,180.00\nR2,1,SOAP,personal,3,90.00\n",
  "2026-01-05/S003.csv": hdr + "R1,1,MILK1L,dairy,1,60.00\nR1,2,EGGS12,dairy,1,84.00\n",
  "2026-01-06/S001.csv": hdr + "R1,1,BREAD,bakery,2,90.00\n",
  "2026-01-06/S002.csv": hdr + "R1,1,RICE5KG,staples,1,520.00\nR1,2,MILK1L,dairy,1,60.00\n",
}
for rel, content in files.items():
    dbutils.fs.put(f"{base}/{rel}", content, True)

# Manifests: what each store's till says (written after the sales file)
dbutils.fs.put(f"{base}/manifest.csv",
  "store_id,business_date,line_count,total_amount\n"
  "S001,2026-01-05,3,685.00\nS002,2026-01-05,2,270.00\nS003,2026-01-05,2,144.00\n"
  "S001,2026-01-06,1,90.00\nS002,2026-01-06,2,580.00\n", True)
```

### Cell 2: a Silver table and two loaders (naive vs correct)
```python
from pyspark.sql import functions as F

spark.sql("""
  CREATE OR REPLACE TABLE workspace.default.pos_sales_silver (
    receipt_id STRING, line_no INT, sku STRING, category STRING,
    qty INT, amount DECIMAL(12,2), store_id STRING, business_date DATE,
    _source_file STRING, _ingested_at TIMESTAMP)
""")
schema = "receipt_id STRING, line_no INT, sku STRING, category STRING, qty INT, amount DECIMAL(12,2)"

def read_store_day(d, s):
    return (spark.read.csv(f"{base}/{d}/{s}.csv", header=True, schema=schema)
              .withColumn("store_id", F.lit(s))
              .withColumn("business_date", F.lit(d).cast("date"))
              .withColumn("_source_file", F.col("_metadata.file_path"))
              .withColumn("_ingested_at", F.current_timestamp()))

def load_naive(d, s):          # ❌ append
    read_store_day(d, s).write.mode("append").saveAsTable("workspace.default.pos_sales_silver")

def load_store_day(d, s):      # ✅ replace exactly this store-day, atomically
    (read_store_day(d, s)
       .dropDuplicates(["receipt_id", "line_no"])
       .write.mode("overwrite")
       .option("replaceWhere", f"store_id = '{s}' AND business_date = DATE'{d}'")
       .saveAsTable("workspace.default.pos_sales_silver"))

for d, s in [("2026-01-05","S001"),("2026-01-05","S002"),("2026-01-05","S003"),
             ("2026-01-06","S001"),("2026-01-06","S002")]:
    load_store_day(d, s)

spark.sql("SELECT count(*) AS rows, sum(amount) AS total FROM workspace.default.pos_sales_silver").show()
```
**Expect:** `rows = 10`, `total = 1769.00`.

### Cell 3: S002 re-sends 5 Jan (soap qty was 3, should be 2)
```python
dbutils.fs.put(f"{base}/2026-01-05/S002.csv",
               hdr + "R1,1,OIL1L,grocery,1,180.00\nR2,1,SOAP,personal,2,60.00\n", True)
# its new manifest says: 2 lines, 240.00

load_naive("2026-01-05", "S002")       # try the wrong way first
spark.sql("""SELECT count(*) rows, sum(amount) total FROM workspace.default.pos_sales_silver
             WHERE store_id='S002' AND business_date='2026-01-05'""").show()
```
**Expect:** `rows = 4`, `total = 510.00`. The old *and* new rows: the double-count bug.

```python
load_store_day("2026-01-05", "S002")   # the right way
spark.sql("""SELECT count(*) rows, sum(amount) total FROM workspace.default.pos_sales_silver
             WHERE store_id='S002' AND business_date='2026-01-05'""").show()
```
**Expect:** `rows = 2`, `total = 240.00`. The replace also cleaned up the naive duplicates, because it rewrites the whole slice. Run the cell again: still 2 and 240.00. That's idempotency.

### Cell 4: completeness, the control table idea
```sql
%sql
WITH expected AS (
  SELECT s.store_id, d.business_date
  FROM (VALUES ('S001'),('S002'),('S003')) AS s(store_id)
  CROSS JOIN (VALUES (DATE'2026-01-05'),(DATE'2026-01-06')) AS d(business_date)
),
received AS (
  SELECT DISTINCT store_id, business_date FROM workspace.default.pos_sales_silver
)
SELECT e.business_date,
       count(r.store_id)                                   AS stores_reported,
       count(*)                                            AS stores_expected,
       array_sort(collect_list(CASE WHEN r.store_id IS NULL THEN e.store_id END)) AS missing
FROM expected e LEFT JOIN received r USING (store_id, business_date)
GROUP BY e.business_date ORDER BY 1
```
**Expect:** 5 Jan → 3 / 3, missing `[]`; 6 Jan → 2 / 3, missing `[S003]`.
(`collect_list` skips NULLs, so only missing stores are collected.)

### Cell 5 (stretch): the late file arrives, then reconcile
```python
dbutils.fs.put(f"{base}/2026-01-06/S003.csv", hdr + "R1,1,EGGS12,dairy,2,168.00\n", True)
load_store_day("2026-01-06", "S003")
```
Re-run Cell 4: 6 Jan is now 3 / 3. Then write the reconciliation yourself: group Silver by `store_id, business_date` and compare `count(*)` and `sum(amount)` with `manifest.csv` (update the S002 / 5 Jan manifest row to `2, 240.00`, and add `S003,2026-01-06,1,168.00`). Every row should match.

**Write down (2 min):** one sentence each on *why append failed* and *why the replace is safe to run twice*. That's your answer for Sunday.

---

## 📅 Sunday — DEFEND IT: mock design interview (10 min, during Day 7)

Set a timer. Answer out loud, or write bullet points, **without looking above**. Then check against the hints.

**Prompt:** *"Design a pipeline that gives regional managers yesterday's sales for 400 stores by 8 AM. Stores upload CSVs overnight."*

**Spend 2 min** on users / SLA / sizing, **4 min** on architecture, **4 min** on the follow-ups below.

| Interviewer follow-up | What a strong answer includes |
|---|---|
| "A store re-sends yesterday's file. What happens?" | Store-day is the unit of truth; `replaceWhere` that slice; atomic; Gold recomputes that day |
| "How do you know a file is complete?" | Manifest / `_SUCCESS` written last; reconcile line count and total |
| "8 stores are missing at 8 AM. Do you wait?" | Publish with a completeness flag, catch-up runs, alert on stores still missing; this is a stakeholder decision |
| "Your job crashed halfway and was re-run. Any duplicates?" | No: every write replaces a known slice; idempotent by design |
| "Why not MERGE?" | The file is the complete truth for the slice; MERGE won't delete lines removed in the correction unless you add a scoped `NOT MATCHED BY SOURCE DELETE` |
| "How would this change at 40,000 stores?" | ~200M rows/day: Auto Loader with file notification, liquid clustering, parallel store-day processing, maybe streaming with `availableNow` triggers; the replace-per-slice logic stays |
| "Finance says your total is ₹12 off." | Reconciliation per store-day shows which store/day; check DOUBLE vs DECIMAL, returns filtered by a bad quality rule, a half-file read before its manifest |

### Self-score (0–2 each, 10 max)
1. Started from users, SLA and sizing (not tools)
2. Identified the store-day as the replace unit
3. Handled file completeness (manifest/marker)
4. Handled missing/late stores explicitly
5. Explained idempotency and reconciliation

**8+** you're interview-ready on this pattern · **5–7** re-read Thursday · **<5** redo Saturday's build.

---

## 🎯 Interview questions on this pattern

### 🟢 Easy
**E1. Why keep a raw Bronze copy if Silver is the clean version?**
<details markdown="1"><summary>Model answer</summary>So you can always reprocess: when a bug in Silver logic is found, or business rules change, you rebuild from Bronze without asking 400 stores to re-send files. Bronze also gives lineage to the exact source file.</details>

**E2. Why DECIMAL and not DOUBLE for money?**
<details markdown="1"><summary>Model answer</summary>DOUBLE is binary floating point and can't represent values like 0.10 exactly, so sums drift by tiny amounts. DECIMAL(p,s) stores exact base-10 values, so totals match the till to the paisa.</details>

### 🟡 Medium
**M1. What does "idempotent pipeline" mean, and how do you make a daily file load idempotent?**
<details markdown="1"><summary>Model answer</summary>Running it once or many times for the same input produces the same result. Make each write replace a deterministic slice (here, store-day with `replaceWhere`, or a MERGE on natural keys), deduplicate within the input, and derive everything from the input itself rather than from "now". Appends are not idempotent.</details>

**M2. Business date vs ingestion date: which do you partition or cluster by, and why?**
<details markdown="1"><summary>Model answer</summary>Business (event) date, because that's how data is queried and how corrections are scoped. Ingestion date is kept as a column for monitoring and debugging. Partitioning by ingestion date puts late data under the wrong day and makes replaces span many partitions.</details>

### 🔴 Hard
**H1. A corrected file removes 3 lines that existed in the original. Compare `replaceWhere` and `MERGE` for applying it.**
<details markdown="1"><summary>Model answer</summary>`replaceWhere` overwrites the store-day slice atomically, so removed lines disappear automatically, and Delta checks that every written row matches the predicate. A plain MERGE upserts matching keys but leaves the 3 removed lines behind. You'd need `WHEN NOT MATCHED BY SOURCE AND target.store_id = … AND target.business_date = … THEN DELETE`, and the scoping must be right or you delete other stores' data. When the file is the complete truth for a slice, replacing is simpler and safer; MERGE fits when the source is a partial change feed.</details>

### 🧩 Tricky scenario
**T1. Monday's dashboard shows Pune region sales down 18%. Nothing failed. Walk through your investigation.**
<details markdown="1"><summary>Model answer</summary>(1) Check completeness first: how many Pune stores reported for that day? A few missing stores look exactly like a sales drop. (2) Check for half-read files: Silver vs manifest reconciliation per store-day. (3) Check quality rules: did a new rule quarantine rows (e.g. returns, or a new POS column format)? Look at quarantine counts by store. (4) Check dates: did late files land under the wrong business date? (5) Compare with the same weekday last week, and with Delta time travel versions of Gold to see when the number changed. Only after ruling out data issues, tell the business it's a real drop. Prevention: a completeness flag on the dashboard and alerts on reconciliation mismatches.</details>

---

**Patterns you now own:** store-day replace · manifest as completion marker · business vs arrival date · completeness flag · reconcile before publish.
**Next week:** [SD-02, food-delivery clickstream JSON](README.md#catalog), where the data itself keeps changing shape.
