# 🏗️ Weekly System Design: end-to-end data pipelines

Every week you study **one real-world pipeline end to end**, from the data engineer's point of view: **why** the business needs it, **what** it must do (with numbers), **how** it's built, the **nuances** that trip people up, how it **fails**, and its **trade-offs and cost**. Each one matches that week's topic, so the case study puts the week's concepts to work in a realistic setting, and each teaches at least one new idea about how data engineering works in practice.

[← Curriculum home](../README.md)

---

## The weekly rhythm (~10 minutes a day)

| Day | Part | Time | What you do |
|---|---|---|---|
| Mon | 📅 **WHY** | 10 min | The business problem, stakeholders, SLA, cost of being wrong |
| Tue | 📅 **WHAT** | 10 min | Functional and non-functional requirements; back-of-the-envelope sizing |
| Wed | 📅 **HOW** | 10 min | Architecture diagram; every component and why it's there |
| Thu | 📅 **NUANCES** | 10 min | 4–6 tricky details: the things that separate senior from junior answers |
| Fri | 📅 **FAILURE & TRADE-OFFS** | 10 min | What breaks and the defence; decisions argued both ways; rough cost |
| Sat | 🛠️ **BUILD A SLICE** | ~20 min | Build the trickiest piece on Free Edition (or Azure on ☁️ weeks) and see the nuance for real |
| Sun | 🎤 **DEFEND IT** | 10 min | Timed mock design interview with follow-ups and a self-score rubric (inside Day 7) |

**Where it fits in your hour:** the 10-minute part is an extra block after the daily lesson, so a weekday becomes about 70 minutes. On busy days, read it instead of the 🔁 warm-up and the first 5 minutes of 🎯 interview questions. Saturday's build can take the place of part of Day 6's hands-on when that day's project runs short.

**How to read it:** before each day's part, take one minute to guess what it will say. Then read and compare. In interviews you'll be asked to *reason* through designs you've never seen; this habit is how you practise that.

### What every case study contains
- Context: the company, the users, an SLA table
- Requirements and sizing with real arithmetic
- A Mermaid architecture diagram and a component table
- Nuances, failure-mode table, trade-off table, cost estimate
- A build-a-slice notebook with expected outputs
- A mock interview with follow-ups and a rubric
- 🟢🟡🔴🧩 interview questions with hidden model answers

---

## Catalog

**Status:** ✅ written · ⏳ written in its week (one week ahead, so you can give feedback on the format first).

### Phase 1: Data engineering
| # | Week | Case study | Industry | Main nuance it teaches | Status |
|---|---|---|---|---|---|
| [SD-01](SD-01-retail-pos-nightly-batch.md) | 1 | Nightly sales from 400 stores into a lakehouse | Retail | Store-day replace, manifests, late/corrected files, completeness flag | ✅ |
| SD-02 | 2 | Food-delivery app clickstream (nested JSON) | Food delivery | Schema drift, VARIANT vs struct, IST/UTC time zones, sessionisation with windows | ⏳ |
| SD-03 | 3 | Telecom call records: 2 billion rows a day | Telecom | Shuffle sizing, partition counts, hot cell towers (skew), reading the Spark UI ☁️ | ⏳ |
| SD-04 | 4 | Ad-impressions table that 200 analysts query | Ad-tech | Small files, liquid clustering vs partitioning, data skipping, query-pattern-driven layout | ⏳ |
| SD-05 | 5 | Bank customer master with SCD Type 2 from CDC | Banking | MERGE, out-of-order updates, deletes, history correctness | ⏳ |
| SD-06 | 6 | Insurance claims files from 30 partners | Insurance | Auto Loader, schema evolution, rescued data, partner data contracts, ADLS + UC ☁️ | ⏳ |
| SD-07 | 7 | Ride-hailing surge pricing in real time | Mobility | Event time, watermarks, late GPS pings, state size, exactly-once, Event Hubs ☁️ | ⏳ |
| SD-08 | 8 | E-commerce orders with built-in quality gates | E-commerce | Declarative pipelines, expectations, AUTO CDC, when declarative beats hand-written | ⏳ |
| SD-09 | 9 | Marketplace seller payouts and reconciliation | Marketplace | Financial correctness, double-entry checks, audit trail, restatements | ⏳ |
| SD-10 | 10 | Month-end finance close across 6 source systems | Finance | Dependencies, backfills, retries, SLAs, ADF + Jobs + Key Vault ☁️ | ⏳ |
| SD-11 | 11 | Hospital data platform with patient data | Healthcare | PII masking, row filters, lineage, retention, right-to-erasure deletes in Delta | ⏳ |
| SD-12 | 12 | Retail BI semantic layer for Power BI | Retail | Star schema, conformed dimensions, metric definitions, serving and caching | ⏳ |
| SD-13 | 13 | WhatsApp message delivery analytics | Messaging (Dev Hero-style) | Out-of-order delivery receipts, dedup, stream-stream joins, cost of always-on | ⏳ |
| SD-14 | 14 | UPI payments fraud features: batch + streaming | Fintech | Lambda vs Kappa, one feature definition for batch and streaming, latency budgets | ⏳ |

### Phase 2: Data engineering *for* AI systems
| # | Week | Case study | Industry | Main nuance it teaches | Status |
|---|---|---|---|---|---|
| SD-15 | 15 | Preparing 5 years of support tickets for an LLM | SaaS | PII scrubbing, dedup, data lineage for training/grounding data | ⏳ |
| SD-16 | 16 | Product-catalog embeddings kept in sync | E-commerce | CDC into a vector index, re-embedding on model change, versioning | ⏳ |
| SD-17 | 17 | Policy documents for an insurer's RAG assistant | Insurance | PDF parsing, chunking, refresh, delete propagation, document permissions | ⏳ |
| SD-18 | 18 | From traces to evaluation datasets | Any | Trace capture, feedback tables, sampling, labelled eval sets as data products | ⏳ |
| SD-19 | 19 | Governed data tools for an agent | Retail | Gold tables as agent tools, freshness contracts, safe SQL access | ⏳ |
| SD-20 | 20 | Agent observability pipeline | Any | Streaming traces, cost and latency metrics, alerting | ⏳ |
| SD-21 | 21 | Detecting data incidents across 500 tables | Platform | Freshness/volume anomalies from system tables, lineage-based blast radius | ⏳ |
| SD-22 | 22 | LLM token-cost chargeback | Platform | Gateway logs → billing Gold, attribution by team, budgets ☁️ | ⏳ |
| SD-23 | 23 | Real-time personalisation feature store | Media / e-commerce | Online/offline consistency, point-in-time joins, training-serving skew | ⏳ |
| SD-24 | 24 | Training-data pipeline for a domain LLM (Indian legal judgments, English + Hindi) | Legal-tech | Licensing and lineage of training data, near-duplicate removal at scale (MinHash), PII scrubbing, decontamination against eval sets, reproducible dataset versions, token budgets | ⏳ |
| SD-25 | 25 | Data plane for an enterprise knowledge assistant | Enterprise | Multi-source connectors, permission sync, incremental refresh | ⏳ |

### Phase 3: Capstones
| # | Week | Case study | Industry | Main nuance it teaches | Status |
|---|---|---|---|---|---|
| SD-26 | 26 | Migrating on-prem Hadoop/Informatica and Oracle PL/SQL to Azure Databricks | Services / public-sector migration | Migration waves, AI-assisted code conversion (Lakebridge, Genie Code), reconciliation in levels, parallel runs, cut-over ☁️ | ⏳ |
| SD-27 | 27 | Global logistics shipment tracking | Logistics | Everything combined: batch + streaming, multi-region, SLAs, cost, governance | ⏳ |

---

## Patterns you'll collect
As you go, keep a one-line note of each reusable pattern in your own words. By week 27 this list is your design-interview cheat sheet.

| Pattern | Learned in |
|---|---|
| Replace the unit of truth (e.g. store-day) instead of appending | SD-01 |
| Manifest / marker file as completion signal | SD-01 |
| Business date vs arrival date vs processing time | SD-01 |
| Publish with a completeness flag rather than wait or hide | SD-01 |
| Reconcile against the source's own totals before publishing | SD-01 |
| | |

**Your real interview questions:** if one you share is a design question, it becomes a case study (or a variant of one) and is linked from the [interview question log](../interview-question-log.md).
