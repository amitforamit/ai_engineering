# 🚀 AI FDE: Forward Deployed Engineer & Agentic AI Architect

A **separate sub-project** from the [daily Databricks curriculum](../curriculum/README.md). It holds the plan, resources and progress log for Ed Donner's 3-week course *AI FDE: The Forward Deployed Engineer & Agentic AI Architect*. Ed also wrote the [LLM Engineering course](../02-ai-engineering/README.md) already in this repo.

| Page | What it's for |
|---|---|
| [COURSE-PLAN.md](COURSE-PLAN.md) | All 15 days: topic, lab, product build, and where it overlaps with the main curriculum |
| [RESOURCES.md](RESOURCES.md) | Every course link by day, plus extra FDE repositories |
| [PROGRESS.md](PROGRESS.md) | Tick off days and keep notes |
| `course-repo/` | Your local copy of the course code. Created by the script below and not committed |

## What an FDE does
A **forward deployed engineer** works inside a customer's problem: finds the use case worth solving, builds the AI system on the customer's data and systems, and gets it into production safely. The course builds up to that in three steps:

1. **AI Engineer:** build agents, choose models, control cost.
2. **AI Architect:** evals, retrieval, memory, durable workflows, many agents.
3. **AI FDE:** security, enterprise integration, production deployment.

One project runs through all of it: **UnderCover**, a fictional travel insurer with a claims platform and an AI agent that handles claims.

## Get the course code
The code is in [ed-donner/undercover](https://github.com/ed-donner/undercover). It has no licence file and this repo is public, so the code is cloned next to these notes and not copied into Git.

```bat
cd I:\Learning\ai_engineering\ai-fde-forward-deployed-engineer-agentic-ai-architect
get_course_repo.bat
```

On Linux or macOS: `bash get_course_repo.sh`. Run it again at any time to fetch new course updates. It never overwrites your work.

Then follow the course's own [setup instructions](https://github.com/ed-donner/undercover/blob/main/setup/INSTRUCTIONS.md), starting from "Set up the environment" with `course-repo` open in VS Code:

```bat
cd course-repo
uv sync
```

- **It has its own environment.** The course uses `uv`, Python 3.12 and Node, so don't use this repo's `.venv` or `course` command for it.
- **Keys go in `course-repo\.env`** (first one: `OPENROUTER_API_KEY`). Nothing in `course-repo/` can be committed to this repo.

## Before you start
| | |
|---|---|
| **Accounts** | OpenRouter from Day 1; Langfuse and Supabase in Week 2; AWS (or Render, free) in Week 3 |
| **Cost** | Ed estimates about $10 of API spend. Most labs have a `free` version. AWS is billed separately and is **not** part of your $10/month Azure budget |
| **AWS safety** | Set a budget alert on Week 3 Day 1, run `uv run monitor.py` to watch spend, and do the teardown steps in the labs |
| **Best time to take it** | Alongside or after Weeks 15–20 of the main curriculum (LLMs, RAG, evals, agents). Weeks 1–2 of this course overlap with those most |

## Sources
Built from the course's public pages: [Ed's resources page](https://edwarddonner.com/2026/10/14/ai-fde-the-forward-deployed-engineer-agentic-ai-architect/), the [course repo](https://github.com/ed-donner/undercover) and the [Udemy page](https://www.udemy.com/course/ai-fde-forward-deployed-engineer-agentic-ai-architect/), as of December 2026. No videos, slides or course code are copied here.

The [chapter link](https://learn.tagdaraho.in/web/lite/view/chapter/6ae2f737c1299a1c43ddea28?course=6ae2f63905be3362f17503a7) that started this folder could not be read when it was written, so anything listed only there is not included yet.
