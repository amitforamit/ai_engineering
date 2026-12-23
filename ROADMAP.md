# Roadmap: about 6 Months on One Page

**27 weeks · 189 days · 1 hour a day.** Detailed day-by-day plan: [curriculum/SYLLABUS.md](curriculum/SYLLABUS.md). How each day works: [curriculum/README.md](curriculum/README.md).

```mermaid
flowchart LR
    subgraph P1["Phase 1 · Data engineering on Databricks · W1–14"]
      A[W1–4<br/>Foundations, Spark,<br/>internals, performance] --> B[W5–8<br/>Delta, ingestion,<br/>streaming, Lakeflow]
      B --> C[W9<br/>★ Project 1<br/>Retail lakehouse]
      C --> D[W10–12<br/>Jobs, CI/CD,<br/>governance, modelling]
      D --> E[W13<br/>★ Project 2<br/>Real-time streaming]
      E --> F[W14<br/>DE interview sprint]
    end
    subgraph P2["Phase 2 · AI engineering on Databricks · W15–25"]
      G[W15–17<br/>LLMs, embeddings,<br/>RAG] --> H[W18–20<br/>Evaluation,<br/>agents]
      H --> I[W21<br/>★ Project 3<br/>Data incident agent]
      I --> J[W22–23<br/>LLMOps,<br/>AI system design]
      J --> T[W24<br/>Model training:<br/>CPT, SFT, multimodal]
      T --> K[W25<br/>★ Project 4<br/>Knowledge assistant]
    end
    subgraph P3["Phase 3 · Interview readiness · W26–27"]
      L[W26<br/>Portfolio +<br/>certifications] --> M[W27<br/>Final mock loops]
    end
    F --> G
    K --> L
```

| Weeks | Focus | Milestone at the end |
|---|---|---|
| 1–4 | Lakehouse, Spark execution, DataFrames, Delta basics, internals, performance | Can explain and tune how Spark runs a job |
| 5–8 | Delta deep dive, Auto Loader, Structured Streaming, Lakeflow pipelines (course labs) | Can build incremental and streaming pipelines the Databricks way |
| 9 | **Project 1: Retail lakehouse (Olist)** | Portfolio project #1 |
| 10–12 | Lakeflow Jobs, testing, CI/CD with Declarative Automation Bundles (formerly Asset Bundles), Unity Catalog governance, dimensional modelling, Databricks SQL | Production-grade engineering skills |
| 13 | **Project 2: Real-time messaging analytics** | Portfolio project #2 |
| 14 | DE interview sprint + Data Engineer Associate prep | **Ready for data engineering interviews** |
| 15–17 | LLM foundations, AI Functions, structured outputs, embeddings, AI Search (formerly Vector Search), RAG | Can build RAG on Databricks |
| 18–20 | MLflow 3 evaluation and tracing, agents, tools, LangGraph, multi-agent, MCP | Can build and evaluate agents |
| 21 | **Project 3: Data incident agent** | Portfolio project #3 |
| 22–23 | Model Serving, Unity Gateway (formerly AI Gateway), Databricks Apps, cost/latency, security, AI system design | Can ship and operate AI apps |
| 24 | Model training: continued pre-training, SFT with LoRA, preference tuning (DPO), multimodal architectures, model evaluation; training-data pipelines | Can explain and run model adaptation, and build its data pipeline |
| 25 | **Project 4: Enterprise knowledge assistant** | Portfolio project #4 |
| 26–27 | Portfolio, resume, legacy migration lab, Generative AI Engineer Associate, full mock loops | **Interview-ready for both tracks** |

## Weekly rhythm
- **Days 1–6:** one lesson a day (warm-up → learn → hands-on → interview questions).
- **Day 7:** review quiz + tricky scenarios + a 10-question mock interview + reflection.
- **Sunday, 10 minutes:** update [PROGRESS.md](PROGRESS.md), and share any real interview questions you've seen.

## Weekly system design
Every week: one end-to-end data pipeline from a real industry (retail, telecom, banking, ride-hailing, healthcare, fintech, then data pipelines for AI systems), matched to the week's topic. About 10 minutes a day: why → what → how → nuances → failure & trade-offs → build a slice → defend it in a mock. [Catalog of all 27](curriculum/system-design/README.md).

## Azure labs ($10/month)
Free Edition is the daily environment. About ten short ☁️ labs in your paid Azure Databricks workspace cover what Free Edition can't: Spark UI (W3), ADLS + Unity Catalog and Event Hubs (W6), ADF + Key Vault and CI/CD (W10), governance and your own cost dashboard (W11), Unity Gateway (W22), and a portfolio run (W26). About $8 over 6 months. Setup and guardrails: [Lab A0](curriculum/azure-labs/A0-azure-setup-and-budget-guardrails.md) · [all labs](curriculum/azure-labs/README.md).

## Certifications along the way
| Certification | When | Preparation |
|---|---|---|
| Databricks Certified Data Engineer Associate | After week 14 | Weeks 1–14 + your `Databricks-Certified-Data-Engineer-Associate` course folder |
| Databricks Certified Generative AI Engineer Associate | Week 26 | Weeks 15–25 + your `synechron_databricks_gen_ai_engineeer_associate` notes |
