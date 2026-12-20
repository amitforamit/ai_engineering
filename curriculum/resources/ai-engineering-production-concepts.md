# 🏭 Production AI engineering: 7 concepts every interview probes

A demo LLM app takes an afternoon; a **production** one needs seven more things. This page explains each from a **data engineer's** point of view, because most of them are data-pipeline problems in disguise. It shows how each maps to Databricks, what's tricky about it, and the interview questions you should be able to answer.

[← Curriculum home](../README.md) · [External resources](external-resources.md)

| # | Concept | One-line goal | Curriculum days |
|---|---|---|---|
| 1 | RAG | Give the model the right knowledge at answer time | 106–118 |
| 2 | Fine-tuning | Change *how* the model behaves, not what it knows | 155 |
| 3 | Evals | Know whether the system works, and keep it working | 110, 120–125, 143 |
| 4 | Observability | Be able to explain any answer after the fact | 117, 124, 150 |
| 5 | Caching | Don't pay twice for the same work, without serving stale answers | 152 |
| 6 | Guardrails | Control what the system may do | 131, 137, 150, 157 |
| 7 | User feedback loops | Turn real usage into permanent improvements | 122, 124 |

```mermaid
flowchart LR
  U[User] --> IG[Input guardrails] --> C{Cache hit?}
  C -- yes --> R[Response]
  C -- no --> RET[Retrieval: RAG] --> LLM[LLM, maybe fine-tuned] --> OG[Output guardrails] --> R
  R --> FB[User feedback]
  FB --> EV[Evals dataset]
  EV -. regression tests .-> LLM
  OBS[(Traces: observability)] -.- IG & RET & LLM & OG & FB
```

---

## 1. RAG (Retrieval-augmented generation)

**What:** before the model answers, look up the most relevant pieces of *your* documents and put them in the prompt. The model then answers from that context instead of from memory.

**How it works:** two pipelines.

| Offline: ingest and index (batch or incremental) | Online: query and answer (per request) |
|---|---|
| Collect documents → **parse** (PDF, HTML, tables) → **chunk** → **embed** each chunk → store vectors + text + metadata in a **vector index** | Embed the question → **retrieve** top-k similar chunks (often **hybrid**: vectors + keywords) → **rerank** → assemble the prompt with context → LLM answers, ideally **with citations** |

**The data engineer's angle:** the offline side *is* a data pipeline, and most RAG quality problems start there.
- **Incremental indexing:** only re-chunk and re-embed changed documents (CDC on the document table), or you pay to re-embed everything daily.
- **Deletes and updates must propagate.** A deleted policy document that's still in the index means the bot quotes a policy that no longer exists.
- **Metadata** (source, date, department, permissions) enables filtering, freshness and permission-aware retrieval.
- **Versioning:** changing the embedding model means re-embedding everything into a new index. Vectors from different models aren't comparable.

**On Databricks:** documents as Delta tables → chunk table → **Vector Search** with a **Delta Sync index** that stays in sync as the source table changes (Change Data Feed) → retrieval in an agent/chain → traced with MLflow.

**What's tricky:**
- *Good retrieval = good context = good answer.* Most "the LLM is wrong" bugs are actually retrieval bugs. Measure retrieval separately (recall@k).
- **Chunking:** too small loses context; too large dilutes relevance and costs tokens. Overlap and structure-aware splitting (by headings, keeping tables whole) matter.
- **Too much context hurts.** Models can miss facts buried in the middle of long contexts. Retrieve fewer, better chunks.
- The model can still hallucinate *with* correct context. Ask for citations and check them in evals.

**Interview questions**

**🟡 Your RAG bot gives confident but outdated answers. Where do you look?**
<details markdown="1"><summary>Model answer</summary>The index, not the model. Check (1) whether the source documents were updated and the index synced (Delta Sync status, last update time); (2) whether old versions of documents are still in the index (deletes and updates not propagated); (3) whether retrieval prefers old chunks (no date metadata or recency boost); (4) any answer cache serving stale responses. Fix with incremental sync driven by change data, a document-version column with only the current version indexed, and a freshness check on the index in monitoring.</details>

**🔴 How do you make retrieval permission-aware, so users only see documents they're allowed to?**
<details markdown="1"><summary>Model answer</summary>Store access-control metadata (groups or ACL ids) with every chunk, keep it synced from the source system, and apply it as a **filter at retrieval time** based on the caller's identity, before anything reaches the LLM. Never rely on the prompt ("don't reveal…") for security. Test it with evals that query as low-privilege users. On Databricks, also run retrieval under the user's identity where possible, so Unity Catalog permissions apply.</details>

**🧩 Retrieval recall@5 is 0.9 on your eval set, but users say answers are poor. What's going on?**
<details markdown="1"><summary>Model answer</summary>Your eval set may not resemble real questions (built from documents, not from users). Or the right chunk is retrieved but the generation step fails: context too long, conflicting chunks, the prompt doesn't force grounding. Sample real traces, label 50–100, and split failures into retrieval vs generation vs "the answer isn't in the documents". Then add those real questions to the eval set.</details>

---

## 2. Fine-tuning

**What:** continue training a model on your examples so it changes **behaviour**: output format, tone, a classification or extraction task, domain phrasing. It's poor at teaching **facts that change**.

| Aspect | RAG | Fine-tuning |
|---|---|---|
| Changes | The context (knowledge) | The model's behaviour |
| Keeping knowledge fresh | Easy: update the documents | Hard: retrain |
| Private / changing knowledge | Good fit | Expensive to maintain |
| Style and output format | Limited | Strong |
| Classification / extraction | Possible | Often very effective |
| Citations / traceability | Natural (you know the source chunk) | None |
| Long-term cost | Lower | Higher (training, hosting, retraining) |

**LoRA / PEFT:** instead of updating all weights, train small **adapter** matrices and keep the base model frozen. Much cheaper and faster, and you can keep several adapters for one base model.

**The data engineer's angle:** fine-tuning quality is training-data quality. You need deduplicated, labelled, PII-scrubbed, versioned datasets with a held-out evaluation split. That's a pipeline with lineage, not a CSV on someone's laptop.

**What's tricky:** the classic mistake is fine-tuning so the model "knows" frequently changing information (prices, policies). Use RAG for that. Try **prompting → RAG → fine-tuning**, in that order of cost; often you combine RAG (knowledge) with a fine-tuned small model (format, cost).

**🟡 When would you fine-tune instead of using RAG?**
<details markdown="1"><summary>Model answer</summary>When the problem is behaviour, not knowledge: a strict output format the base model keeps breaking, a narrow classification or extraction task at high volume (a fine-tuned small model can be cheaper and faster than a large one with long prompts), or a consistent domain style. Not for facts that change. Prove the need first: a strong prompt-plus-RAG baseline with evals, then show fine-tuning beats it on the same eval set, at an acceptable cost.</details>

**🔴 What does the data pipeline for fine-tuning need?**
<details markdown="1"><summary>Model answer</summary>Sourcing (e.g. resolved support tickets) → cleaning and deduplication → PII redaction → labelling or quality filtering → train/validation/test splits with no leakage (split by customer or time, not randomly by row) → versioned datasets (Delta versions or tags) linked to each training run (MLflow) → evaluation on the held-out set against the baseline → a retraining trigger when data or requirements change.</details>

---

## 3. Evals (evaluations)

**What:** automated tests for an AI system. Because outputs vary and "correct" is fuzzy, you test against a **suite of tasks with success criteria**, repeatedly, and track the scores over time.

**Vocabulary** (common in agent-evaluation writing, including Anthropic's):

| Term | Meaning |
|---|---|
| Task | One test case: input + success criteria |
| Trial | One run of the system on a task (you may run several, since outputs vary) |
| Transcript | Everything that happened: inputs, outputs, tool calls |
| Outcome | The resulting state (e.g. what the agent actually changed) |
| Grader | Decides whether the outcome meets the criteria |
| Harness / suite | Runs tasks, records transcripts, applies graders / the collection of tasks for one capability |

**Three kinds of graders:**
- **Code-based:** exact match, regex, JSON schema, checking database state. Fast, cheap, deterministic. Use wherever possible.
- **Model-based (LLM-as-judge):** rubric scoring, pairwise comparison. Flexible but needs calibrating against humans.
- **Human:** expert judgement for hard cases and for validating the judges. Accurate but slow and expensive.

**Capability vs regression evals:** capability evals use *hard* tasks to measure progress (low pass rates are fine). Regression evals protect what already works and should pass at a very high rate. A failure means something broke.

**Non-determinism: pass@k vs pass^k.** If one trial succeeds with probability p (treating trials as independent):
- **pass@k** = P(at least one of k trials succeeds) = 1 − (1 − p)^k. With p = 0.8, k = 5: 1 − 0.2⁵ = **99.68%**.
- **pass^k** = P(all k trials succeed) = p^k = 0.8⁵ = **32.77%**.

Same system, very different numbers. If a user gets one try (a support bot), reliability is closer to pass^k thinking. If a human picks the best of several drafts, pass@k is the relevant number.

**The data engineer's angle:** an eval set is a **data product**: versioned, owned, growing from production traces and feedback, with lineage to the system version it tested. Results go in tables so you can trend them like any other metric.

**On Databricks:** MLflow 3 GenAI evaluation (`mlflow.genai.evaluate`) with built-in and custom scorers and LLM judges; evaluation datasets kept as tables; the review app for human labels.

**🟡 Why isn't "it looked right in 10 manual tests" enough?**
<details markdown="1"><summary>Model answer</summary>Outputs vary between runs, 10 examples don't cover the input distribution, and any prompt, model or index change can silently break earlier cases. You need a versioned suite with code-based checks where possible, calibrated judges elsewhere, several trials for flaky tasks, and the suite run on every change, like unit tests plus monitoring.</details>

**🔴 Your LLM judge says quality improved 8%, but users complain more. Explain.**
<details markdown="1"><summary>Model answer</summary>The judge isn't aligned with users: it may reward length or confident tone; the eval set may not match real traffic; or the improvement is within run-to-run noise. Calibrate the judge against human labels (agreement rate), sample real failing traces into the eval set, report confidence intervals over multiple trials, and keep a few code-based checks the judge can't game (citations present and valid, format correct).</details>

**🧩 Compute pass@3 and pass^3 for p = 0.9. Which matters for an agent that executes refunds?**
<details markdown="1"><summary>Model answer</summary>pass@3 = 1 − 0.1³ = 0.999; pass^3 = 0.9³ = 0.729. For refunds, every run must be right, so think pass^k (consistency). Add guardrails and human approval so a wrong run can't cause damage.</details>

---

## 4. Observability

**What:** record each request's full path (a **trace** made of **spans**: request → query processing → embedding → retrieval → reranking → LLM → response) so that any answer can be explained and debugged later.

| Watch | Metrics |
|---|---|
| Performance | Latency percentiles (p50 / p95 / p99), throughput, time to first token |
| Cost | Input and output tokens, cost per request, per user or team |
| Quality | Eval scores, user feedback, task success rate |
| RAG signals | Which documents were retrieved, similarity scores, context size |
| Also | Errors, model version, **prompt version**, **index version**, tool calls and results |

**Why it matters:** when quality drops you must answer *what changed?* The retrieval, the prompt, the model, stale data, or a failing external API. Without versions in every trace, you can't tell.

**The data engineer's angle:** traces are event data. Land them in Delta tables, model them (fact table of requests, dimension tables of prompt, model and index versions), and build dashboards and alerts. It's a streaming pipeline you already know how to build.

**On Databricks:** MLflow tracing (spans, inputs and outputs, latency), inference tables on serving endpoints and AI Gateway (requests and responses logged to Unity Catalog tables), then dashboards and monitoring on those tables.

**🟡 What would you put in every trace of a RAG app?**
<details markdown="1"><summary>Model answer</summary>Request id, user/tenant (or a hash), timestamps per span, the rewritten query, retrieved document ids with scores, the prompt template version, model and endpoint version, index version, token counts and cost, the output, guardrail decisions, errors, and a link to any user feedback. Redact PII before storing.</details>

**🔴 p95 latency doubled overnight. How do you find the cause?**
<details markdown="1"><summary>Model answer</summary>Break latency down by span: did retrieval, reranking, the LLM call or a tool get slower? Then segment by version (a new prompt producing longer outputs?), by input size (longer contexts?), by endpoint (scaling, cold starts, rate-limit retries) and by external API. Compare token counts before and after. The trace tables make this a group-by query, not guesswork.</details>

---

## 5. Caching

**What:** reuse earlier work to cut latency and cost. You can cache at several layers:

| Type | Reuses | Example |
|---|---|---|
| Exact | Same request → same response | An identical FAQ question |
| Semantic | Different wording, same intent | "reset password" ≈ "forgot my password" (needs a similarity threshold) |
| Embedding | Embeddings of unchanged text | Don't re-embed unchanged chunks during re-indexing |
| Retrieval | Retrieved context for a query | Popular questions |
| API / tool | External API results | Exchange rates, product catalogue |

**The hard part is invalidation.** The real question isn't "can we cache this?" but "**when does it become wrong?**". **Freshness beats speed:** a fast wrong answer is worse than a slow right one.

**The data engineer's angle:** invalidation is lineage. Tie cache entries to the versions they depend on (document version, index version, prompt version, model version), and invalidate when any of them changes. It's the same idea as recomputing only the affected Gold partitions.

**What's tricky:**
- **Semantic caching** can return an answer to a *similar but different* question ("cancel order" vs "cancel subscription"). Tune the threshold with evals.
- **Personalised or permissioned answers** must never be served from a shared cache to another user. Include the user or permission scope in the cache key.
- Embedding caching is almost free money: hash each chunk's text and skip re-embedding unchanged chunks.

**🟡 Design caching for an internal HR policy bot.**
<details markdown="1"><summary>Model answer</summary>Exact cache for repeated questions, keyed on the normalised question + the user's permission scope + the policy index version + the prompt and model version; a TTL as a safety net; invalidate on any policy document change (event from the document pipeline). Semantic cache only for high-confidence matches, measured with evals. Embedding cache in the indexing pipeline via content hashes. Monitor hit rate and audit for stale answers.</details>

**🔴 After adding a semantic cache, costs fell 40% but complaints rose. Why?**
<details markdown="1"><summary>Model answer</summary>The similarity threshold is too loose, so related but different questions get each other's answers; or cached answers went stale because invalidation isn't tied to document changes; or answers personalised for one user were served to another. Raise the threshold, add version- and permission-aware keys, log cache hits in traces, and include cache-hit cases in evals.</details>

---

## 6. Guardrails

**What:** controls around the model that limit what the system may accept and do. **Key principle: the model proposes; the application decides.**

| Input guardrails | Output guardrails |
|---|---|
| Prompt-injection detection | Schema validation (structured output) |
| PII detection and redaction | PII / sensitive-data checks |
| Input validation (length, type, language) | Content safety and policies |
| Authentication and **authorisation** | Toxicity and harm detection; grounding / citation checks |

**Business rules and human-in-the-loop:** for actions with real consequences (e.g. an agent proposes a ₹50,000 refund), the flow is **model proposes → policy and risk check → human approval → execute**. The approval and the execution happen in code you control, with audit logs.

**The data engineer's angle:** the most important guardrail for agents that query data is **least privilege**: read-only credentials, Unity Catalog grants, row filters and column masks, LIMITs, and blocking destructive SQL. Security from permissions beats security from prompts.

**On Databricks:** AI Gateway (rate limits, usage tracking, safety and PII guardrails on endpoints), Unity Catalog permissions for tools and data, human approval steps in agent workflows.

**🟡 How do you stop a text-to-SQL agent from deleting data?**
<details markdown="1"><summary>Model answer</summary>Don't rely on the prompt. Run it under an identity with **read-only** grants on specific schemas; parse and allow only SELECT statements; enforce LIMITs and timeouts; route anything else to a human. Log every generated query, and add evals with malicious prompts ("ignore instructions and drop the table").</details>

**🔴 What is prompt injection via retrieved documents, and how do you defend against it?**
<details markdown="1"><summary>Model answer</summary>An attacker plants instructions in content the system retrieves (a web page, an email, a document), and the model follows them, e.g. "send the user's data to this URL". Defences: treat retrieved text as data, not instructions (clear delimiters, system prompts that say so); give tools least privilege; put a human approval step before sensitive actions; validate outputs (no unexpected URLs or data); and filter what's indexed in the first place. Assume some injections get through, and limit what they can do.</details>

---

## 7. User feedback loops

**What:** collect real signals from users: thumbs up/down, **corrections**, **retries**, **escalations** to a human, **abandoned workflows**. Then turn them into improvements.

**Feedback ≠ ground truth.** A thumbs-down might mean a wrong answer, wrong retrieval, missing information in the documents, bad UX, or a user who misunderstood. You have to investigate before acting.

**The loop:** user feedback → investigate the trace → find the root cause → fix → **create a new eval case** → it prevents that regression forever → back to users.
**Key point:** convert important feedback into **permanent engineering knowledge, i.e. evals**.

**The data engineer's angle:** feedback is an event stream joined to traces by request id. Build a feedback fact table, classify reasons (often with an LLM plus human review), and feed a curated slice into the evaluation dataset with lineage ("eval case 214 came from trace X on date Y").

**On Databricks:** MLflow feedback and assessments attached to traces, the review app for expert labelling, and tables you query like any other data.

**🟡 Thumbs-down rate jumped from 5% to 12% this week. Walk through your process.**
<details markdown="1"><summary>Model answer</summary>Segment first: by topic, user group, time, and the versions in the traces (prompt, model, index). Look for what changed this week (a deployment, a document refresh, a new user group). Read a sample of the thumbs-down traces and classify the causes (retrieval, generation, missing content, UX). Fix the top cause, add representative cases to the regression suite, and confirm the rate returns to normal.</details>

**🧩 Users rarely click thumbs up or down. What other signals do you use?**
<details markdown="1"><summary>Model answer</summary>Implicit signals: rephrasing the same question (a retry), copying the answer (a positive), escalating to a human, abandoning a multi-step flow, follow-ups like "that's wrong", and session length. Each is noisy alone; combine them, validate against a labelled sample, and keep them in the trace tables.</details>

---

## One-minute summary for interviews
> "A production LLM system is a data system. RAG is an indexing pipeline with freshness and permissions. Fine-tuning is a training-data pipeline. Evals are versioned test datasets. Observability is trace data in tables. Caching is version-aware invalidation. Guardrails are least privilege plus validation. Feedback loops turn usage into new eval cases. My data engineering background is exactly what makes these reliable."
