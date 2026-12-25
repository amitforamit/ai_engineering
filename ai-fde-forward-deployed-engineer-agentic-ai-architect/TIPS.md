# 💡 Tips and corrections: AI FDE course

[← Sub-project home](README.md) · [Course plan](COURSE-PLAN.md) · [Resources](RESOURCES.md)

The setup traps and corrections most likely to cost you time or money, summarised from [Ed's resources page](https://edwarddonner.com/2026/10/14/ai-fde-the-forward-deployed-engineer-agentic-ai-architect/) (read December 2026). Read a day's row before its video. The page has the full list, and prices and limits change, so check them there.

## Cost and limits
- **OpenRouter:** the minimum top-up is $5, and card payments add a 5.5% fee (at least $0.80). Free models allow 50 requests a day and 20 a minute; once you have bought $10 of credit, it's 1,000 a day.
- **Free models may train on your prompts** (OpenRouter free models, OpenCode Zen). Never send them private or client data.
- **AWS (Week 3):** needs a card and the **Paid plan**, because the Free plan can't use Bedrock AgentCore. New accounts get $100 of credit, plus up to $100 more for activities. Render is the free route.
- **Supabase free plan:** two active projects, paused after a week without use. You can restore them from the dashboard.

## Every day
- After you check out one of Ed's branches, run `npm install`. If Git complains about local changes, commit them (or `git stash`) and retry.

## By day
| Day | Watch out for |
|---|---|
| W1D3 | `claude mcp add` is private to the current project by default. Use `--scope user` for all projects or `-s project` to share it. Push your build to your own branch, not `main` |
| W1D4 | No product build. If you skip Cerebras, remove the three `qwen_cerebras…` entries from the Part 4 list or you get a `NameError` |
| W1D5 | Lab 1 needs a paid `ANTHROPIC_API_KEY`. To avoid paying, watch Lab 1 and run Lab 2 |
| W2D1 | The optional cleanup cell deletes **every** trace in the Langfuse project, so use a project just for this course |
| W2D3 | `npm run seed` resets the Supabase queue; `uv run -m backend.seed` resets only the local test database |
| W2D4 | Start with 3 parallel agents, not the 25 in the video, especially on free models. If you skip the build, check out `week2day4-end` before Day 5 |
| W2D5 | After switching branch, run `npm run seed` as well as `npm install`. The free lab uses about 40 requests; stop after round 1 (about 25) if you are short |
| W3D1 | Use AWS's **advanced** sign-up. Turn on MFA for the root user. Stay in `us-east-1` all week; if something seems missing, check the region first |
| W3D2 | The Lab 1 hook is `before_agent`, not `before_model` as the video says |
| W3D3 | `UNDERCOVER_API_KEY` belongs to the agent. Never put it in a frontend setting. Stopping here? Set `DELETE_THE_FUNCTIONS` to `True` to remove the Lambda functions |
| W3D4 | Install the CLI version the notebook names. On `week3day4-start`, skip the two `git mv` commands. The first deploy creates a key costing about $1 a month, which Lab 2 deletes. Stop `agentcore dev` before `npm run dev`; both use port 8080 |
| W3D5 | Finish the teardown lab, check AWS spend again over the next day or two, and deactivate your IAM access key |

## Interview points hidden in the corrections
- **Durable execution does not mean exactly once.** After a crash, a step runs again, so it must be safe to repeat: the pay step first checks whether the claim is already paid.
- **Rewinding a checkpoint does not undo the outside world.** Graph state goes back, but a payment stays made. A refund is a separate business action.
- **Guardrails work in layers.** A model check can miss an injection, so the gateway policy and the app both still refuse payments over $1,000.
- **Keep a test set the improvement loop never sees.** Over many rounds, even a held-out set starts to influence the configuration.

## From posts you shared
Posts from December 2026 that fit this course better than the main curriculum. Each is checked in the main course's field notes ([§13](../curriculum/resources/field-notes.md#13-from-posts-december-2026-batch-3), [§14](../curriculum/resources/field-notes.md#14-from-posts-december-2026-batch-4), [§15](../curriculum/resources/field-notes.md#15-from-posts-december-2026-batch-5)).

| Post | Where it fits here | The point to take into an FDE interview |
|---|---|---|
| **Persistent agents** (LangChain): agents that run for days, have goals and serve many people | W2D2 (memory), W2D3 (durable state), W3D2 (guardrails), W3D4 (sessions) | Scope memory by user, agent and organisation; run each request with the right person's credentials; resume from checkpoints after a crash; enforce limits outside the prompt; evaluate the path, not just the final reply ([field note](../curriculum/resources/field-notes.md#138-persistent-agents)) |
| **Pricing a deal by agents and tokens** (*as reported*: an IT services firm priced a ~$100M bid from the number of agents, their runs and their tokens) | W1D4 (token cost), W3D1 (solutions architect) | Be able to cost a workflow before you sell it: runs × steps × tokens × price, plus retries, evals and human review ([field note](../curriculum/resources/field-notes.md#139-pricing-by-agents-and-tokens)) |
| **TOON vs JSON** for token cost | W1D4 (token cost) | Savings are real against pretty JSON on flat data, small or negative against minified JSON on nested data; measure on your own payloads ([field note](../curriculum/resources/field-notes.md#137-toon-vs-json-measure-before-you-switch)) |
| **Unity Ontology** (Databricks, 16 Dec 2026): a governed context layer agents reach through MCP | W3D3 (enterprise context layer) | The course's glossary-and-dictionary MCP server is the hand-built version of what Unity Ontology offers inside Unity Catalog ([field note](../curriculum/resources/field-notes.md#131-unity-ontology-the-context-layer-for-agents)) |
| **Palantir Foundry beginner mistakes** (from a Foundry FDE) | W3D1 (picking use cases), W3D3 (context) | Model real business objects, not source tables; build incrementally; check data health early; start from the decision the app supports ([field note](../curriculum/resources/field-notes.md#1314-palantir-foundry-beginner-mistakes)) |
| **Agents that generate PySpark** | W1D3 (coding agents), W2D4 (agent teams) | A source-to-target spec beats prompt wording; one narrow job per agent (code, orchestration, audit); a person validates before production |
| **Six Stanford CS329Z agent lectures** (RAG, tools and MCP, ReAct/CodeAct, multi-agent, LLM-as-a-judge, safety) | W1D3, W2D4, evals and guardrails days | Know when *not* to add an agent: the multi-agent lecture is the one to quote when a customer asks for five agents and one would do ([field note 14.6](../curriculum/resources/field-notes.md#146-six-stanford-lectures-on-agents)) |
| **Six levels of working with an AI coding agent** (copy-paste → repo pairing → CLAUDE.md + skills + hooks → orchestrator with sub-agents → self-delegating agents in parallel worktrees → a dedicated harness) | W1D3 (coding agents), W2D4 (agent teams), evals and guardrails days | Level 6 is what an FDE builds for a customer: durable state, scoped tool permissions, evals, retry limits and approval gates. Show a working level 3 setup before claiming level 5 ([field note 15.2](../curriculum/resources/field-notes.md#152-six-levels-of-working-with-an-ai-coding-agent)) |
| **"How many of your agents are in production?"** (interview follow-ups: a failed tool call, recovering midway, endless loops, wrong answers) | W2D3 (durable state), W3D2 (guardrails), evals days | Answer with mechanisms: structured tool errors and bounded retries, checkpoints, step/token/time limits outside the model, tracing plus online evals, and approval before risky actions ([RQ-017](../curriculum/interview-question-log.md#rq-017--your-agent-is-in-production-what-happens-when-a-tool-call-fails)) |
| **An "FDE" JD with no AI in it** (Suvinix Tech, 9+ yrs: Spark internals, Databricks, Terraform, client consulting) | W3D1 (solutions architecture) | The FDE title covers two jobs. For a data-platform FDE, lead with Databricks depth and client trade-off conversations; for an AI FDE, lead with shipped agents ([JD-05](../curriculum/resources/jd-coverage-map.md#jd-05--suvinix-tech-forward-deployed-engineer-recruiter-post)) |
