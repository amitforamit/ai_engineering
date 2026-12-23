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
