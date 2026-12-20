# Portfolio Project: E-commerce Data Platform (Olist)

**Goal:** one project you can talk about for 20 minutes in any interview. It covers ingestion, modelling, quality, orchestration, idempotency and late data, and it runs free on a laptop.

Inspired by a public "Agentic Data Platform" build (Python, dlt, DuckDB, dbt, Dagster), whose most interesting finding was that **all 60 dbt tests passed, yet an independent Python reconciliation found a timezone bug affecting 3,639 date/state combinations.** Build yours so it can catch that kind of bug.

## Dataset
Brazilian E-Commerce Public Dataset by Olist (Kaggle): 9 CSVs, ~100k orders, customers, items, payments, reviews, products, sellers, geolocation.

## Stack (all free)
| Layer | Tool | Why |
|---|---|---|
| Ingestion | `dlt` (Python) | Incremental loading and schema inference in a few lines |
| Storage / engine | DuckDB | Warehouse-grade SQL in one file |
| Transformations | dbt Core + dbt-duckdb | Industry standard: models, tests, docs, lineage |
| Orchestration | Dagster (or a simple Python CLI first) | Asset-based DAG, daily partitions |
| Validation | Python reconciliation script | Independent check of gold KPIs against raw CSVs |
| CI | GitHub Actions | Run dbt build plus tests on every push |

## Milestones
**v0.1: fundamentals (week 6)**
- [ ] Load the 9 CSVs → `raw` schema with dlt
- [ ] dbt: `bronze` views (1:1 with raw, renamed) → `silver` (typed, deduped, timestamps converted **once** to `America/Sao_Paulo`) → `gold` (`fct_orders` at order grain, `dim_customer` SCD2, `daily_kpis` by date × state)
- [ ] dbt tests: unique and not_null on keys, relationships (FKs), accepted_values on order_status
- [ ] `reconcile.py`: recompute 4 KPIs (orders, revenue, avg delivery days, late-delivery %) per purchase date × state directly from the CSVs in pandas, and diff them against gold
- [ ] README with an architecture diagram

**v0.2: reliability (week 7)**
- [ ] Daily partitions: process one purchase date at a time; **rerun the same date twice and prove the row counts don't change** (idempotency)
- [ ] Inject incidents on purpose: a duplicate file, a late batch of orders from 3 days ago, a new column, NULL customer IDs. Document how each is detected and handled
- [ ] 3-day lookback for late orders; quarantine table for bad rows

**v0.3: Databricks port (week 8)**
- [ ] Move Bronze → Silver → Gold into a Lakeflow pipeline on Free Edition (expectations replace dbt tests, `apply_changes` builds the SCD2)
- [ ] Write up what was portable and what wasn't

**Optional v0.4: AI-assisted diagnostics**
- [ ] When a quality check fails, have an LLM summarise the failing rows and suggest a likely cause. Compare it with the rule-based diagnosis. (This ties into your AI interests and makes a good post.)

## Interview stories this gives you
| Question | Your evidence |
|---|---|
| End-to-end pipeline | The whole project |
| Idempotency / reruns | v0.2 rerun proof |
| Late data | Lookback + incident log |
| Schema evolution | Injected new-column incident |
| Data quality | dbt tests **plus** reconciliation, and why both are needed |
| SCD2 | `dim_customer` |
| Timezones / correctness | The reconciliation diff you'll almost certainly find |
| Production issue (behavioral) | One of your injected incidents, told as STAR |

## Learning in public
Post once per milestone on LinkedIn: what you built, one surprising finding, the architecture diagram, and a repo link. It builds evidence that recruiters can see. Keep it factual: "I built X, found Y, fixed it with Z."
