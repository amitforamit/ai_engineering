# ☁️ Azure Lab A0 — Workspace setup and budget guardrails

| | |
|---|---|
| **When** | Week 1, once, any day (or the weekend). About 30–40 min |
| **Cost** | ~$0–0.50 (one short cluster start to test the policy) |
| **You'll need** | Azure subscription access; an Azure Databricks workspace (Premium tier), or rights to create one |
| **By the end you have** | A $10 monthly budget with alerts · a cost-safe cluster policy · tags on everything · a query that shows your own Databricks spend · a teardown checklist |

[← Azure labs home](README.md) · [Curriculum home](../README.md)

> **The rule for the whole course:** Free Edition is where you learn every day. The paid Azure workspace is a **lab** you open for a specific purpose, use for 30–60 minutes, and shut down. Treat every Azure session like a taxi meter that's running.

---

## 📖 Learn (10 min): where the money goes

### 1. What you actually pay for

| Cost | When it's charged | Where you see it |
|---|---|---|
| **DBUs** (Databricks Units) | While compute runs. Rate depends on compute type: Jobs compute is cheapest, All-Purpose costs about 2× more per DBU, serverless costs more per DBU but includes the VMs | Databricks: `system.billing.usage`; Azure: the Databricks line in Cost Management |
| **Azure VMs** (classic compute only) | Every minute a cluster's machines exist | Azure Cost Management, under the workspace's **managed resource group** (`databricks-rg-…`) |
| **Managed disks + public IPs** | While cluster VMs exist | Same managed resource group |
| **Storage** (ADLS / blob) | Per GB stored + transactions | Your storage account (pennies at learning scale) |
| **Always-on services** | Every hour they're provisioned, **even when idle**: SQL warehouses, AI Search (formerly Vector Search) endpoints, Model Serving endpoints without scale-to-zero, continuous pipelines, Event Hubs namespaces | Their own lines in Cost Management |

**Two consequences:**
1. A cluster's cost is **DBU cost + VM cost**. The Databricks DBU price alone understates it.
2. The dangerous items are the **always-on** ones. A forgotten endpoint or warehouse can burn a month's budget in a day or two. Most of this course keeps them on Free Edition for that reason.

### 2. Your budget plan ($10 / month)

| Month | Weeks | Azure labs | Planned spend |
|---|---|---|---|
| 1 | 1–4 | A0 setup, A1 Spark UI (2 sessions) | ~$2 |
| 2 | 5–8 | A2 ADLS + Unity Catalog, A3 Event Hubs streaming | ~$2–3 |
| 3 | 9–13 | A4 ADF + Key Vault, A5 CI/CD, A6 governance, A7 cost dashboard | ~$3–4 |
| 4–5 | 14–22 | A8 Unity Gateway (formerly AI Gateway) with an external model | ~$1–2 |
| 6 | 23–26 | A9 portfolio run of Project 1 | ~$2 |

Every month leaves headroom. Use it to repeat a lab you found hard, never to leave things running.

---

## 🛠️ Setup (25 min)

### Step 1 — Check or create the workspace (5 min)
In the Azure portal:
1. Find your **Azure Databricks** workspace. Note its **pricing tier** (it should be **Premium**) and its **region**. Prices differ by region, so check the Azure pricing page for yours.
2. Note the **managed resource group** name (on the workspace's Overview page, e.g. `databricks-rg-<name>-<id>`). Cluster VMs, disks and IPs appear there, not in your own resource group.

If you need to create one: **Create a resource → Azure Databricks →** your resource group, a workspace name, a nearby region, **Premium** tier, default networking. New workspaces come with Unity Catalog enabled.

### Step 2 — Tag everything (2 min)
On your resource group (and the workspace), add tags:

| Tag | Value |
|---|---|
| `project` | `de-ai-learning` |
| `owner` | `amit` |

Tags let you filter Cost Management by project. In the cluster policy below, the same tags are forced onto every cluster's VMs.

### Step 3 — Create the $10 budget with alerts (5 min)
Azure portal → **Cost Management → Budgets → + Add**:
- **Scope:** your subscription (or the resource group, if the workspace and its managed RG are both covered. Subscription scope is safest, because the managed RG is separate.)
- **Amount:** $10, reset **monthly**.
- **Alert conditions:**

| Type | % of budget | Meaning |
|---|---|---|
| Actual | 50% ($5) | Halfway: review what you've used |
| Actual | 80% ($8) | Stop optional labs this month |
| Actual | 100% ($10) | Stop all Azure labs; investigate |
| Forecasted | 100% | Azure predicts you'll exceed $10 at the current rate |

- **Alert recipients:** your email.

> **Important:** Azure budgets **alert**; they don't **stop** spending, and cost data can lag by several hours. The guardrails in steps 4–6 are what actually prevent overspending.

### Step 4 — Create a cost-safe cluster policy (8 min)
Databricks workspace → **Compute → Policies → Create policy**. Name it `learning-single-node`, and paste:

```json
{
  "spark_conf.spark.databricks.cluster.profile": { "type": "fixed", "value": "singleNode", "hidden": true },
  "spark_conf.spark.master":                     { "type": "fixed", "value": "local[*, 4]", "hidden": true },
  "custom_tags.ResourceClass":                   { "type": "fixed", "value": "SingleNode", "hidden": true },
  "num_workers":                                 { "type": "fixed", "value": 0, "hidden": true },
  "node_type_id": {
    "type": "allowlist",
    "values": ["Standard_D4ds_v5", "Standard_DS3_v2"],
    "defaultValue": "Standard_D4ds_v5"
  },
  "autotermination_minutes":                     { "type": "fixed", "value": 10 },
  "runtime_engine":                              { "type": "fixed", "value": "STANDARD" },
  "custom_tags.project":                         { "type": "fixed", "value": "de-ai-learning" },
  "custom_tags.owner":                           { "type": "fixed", "value": "amit" }
}
```
What each line does:
- **Single node** (`num_workers = 0` + singleNode profile): one VM acts as both driver and executor. Plenty for learning-sized data, and the cheapest shape.
- **Node allowlist:** only small 4-core machines. If these node types aren't offered in your region, pick the smallest general-purpose type shown in the cluster UI.
- **Auto-termination 10 min, fixed:** a forgotten cluster stops itself after 10 idle minutes.
- **`runtime_engine: STANDARD`:** Photon off. Photon increases the DBU rate; you'll compare it deliberately in one lab, not by accident.
- **Tags:** every VM carries `project` and `owner`, so it shows up in Cost Management filters.

**Optional (saves more, slightly riskier):** spot VMs, where Azure can reclaim the machine mid-lab:
```json
"azure_attributes.availability":   { "type": "fixed", "value": "SPOT_WITH_FALLBACK_AZURE" },
"azure_attributes.first_on_demand": { "type": "fixed", "value": 0 }
```

Then: **Compute → Create compute →** policy `learning-single-node` → the latest **LTS** runtime → access mode **Dedicated (single user)**. Before creating it, note the **DBU/hour** estimate the form shows.

### Step 5 — Test it: one short run (3 min, ~$0.10–0.30)
1. Start the cluster. Attach a new notebook and run:
   ```python
   spark.range(0, 10_000_000).selectExpr("id % 10 AS k").groupBy("k").count().show()
   ```
2. Click the cluster → **Spark UI**. Find the job, its 2 stages and the shuffle. (This is what Free Edition can't show you; you'll use it properly in lab A1.)
3. **Terminate the cluster.** Don't wait for auto-termination.

### Step 6 — Your spend dashboard query (2 min)
In a SQL editor (it can use a serverless SQL warehouse; set **auto-stop to the minimum** and stop it when done, or run it from the notebook on the cluster):
```sql
-- DBUs and estimated list cost this month, by day and product
SELECT u.usage_date,
       u.sku_name,
       ROUND(SUM(u.usage_quantity), 3)                         AS dbus,
       ROUND(SUM(u.usage_quantity * lp.pricing.default), 2)    AS est_list_cost_usd
FROM system.billing.usage u
JOIN system.billing.list_prices lp
  ON u.sku_name = lp.sku_name
 AND u.usage_start_time >= lp.price_start_time
 AND (lp.price_end_time IS NULL OR u.usage_start_time < lp.price_end_time)
WHERE u.usage_date >= date_trunc('month', current_date())
GROUP BY ALL
ORDER BY u.usage_date, u.sku_name;
```
- Billing data appears with a delay (hours), so check today's test tomorrow.
- This shows **Databricks DBU cost only**. VM, disk and IP costs are in **Azure Cost Management** (filter by tag `project = de-ai-learning`). Your true cost is both added together.
- If `system.billing` isn't visible, an account admin must enable that system schema. Use Azure Cost Management meanwhile.

---

## ✅ Teardown checklist (after every Azure lab)

- [ ] Clusters **terminated** (Compute page shows none running)
- [ ] SQL warehouses **stopped**
- [ ] No Model Serving / AI Search endpoints left provisioned
- [ ] Event Hubs namespace **deleted** (lab A3)
- [ ] Any Azure OpenAI deployment **deleted** (lab A8)
- [ ] Lab logged in the [cost log](README.md#cost-log), with the estimated cost

---

## 🎯 Interview questions (cost and platform)

### 🟢 Easy
**E1. What is a DBU?**
<details markdown="1"><summary>Model answer</summary>A Databricks Unit: a normalised unit of processing capacity per hour, used for billing. Cost = DBUs consumed × the DBU rate for that compute type and tier. On classic compute, the cloud VM cost is billed separately on top; on serverless, the DBU rate includes the infrastructure.</details>

**E2. Why use Jobs compute instead of an All-Purpose cluster for scheduled pipelines?**
<details markdown="1"><summary>Model answer</summary>Jobs compute has a much lower DBU rate (roughly half of All-Purpose on Azure Premium), and the cluster exists only for the job's duration, so there's no idle time. All-Purpose clusters are for interactive development.</details>

### 🟡 Medium
**M1. How would you stop a team's Databricks costs from running away?**
<details markdown="1"><summary>Model answer</summary>Preventive controls: cluster policies (node type allowlists, max DBU/hour, fixed auto-termination, mandatory tags, Photon only where it pays off); jobs compute for production; serverless or auto-stopping warehouses; scale-to-zero on serving endpoints. Visibility: tags for cost attribution, dashboards on `system.billing.usage` joined with list prices, and Azure budgets with alerts. Process: weekly cost review of the top 10 jobs, and right-sizing based on actual utilisation. Budgets alert; policies prevent.</details>

**M2. Where do Azure Databricks costs show up in Azure?**
<details markdown="1"><summary>Model answer</summary>DBU charges appear under the Databricks resource. VM, managed disk and public IP charges for classic clusters appear in the workspace's **managed resource group**. Storage appears under the storage accounts. To see the true cost of a workload you combine them, usually by filtering on tags that cluster policies enforce on every VM.</details>

### 🔴 Hard
**H1. Serverless or classic compute for a nightly 20-minute job: which is cheaper?**
<details markdown="1"><summary>Model answer</summary>It depends; measure it. Serverless has a higher DBU rate but includes the VMs, starts in seconds and bills only for actual use. Classic jobs compute has a lower DBU rate plus VM costs, and you pay for cluster start-up time (several minutes) and any idle tail. For short or bursty jobs, serverless often wins because start-up and idle overhead dominate. For long, steady, well-sized jobs, classic jobs compute (possibly with spot workers and reserved capacity) can be cheaper. Compare `system.billing.usage` plus VM cost for a week on each.</details>

### 🧩 Tricky scenario
**T1. Your monthly bill tripled, but no new jobs were added. Where do you look?**
<details markdown="1"><summary>Model answer</summary>(1) Group `system.billing.usage` by SKU, workspace, job/cluster and day to find which product grew, and when. (2) Common culprits: an All-Purpose cluster left running or with auto-termination disabled; a SQL warehouse with high auto-stop minutes, kept awake by a dashboard refreshing every minute; a serving or AI Search endpoint left provisioned; a continuous pipeline that should be triggered; Photon enabled on a cluster that doesn't benefit; a job that slowed down because data grew or a broadcast join was lost, so it now runs 3× longer. (3) Check the managed resource group for VM/disk growth (many nodes from autoscaling). (4) Fix and prevent: policies, auto-stop, alerts on daily spend anomalies, and an owner tag on every resource.</details>

---

**Next Azure lab:** A1 Spark UI (Week 3, days 16 and 20). Back to the [Azure labs overview](README.md).
