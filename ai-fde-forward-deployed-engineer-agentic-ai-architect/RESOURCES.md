# 📚 Resources: AI FDE course

[← Sub-project home](README.md) · [Course plan](COURSE-PLAN.md) · [Progress](PROGRESS.md)

Links by day come from [Ed Donner's resources page](https://edwarddonner.com/2026/10/14/ai-fde-the-forward-deployed-engineer-agentic-ai-architect/) (December 2026). He updates it, so check there if a link has moved.

## Start here
| Resource | Use it for |
|---|---|
| [Course on Udemy](https://www.udemy.com/course/ai-fde-forward-deployed-engineer-agentic-ai-architect/) | The videos |
| [ed-donner/undercover](https://github.com/ed-donner/undercover) | **The course repo:** labs, guides, data, product code |
| [Setup instructions](https://github.com/ed-donner/undercover/blob/main/setup/INSTRUCTIONS.md) | Installing the tools, day by day |
| [Guides](https://github.com/ed-donner/undercover/tree/main/guides) | Refreshers: command line, Git, Python, async, debugging, frontend |
| [Slides](https://drive.google.com/drive/folders/1NQAs5rZOcgYquF74Bvt3HlpjheCSjJ6q?usp=sharing) | Ed's slides (Google Drive) |
| [Opening Colab](https://colab.research.google.com/drive/1tyDDXRnhdZll3dLpwuo_r3viQL4FzUwo?usp=sharing) | Week 1 Day 1 notebook |
| [Ed's curriculum](https://edwarddonner.com/curriculum/) | How his courses fit together |
| [Ed's digital twin](https://edwarddonner.com/avatar/) | Answers common questions about the course |
| [Sharing work by pull request](https://edwarddonner.com/pr) | Contributing to `community_contributions/` |
| [Proficient AI Engineer Directory](https://proficientaiengineer.com) | Ed's directory of engineers: [details](https://edwarddonner.com/proficient/) · [submit form](https://proficientaiengineer.com/submit) |
| Follow Ed | [LinkedIn](https://www.linkedin.com/in/eddonner/) · [YouTube](https://www.youtube.com/@edward.donner) |

## Week 1: Become an AI Engineer

**Day 1: Path to FDE**
- [OpenRouter](https://openrouter.ai) · [API keys](https://openrouter.ai/settings/keys) · [privacy settings](https://openrouter.ai/settings/privacy) · [limits](https://openrouter.ai/docs/api_reference/limits) · [terms](https://openrouter.ai/terms)
- [Maze demo](https://maze.edwarddonner.com)

**Day 2: Frontier LLMs & Agents**
- [Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents) (Anthropic) · [LangChain agents](https://docs.langchain.com/oss/python/langchain/agents)
- [Artificial Analysis](https://artificialanalysis.ai) (model comparison) · [METR time horizons](https://metr.org/time-horizons)
- OpenRouter: [structured outputs](https://openrouter.ai/docs/guides/features/structured-outputs) · [prompt caching](https://openrouter.ai/docs/guides/best-practices/prompt-caching)
- [Jev model](https://openrouter.ai/typesafe/jev-1.13) · [video on Jev](https://www.youtube.com/watch?v=kWtheXMA_mE)

**Day 3: Coding Agents & ADLC**
- Claude Code: [memory files](https://code.claude.com/docs/en/memory) · [permission modes](https://code.claude.com/docs/en/permission-modes) · [MCP](https://code.claude.com/docs/en/mcp)
- [OpenCode](https://opencode.ai) · [OpenCode Zen](https://opencode.ai/zen) · [free-model setup video](https://www.youtube.com/watch?v=Ef5zPm7U7So) · [Pi](https://pi.dev)
- [AGENTS.md](https://agents.md) · [Model Context Protocol](https://modelcontextprotocol.io) · [Playwright MCP](https://github.com/microsoft/playwright-mcp) · [GitHub Spec Kit](https://github.com/github/spec-kit)
- [Video on the ADLC](https://www.youtube.com/watch?v=ut-ZwrpPb0U) · [ed-donner/bench](https://github.com/ed-donner/bench)
- Karpathy on [vibe coding](https://x.com/karpathy/status/1886192184808149383) and [coding agents](https://x.com/karpathy/status/2004607146781278521)

**Day 4: Open-Source, Local, Token Cost**
- Run models: [Ollama](https://ollama.com) · [LM Studio](https://lmstudio.ai) · [vLLM](https://docs.vllm.ai) · [llmfit](https://github.com/AlexsJones/llmfit) · [Runpod](https://www.runpod.io)
- [Videos on model parameters](https://www.youtube.com/playlist?list=PLWHe-9GP9SMMdl6SLaovUQF2abiLGbMjs)
- OpenRouter: [provider routing](https://openrouter.ai/docs/guides/routing/provider-selection) · [bring your own key](https://openrouter.ai/docs/guides/overview/auth/byok) · [FAQ](https://openrouter.ai/docs/faq)
- [Bedrock data protection](https://docs.aws.amazon.com/bedrock/latest/userguide/data-protection.html)

**Day 5: Harness Engineering**
- [Context engineering](https://www.philschmid.de/context-engineering) (Philipp Schmid) · [My AI Adoption Journey](https://mitchellh.com/writing/my-ai-adoption-journey) (Mitchell Hashimoto)
- [Harness engineering](https://openai.com/index/harness-engineering/) (OpenAI) · [The Anatomy of an Agent Harness](https://www.langchain.com/blog/the-anatomy-of-an-agent-harness) (LangChain)
- [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) · [Claude Platform keys](https://platform.claude.com/settings/keys) · [Deep Agents](https://docs.langchain.com/oss/python/deepagents/overview) · [LangGraph recursion limit](https://docs.langchain.com/oss/python/langgraph/graph-api#recursion-limit)

## Week 2: Become an AI Architect

**Day 1: Architecture, Evals, Observability**
- Langfuse: [cloud](https://cloud.langfuse.com) · [pricing](https://langfuse.com/pricing) · [tracing LangChain](https://langfuse.com/integrations/frameworks/langchain) · [experiments](https://langfuse.com/docs/evaluation/experiments/experiments-via-sdk)
- [Precision and recall](https://en.wikipedia.org/wiki/Precision_and_recall) · [Cohen's kappa](https://en.wikipedia.org/wiki/Cohen%27s_kappa)

**Day 2: Agentic RAG, MCP, Memory**
- Ed's videos: [agentic RAG with MCP](https://www.youtube.com/watch?v=KdKqMfs-8gs) · [agentic RAG, next level](https://www.youtube.com/watch?v=UmGLirGbKTk) · [building MCP servers](https://www.youtube.com/watch?v=XeEzJM1qOL4)
- [MCP architecture](https://modelcontextprotocol.io/docs/learn/architecture) · [LangChain and MCP](https://docs.langchain.com/oss/python/langchain/mcp) · [Qdrant MCP server](https://github.com/qdrant/mcp-server-qdrant)
- [Context7](https://context7.com) · [glama.ai MCP list](https://glama.ai/mcp/servers) · [A2A protocol](https://a2a-protocol.org)

**Day 3: Durable State & Human in the Loop**
- LangGraph: [overview](https://docs.langchain.com/oss/python/langgraph/overview) · [graph API](https://docs.langchain.com/oss/python/langgraph/graph-api) · [persistence](https://docs.langchain.com/oss/python/langgraph/persistence) · [interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts) · [time travel](https://docs.langchain.com/oss/python/langgraph/use-time-travel)
- [Supabase](https://supabase.com) · [Supabase MCP guide](https://supabase.com/docs/guides/getting-started/mcp)

**Day 4: Agent Teams, Swarms, Fleet**
- [Claude Code agent teams](https://code.claude.com/docs/en/agent-teams) · [Kimi Agent Swarm](https://www.kimi.com/blog/agent-swarm) · [LangSmith Fleet](https://www.langchain.com/langsmith/fleet)
- LangGraph: [Send](https://docs.langchain.com/oss/python/langgraph/graph-api#send) · [retries](https://docs.langchain.com/oss/python/langgraph/fault-tolerance#retries) · [re-execution and idempotency](https://docs.langchain.com/oss/python/langgraph/graph-api#re-execution-and-idempotency)
- [Langfuse scores](https://langfuse.com/docs/evaluation/evaluation-methods/scores-via-sdk)

**Day 5: Self-Improvement, RSI**
- [karpathy/autoresearch](https://github.com/karpathy/autoresearch) · [Self-Taught Optimizer paper](https://arxiv.org/abs/2310.02304) · [validation and test sets](https://scikit-learn.org/stable/modules/cross_validation.html)
- [LangChain human-in-the-loop](https://docs.langchain.com/oss/python/langchain/human-in-the-loop) · [Langfuse sessions](https://langfuse.com/docs/observability/features/sessions)
- Supabase: [auth](https://supabase.com/docs/guides/auth) · [email and password sign-in](https://supabase.com/docs/guides/auth/passwords)

## Week 3: Become an AI FDE

**Day 1: AI Solutions Architect**
- Lifecycle: [LangChain](https://langchain.com/blog/the-agent-development-lifecycle) · [Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/development-lifecycle)
- [RICE prioritisation](https://www.intercom.com/blog/rice-simple-prioritization-for-product-managers/) · [EU AI Act](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai) · [Reasoning models don't always say what they think](https://www.anthropic.com/research/reasoning-models-dont-say-think)
- AWS setup: [sign-up](https://signin.aws.amazon.com/signup?request_type=register) · [free vs paid plan](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html) · [root MFA](https://docs.aws.amazon.com/IAM/latest/UserGuide/enable-mfa-for-root.html) · [IAM](https://docs.aws.amazon.com/IAM/latest/UserGuide/introduction.html) · [CLI install](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html) · [AgentCore](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/what-is-bedrock-agentcore.html)
- [Render free tier](https://render.com/docs/free) · [Fly.io Accident Forgiveness](https://fly.io/blog/accident-forgiveness/)
- Claude data use: [commercial products](https://privacy.claude.com/en/articles/7996868-is-my-data-used-for-model-training) · [consumer plans](https://support.claude.com/en/articles/8325621-i-would-like-to-input-sensitive-data-into-my-chats-with-claude-who-can-view-my-conversations)

**Day 2: Security, Guardrails, API Gateways**
- [The lethal trifecta](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/) · real cases: [GitHub MCP](https://invariantlabs.ai/blog/mcp-github-vulnerability), [Supabase MCP](https://simonwillison.net/2025/Jul/6/supabase-mcp-lethal-trifecta/)
- AgentCore: [Gateway](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/gateway.html) · [Policy](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/policy.html) · [Policy from plain English](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/policy-natural-language.html) · [Identity](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/identity.html)
- [Cedar syntax](https://docs.cedarpolicy.com/policies/syntax-policy.html) · [LangChain middleware](https://docs.langchain.com/oss/python/langchain/middleware/custom) · [LiteLLM gateway](https://docs.litellm.ai/docs/simple_proxy)
- [Lambda Function URLs](https://docs.aws.amazon.com/lambda/latest/dg/urls-configuration.html) · [Mangum](https://mangum.fastapiexpert.com) · [OpenAPI](https://www.openapis.org) · [air gap definition](https://csrc.nist.gov/glossary/term/air_gap)

**Day 3: Enterprise Context Layer & Integrations**
- [Context engineering](https://www.philschmid.de/context-engineering) · [Enterprise context layer](https://atlan.com/know/what-is-the-enterprise-context-layer/) (Atlan) · [Master data and the context layer](https://www.gartner.com/doc/reprints?id=00ThR00000GzkBEUAZ&ct=260921&st=sb) (Gartner)
- AgentCore: [Memory](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory.html) · [memory strategies](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/built-in-strategies.html) · [MCP server targets](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/gateway-target-MCPservers.html)
- [Mem0](https://github.com/mem0ai/mem0) · [knowledge graph memory server](https://github.com/modelcontextprotocol/servers/tree/main/src/memory) · [Function URL auth](https://docs.aws.amazon.com/lambda/latest/dg/urls-auth.html)

**Day 4: Production Deployment**
- AgentCore Runtime: [docs](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agents-tools-runtime.html) · [quickstart](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-get-started-cli.html) · [sessions](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-sessions.html) · [long-running work](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-long-run.html)
- [aws/agentcore-cli](https://github.com/aws/agentcore-cli) · [CDK bootstrap](https://docs.aws.amazon.com/cdk/v2/guide/bootstrapping.html)

**Day 5: Capstone**
- [Copilot graph diagram](https://claude.ai/artifact/BrpwPKxuDwHSevJNUt4tJA) · [its code](https://github.com/ed-donner/undercover/blob/week3day5-end/agent/copilot/graph.py)
- [AWS Resource Explorer](https://docs.aws.amazon.com/resource-explorer/latest/userguide/welcome.html): find anything still running after teardown

## Extra FDE repositories (not part of the course)
Found on GitHub while setting up this folder and chosen from their READMEs. They have not been worked through, so read critically.

| Repository | Use it for |
|---|---|
| [priyankavergadia/fde-cookbook](https://github.com/priyankavergadia/fde-cookbook) | System design recipes with runnable apps, customer skills, FDE interview rounds |
| [amitshekhariitbhu/forward-deployed-engineer-roadmap](https://github.com/amitshekhariitbhu/forward-deployed-engineer-roadmap) | A step-by-step FDE roadmap, including the engagement lifecycle |
| [ombharatiya/ai-system-design-guide](https://github.com/ombharatiya/ai-system-design-guide) | AI system design interviews: RAG, agents, evaluation, case studies |
| [calmrocks/ai-engineer-notebooks](https://github.com/calmrocks/ai-engineer-notebooks) | Framework-free Colab notebooks on a free API |
