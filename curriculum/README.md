# 6-Month Daily Curriculum: Databricks Data Engineering + AI Engineering

**One hour a day for 27 weeks (189 days).** Each day is a complete lesson: concepts explained in depth, a hands-on exercise with a full solution, tricky scenarios, and interview questions at three difficulty levels with model answers. The goal is to be **interview-ready** for Databricks data engineering and AI engineering roles, with four real-world projects to show for it.

> **Start here →** [Day 1](phase-1-data-engineering/week-01-foundations/day-001-lakehouse-and-databricks.md) · Full plan: [SYLLABUS.md](SYLLABUS.md) · Your shared questions: [interview-question-log.md](interview-question-log.md)

---

## The plan at a glance

```mermaid
gantt
    title 27-week plan (1 hr/day)
    dateFormat  X
    axisFormat  W%s
    section Phase 1 · Data engineering on Databricks
    Foundations & Spark (W1–4)          :0, 4
    Delta, ingestion, streaming (W5–7)  :4, 7
    Lakeflow pipelines (W8)             :7, 8
    Project 1 Retail lakehouse (W9)     :crit, 8, 9
    Jobs, DevOps, governance, modelling (W10–12) :9, 12
    Project 2 Real-time streaming (W13) :crit, 12, 13
    DE interview sprint (W14)           :13, 14
    section Phase 2 · AI engineering on Databricks
    LLMs, embeddings, RAG (W15–17)      :14, 17
    Evaluation, agents (W18–20)         :17, 20
    Project 3 Data incident agent (W21) :crit, 20, 21
    LLMOps, AI system design (W22–23)   :21, 23
    Model training: CPT, SFT, multimodal (W24) :23, 24
    Project 4 Knowledge assistant (W25) :crit, 24, 25
    section Phase 3 · Interview readiness
    Portfolio & certifications (W26)    :25, 26
    Final mock-interview sprint (W27)   :26, 27
```

| Phase | Weeks | You'll be able to… |
|---|---|---|
| **1 · Data engineering on Databricks** | 1–14 | Build and tune production pipelines on Databricks (Spark, Delta, Auto Loader, streaming, Lakeflow pipelines, Jobs, Unity Catalog, CI/CD), model data, and answer Spark/Delta internals and design questions |
| **2 · AI engineering on Databricks** | 15–25 | Build LLM features, RAG systems and agents on Databricks (Foundation Model APIs, AI Functions, AI Search (formerly Vector Search), Agent Framework, MLflow 3 evaluation and tracing, Model Serving, Unity Gateway (formerly AI Gateway), Apps), and explain and run model adaptation (CPT, SFT with LoRA, DPO, multimodal) |
| **3 · Interview readiness** | 26–27 | Present a polished portfolio, pass both Databricks certifications, and perform in full mock interview loops |

### The four projects (real-world portfolio)
| # | Project | Week | What it proves |
|---|---|---|---|
| 1 | **Retail lakehouse** (Olist e-commerce data): medallion, SCD2, quality, reconciliation, CI/CD | 9 (+10–12) | End-to-end batch data engineering on Databricks |
| 2 | **Real-time messaging analytics** (WhatsApp-style delivery events): streaming, late and out-of-order data, funnels | 13 | Streaming design and correctness |
| 3 | **Data incident agent**: an AI agent that diagnoses data-quality failures in projects 1–2, compared with rule-based checks | 21 | Agents + evaluation, applied to data engineering |
| 4 | **Enterprise knowledge assistant**: RAG + SQL agent with permissions, evaluation, serving, a UI | 24 | Production AI engineering |

---

## How each day works (60 minutes)

Every lesson file uses the same structure:

| Block | Time | What you do |
|---|---|---|
| 🔁 **Warm-up** | 5 min | Answer 2–3 recall questions from earlier days (spaced repetition). Answers are hidden; click to reveal |
| 📖 **Learn** | 20 min | Read the concepts. Each one: *what it is → why it exists → how it works → example → common mistakes*. "Deep dive" boxes are optional extra reading |
| 🛠️ **Hands-on** | 25 min | Do the exercise step by step on Databricks Free Edition (or locally). Expected output is given; the full solution is hidden until you've tried |
| 🎯 **Interview** | 10 min | Answer the questions aloud: 🟢 Easy · 🟡 Medium · 🔴 Hard · 🧩 Tricky scenario. Model answers are hidden; reveal and compare |
| ✅ **Wrap-up** | — | Click **✓ Completed** (or **◐ Partly done**) at the top of the lesson page, add a note; it's saved to the course DB and mirrored to [progress.csv](progress.csv). Overview: [📊 My progress](MY-PROGRESS.md) |
| 🏗️ **System design** | +10 min | One part of the week's end-to-end pipeline case study (Mon why → Sun defend). [Weekly system design](system-design/README.md) |
| ☁️ **Azure lab** (some days) | within the 25 min | On marked days, part of the hands-on runs in your paid Azure workspace. Always finish with the teardown checklist |

**Extra resources:** [📰 field notes from real posts and interview reports](resources/field-notes.md) · [📚 visual guides and repos](resources/external-resources.md) · [🏭 production AI concepts](resources/ai-engineering-production-concepts.md) · [🧭 job-description coverage map](resources/jd-coverage-map.md). The syllabus marks which week each belongs to (📚).

**Interview depth every day:** each lesson ends with 🟢🟡🔴🧩 questions *plus* an **🎯 Interview drill+** block of about 15 more: tricky production scenarios, predict-the-output / spot-the-bug code, a 3-level follow-up chain (how real interviewers dig), and rapid-fire one-liners. Do the core questions plus any 3 drill items in the 10-minute slot; keep the rest for Day 7 and the Week 14 sprint.

**Day 7 of every week** is a review and mock-interview day: a mixed quiz on the week, a tricky scenario, a 10-question mock interview, and space for the real interview questions you've shared that week.

**If a day runs over:** finish the hands-on, and leave the 🔴 hard questions for the weekly review. Never skip the hands-on: that's where the learning sticks.

### Difficulty levels
| Level | Meaning | Typical round |
|---|---|---|
| 🟢 Easy | Definitions and "what is X" | Screening call, 0–3 years experience |
| 🟡 Medium | "How / why / compare", with an example | Technical round, 3–6 years |
| 🔴 Hard | Internals, trade-offs, design at scale | Senior / lead rounds, 6+ years, 30+ LPA |
| 🧩 Tricky | A realistic scenario with a trap | Any senior round: tests judgement |

---

## Environment

| Tool | Used for | Setup |
|---|---|---|
| **Databricks Free Edition** | Most hands-on work (notebooks, SQL, Delta, Auto Loader, pipelines, Jobs, Unity Catalog, AI features) | [databricks.com/learn/free-edition](https://www.databricks.com/learn/free-edition), set up on Day 1 |
| **Azure Databricks (paid, $10/month)** | ~10 short ☁️ labs: Spark UI, ADLS + Unity Catalog, Event Hubs, ADF + Key Vault, CI/CD, governance, cost, Unity Gateway | [Lab A0](azure-labs/A0-azure-setup-and-budget-guardrails.md) in Week 1: budget alerts, cluster policy, teardown checklist. Overview: [azure-labs/](azure-labs/README.md) |
| **Local Python + PySpark** | Unit tests, offline practice, free fallback for the Spark UI labs | Week 3 setup: `setup_env.bat spark` (installs PySpark into the project `.venv`; needs Java 17+) |
| **DuckDB** | Fast SQL drills on your laptop | Already used in `01-data-engineering/interview-prep/drills/` |
| **GitHub** | Portfolio, CI/CD (week 10) | Your `amitforamit/ai_engineering` repo |

**Free Edition facts that affect the lessons** (from Databricks' documentation):
- It's **serverless-only**: no cluster configuration to manage.
- Serverless uses **Spark Connect**, so RDD APIs and `spark.sparkContext` aren't available. Lessons use DataFrame and SQL APIs only, which is also what modern interviews expect.
- There's **no Spark UI**; Databricks' *query profile* replaces it. For labs that need the Spark UI, we run Spark locally.
- **Streaming** runs with `trigger(availableNow=True)` (process what's new, then stop).
- Quotas: one active Lakeflow pipeline of each type, one AI Search endpoint, limited model-serving endpoints. Each lesson notes any workaround.

---

## How this connects to the rest of the repo

| Folder | Role now |
|---|---|
| `curriculum/` (this folder) | **The main path**: what to do each day |
| [`01-data-engineering/interview-prep/`](../01-data-engineering/interview-prep/README.md) | **Reference library**: lessons link to its concept guides, question bank and drills |
| [`01-data-engineering/databricks-course/`](../01-data-engineering/databricks-course/README.md) | Its 6 labs are done inside Week 8 (Lakeflow pipelines) |
| [`01-data-engineering/tracks/`](../01-data-engineering/tracks/) | Content absorbed into the daily lessons (Python → weeks 1–2 and 10; PySpark → weeks 1–8; architecture → weeks 12, 14, 23) |
| [`02-ai-engineering/`](../02-ai-engineering/README.md) | LLM course and agentic bootcamp material used in weeks 15–25 |

## Sharing real interview questions
Whenever you get a real interview question, share it in chat (paste it, or send a screenshot). It goes into [interview-question-log.md](interview-question-log.md) with a model answer, a difficulty level, and the curriculum day it belongs to. It's then added to that day's interview section, and to the next weekly review, so you practise it.
