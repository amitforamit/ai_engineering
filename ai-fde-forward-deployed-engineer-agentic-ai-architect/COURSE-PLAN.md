# 🗺️ Course plan: 3 weeks, 15 days

[← Sub-project home](README.md) · [Resources](RESOURCES.md) · [Progress](PROGRESS.md)

**Labs** open on GitHub; run them from your own `course-repo/`. **Branches** hold Ed's version of the product, so you can start or catch up from there: `git checkout week1day5-start`. Commit your own work before you switch. **Main curriculum** shows where the same subject comes up in [SYLLABUS.md](../curriculum/SYLLABUS.md), so you can go faster on what you already know.

## Week 1: Become an AI Engineer

| Day | Topic | What you learn | Labs | Branches | Main curriculum |
|---|---|---|---|---|---|
| 1 | **Path to FDE** | The role; first agent loop in Colab; API key setup | [setup.ipynb](https://github.com/ed-donner/undercover/blob/main/setup/setup.ipynb) | — | Days 99–100 |
| 2 | **Frontier LLMs & Agents** | Comparing models, structured outputs, prompt caching, agents with LangChain | [week1day2.ipynb](https://github.com/ed-donner/undercover/blob/main/labs/week1day2.ipynb) · [free](https://github.com/ed-donner/undercover/blob/main/labs/week1day2free.ipynb) | — | Week 15, Week 19 |
| 3 | **Coding Agents & ADLC** | Claude Code / Codex / OpenCode, AGENTS.md, MCP; an agent builds the UnderCover pilot | [docs/](https://github.com/ed-donner/undercover/tree/main/docs) | `week1day3-end` | — |
| 4 | **Open-Source, Local, Token Cost** | Open-weight models, Ollama, token cost, provider routing | [week1day4.ipynb](https://github.com/ed-donner/undercover/blob/main/labs/week1day4.ipynb) · [free](https://github.com/ed-donner/undercover/blob/main/labs/week1day4free.ipynb) · [no GPU](https://github.com/ed-donner/undercover/blob/main/labs/week1day4cpu.ipynb) | — | Weeks 15, 22 |
| 5 | **Harness Engineering** | Context engineering, Claude Agent SDK, Deep Agents | [lab 1](https://github.com/ed-donner/undercover/blob/main/labs/week1day5_lab1.ipynb) · [lab 2](https://github.com/ed-donner/undercover/blob/main/labs/week1day5_lab2.ipynb) · [lab 2 free](https://github.com/ed-donner/undercover/blob/main/labs/week1day5_lab2free.ipynb) · [brief](https://github.com/ed-donner/undercover/blob/main/labs/week1day5_product_HARNESS.md) | `week1day5-start`, `-end` | Weeks 19–20 |

## Week 2: Become an AI Architect

| Day | Topic | What you learn | Labs | Branches | Main curriculum |
|---|---|---|---|---|---|
| 1 | **Agent Architecture, Evals, Observability** | LLM-as-a-judge, precision/recall, Cohen's kappa, Langfuse tracing and experiments | [week2day1.ipynb](https://github.com/ed-donner/undercover/blob/main/labs/week2day1.ipynb) · [free](https://github.com/ed-donner/undercover/blob/main/labs/week2day1free.ipynb) | — | Week 18 |
| 2 | **Agentic RAG, MCP, Memory** | Retrieval as a tool, MCP servers, Qdrant memory | [week2day2.ipynb](https://github.com/ed-donner/undercover/blob/main/labs/week2day2.ipynb) · [free](https://github.com/ed-donner/undercover/blob/main/labs/week2day2free.ipynb) | — | Weeks 16, 17, 20 |
| 3 | **Durable State & Human in the Loop** | LangGraph state, checkpoints, `interrupt()`, Supabase | [week2day3.ipynb](https://github.com/ed-donner/undercover/blob/main/labs/week2day3.ipynb) · [free](https://github.com/ed-donner/undercover/blob/main/labs/week2day3free.ipynb) · [brief](https://github.com/ed-donner/undercover/blob/main/labs/week2day3_product_DURABLE.md) | `week2day3-start`, `-end` | Week 20 |
| 4 | **Agent Teams, Swarms, Fleet** | Parallel agents with LangGraph `Send`, retries, idempotency | [week2day4.ipynb](https://github.com/ed-donner/undercover/blob/main/labs/week2day4.ipynb) · [free](https://github.com/ed-donner/undercover/blob/main/labs/week2day4free.ipynb) · [brief](https://github.com/ed-donner/undercover/blob/main/labs/week2day4_product_SWARM.md) | `week2day4-start`, `-end` | Week 20 |
| 5 | **Self-Improvement, RSI** | An improver agent whose changes a person approves; held-out test sets | [week2day5.ipynb](https://github.com/ed-donner/undercover/blob/main/labs/week2day5.ipynb) · [free](https://github.com/ed-donner/undercover/blob/main/labs/week2day5free.ipynb) · [brief](https://github.com/ed-donner/undercover/blob/main/labs/week2day5_product_IMPROVE.md) | `week2day5-start`, `-end` | Week 18 |

## Week 3: Become an AI FDE

| Day | Topic | What you learn | Labs | Branches | Main curriculum |
|---|---|---|---|---|---|
| 1 | **AI Solutions Architect** | Picking use cases (RICE), governance, EU AI Act, AWS account and cost controls | [AWS](https://github.com/ed-donner/undercover/blob/main/labs/week3day1.ipynb) · [Render, free](https://github.com/ed-donner/undercover/blob/main/labs/week3day1free.ipynb) | — | Week 23 |
| 2 | **Security, Guardrails, API Gateways** | Prompt injection, the lethal trifecta, AgentCore Gateway, Cedar policies, Lambda | [lab 1](https://github.com/ed-donner/undercover/blob/main/labs/week3day2_lab1.ipynb) ([free](https://github.com/ed-donner/undercover/blob/main/labs/week3day2_lab1free.ipynb)) · [lab 2](https://github.com/ed-donner/undercover/blob/main/labs/week3day2_lab2.ipynb) ([free](https://github.com/ed-donner/undercover/blob/main/labs/week3day2_lab2free.ipynb)) · [brief](https://github.com/ed-donner/undercover/blob/main/labs/week3day2_product_SECURE.md) | `week3day2-start`, `-end` | Week 20 |
| 3 | **Enterprise Context Layer & Integrations** | Glossary, data dictionary and provenance as an MCP server; AgentCore Memory | [week3day3.ipynb](https://github.com/ed-donner/undercover/blob/main/labs/week3day3.ipynb) · [free](https://github.com/ed-donner/undercover/blob/main/labs/week3day3free.ipynb) · [brief](https://github.com/ed-donner/undercover/blob/main/labs/week3day3_product_CONTEXT.md) | `week3day3-start`, `-end` | Weeks 21, 23 |
| 4 | **Production Deployment** | AgentCore Runtime and CLI, secrets, sessions, resuming a paused claim | [lab 1](https://github.com/ed-donner/undercover/blob/main/labs/week3day4_lab1.ipynb) · [lab 2](https://github.com/ed-donner/undercover/blob/main/labs/week3day4_lab2.ipynb) ([free](https://github.com/ed-donner/undercover/blob/main/labs/week3day4_lab2free.ipynb)) · [brief](https://github.com/ed-donner/undercover/blob/main/labs/week3day4_product_RUNTIME.md) | `week3day4-start`, `-end` | Week 22 |
| 5 | **Capstone** | The UnderCover Copilot, then the final AWS teardown | [lab 1](https://github.com/ed-donner/undercover/blob/main/labs/week3day5_lab1.ipynb) ([free](https://github.com/ed-donner/undercover/blob/main/labs/week3day5_lab1free.ipynb)) · [teardown](https://github.com/ed-donner/undercover/blob/main/labs/week3day5_lab2.ipynb) · [brief](https://github.com/ed-donner/undercover/blob/main/labs/week3day5_product_COPILOT.md) | `week3day5-start`, `-end` | Project 4 |

## Tie it back to Databricks
The course deploys on AWS. For Databricks interviews, be ready to name the matching piece (current names: [field notes](../curriculum/resources/field-notes.md#1-databricks-product-names-in-2026)). These are close matches, not identical products.

| In the course | On Databricks |
|---|---|
| Langfuse tracing, experiments, judges | MLflow 3 tracing and evaluation |
| Qdrant retrieval | Databricks AI Search |
| Enterprise context layer (glossary, dictionary, provenance) | Unity Catalog comments, tags and lineage; Unity Ontology (governed business context for agents, through MCP) |
| AgentCore Gateway and Cedar policies | Unity Gateway and Unity Catalog permissions |
| AgentCore Runtime | Agent Framework on Model Serving (formerly Mosaic AI Model Serving) |
| Supabase state and checkpoints | Lakebase (managed Postgres) |
