# ☁️ Azure Labs ($10 / month)

You have a paid **Azure Databricks** workspace with a **$10 monthly budget**. That buys roughly 10–15 hours of small compute a month, so it's used surgically: about ten short labs (A0–A9), each covering something **Free Edition can't do** that Azure-focused interviews ask about. Everything else stays on Free Edition.

**Before any lab:** complete [A0 — setup and budget guardrails](A0-azure-setup-and-budget-guardrails.md) (budget alerts, cluster policy, tags, spend query, teardown checklist).

---

## Schedule

Each lab replaces or extends the hands-on part of its day, so the day stays at about 1 hour.

| Lab | Day(s) | What you do | Why Free Edition can't | Est. cost | Status |
|---|---|---|---|---|---|
| [**A0**](A0-azure-setup-and-budget-guardrails.md) | Week 1 (any day) | Budget + alerts, cluster policy, tags, spend query, teardown checklist | Paid-workspace administration | ~$0.30 | ✅ written |
| **A1** | 16, 20 | **Spark UI** on a single-node cluster: watch shuffles, stages, skew, spill; fix three slow queries | Free Edition has no Spark UI (query profile only) | ~$1.50 | Written in Week 3 |
| **A2** | 37 | **ADLS Gen2 + Unity Catalog**: access connector (managed identity), storage credential, external location, Auto Loader from your own container | No custom storage locations in Free Edition | ~$0.50 | Written in Week 6 |
| **A3** | 40 | **Azure Event Hubs** (Kafka endpoint) → Structured Streaming → Delta; offsets, consumer groups, replay. Create → use → **delete** within the hour | No real message bus | ~$0.50 | Written in Week 6 |
| **A4** | 65 | **Azure Data Factory** triggers a Databricks job with parameters; secrets in **Azure Key Vault** | Azure services integration | ~$0.50 | Written in Week 10 |
| **A5** | 68 | **CI/CD**: GitHub Actions runs tests and deploys an Declarative Automation Bundles (formerly Asset Bundles) to your Azure workspace with a **service principal** | Real deployment target and identity | ~$0.50 | Written in Week 10 |
| **A6** | 72 | **Governance on real Unity Catalog**: grants on external locations, row filters, column masks, ownership | Admin-level UC objects | ~$0.30 | Written in Week 11 |
| **A7** | 73 | **Your own cost dashboard** from `system.billing.usage` + list prices, plus Azure Cost Management by tag | Real billing data | ~$0.30 | Written in Week 11 |
| **A8** | 150 | **Unity Gateway (formerly AI Gateway) with an external model** (Azure OpenAI): rate limits, usage tracking, guardrails; pay-per-token, a few cents | External model routing | ~$1 | Written in Week 22 |
| **A9** | 169 | **Portfolio run**: Project 1 as a scheduled job on jobs compute in Azure; screenshots of lineage, run history, costs | Production-style evidence | ~$2 | Written in Week 25 |

**Total over 6 months: about $8.** That leaves room to repeat any lab, while staying well under $10 in every month.

### What stays on Free Edition (on purpose)
These bill **every hour they exist**, even when idle, and could burn the monthly budget in a day or two:
- **AI Search (formerly Vector Search) endpoints:** Free Edition includes one, which is enough for the RAG weeks.
- **Model Serving endpoints:** use Free Edition's, or scale-to-zero only.
- **SQL warehouses** left running, and **continuous** pipelines.
- **Day-to-day lessons:** everything not listed above.

---

## Cost log

Record every Azure session. Check the actual cost the next day (billing data lags).

| Date | Lab | Minutes running | Est. DBU cost | Azure VM/other cost | Total | Teardown done? |
|---|---|---|---|---|---|---|
| | A0 | | | | | |

**Monthly totals:** M1 ___ · M2 ___ · M3 ___ · M4 ___ · M5 ___ · M6 ___ (target: < $10 each).

---

## Guardrails, in one place
1. **Budget alerts** at $5, $8 and $10 (actual), plus 100% forecast. Alerts don't stop spending, so the rules below do.
2. **Only the `learning-single-node` policy:** small node types, single node, Photon off, auto-terminate fixed at 10 min, tags forced.
3. **Terminate clusters yourself** when done; don't rely on auto-termination.
4. **Jobs compute** for anything scheduled (lab A9).
5. **Delete** Event Hubs namespaces, Azure OpenAI deployments and any endpoints right after the lab.
6. **Check spend weekly:** the A0 query (DBUs) + Azure Cost Management filtered by `project = de-ai-learning` (VMs, disks, IPs).
