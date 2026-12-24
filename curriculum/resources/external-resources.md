# 📚 External resources, mapped to the curriculum

Free, high-quality resources (16 interactive visual guides and 5 GitHub repositories), each placed in the week where it helps most. They're **optional extras**: use them when a concept doesn't click from the lesson alone, or on a weekend. Lessons for these weeks link here from their "Go deeper" section.

[← Curriculum home](../README.md) · [Syllabus](../SYLLABUS.md) · [Production AI concepts](ai-engineering-production-concepts.md)

> **How to use a visual guide:** don't just watch. Change one thing (a weight, a word, a layer), predict what will happen, then check. Ten minutes of poking beats an hour of reading.

---

## Quick index

| Resource | What you do with it | Best week |
|---|---|---|
| [3Blue1Brown: Neural Networks](https://www.3blue1brown.com/topics/neural-networks) | Watch a network recognise a handwritten digit; the clearest intuition for layers, gradient descent and backpropagation | 15 (prep) |
| [Andrej Karpathy: Neural Networks, Zero to Hero](https://karpathy.ai/zero-to-hero.html) | Build a tiny autograd engine (micrograd), then a small GPT, in code | 15 (deep track) |
| [TensorFlow Playground](https://playground.tensorflow.org) | Train a small network in the browser and watch the decision boundary form | 15 (prep) |
| [MLU-Explain (Amazon)](https://mlu-explain.github.io) | Interactive explainers: decision trees, train/test split, precision/recall, ROC… | 15 (prep), 18 |
| [Seeing Theory (Brown University)](https://seeing-theory.brown.edu) | Probability and statistics by playing: coin flips, distributions, inference | 15 (prep), 18 |
| [Explained Visually (Setosa)](https://setosa.io/ev/) | Drag vectors and see matrix transformations, eigenvectors, PCA | 15 (prep), 16 |
| [Tiktokenizer](https://tiktokenizer.vercel.app) | Type text and see exactly how it splits into tokens (and why tokens ≠ words) | 15 |
| [The Illustrated Transformer (Jay Alammar)](https://jalammar.github.io/illustrated-transformer/) | The classic picture-by-picture walk through self-attention | 15 |
| [Transformer Explainer (Georgia Tech Polo Club)](https://poloclub.github.io/transformer-explainer/) | A real small GPT running in your browser; trace attention between tokens | 15 |
| [LLM Visualization (Brendan Bycroft)](https://bbycroft.net/llm) | Follow one token through every matrix of a model, in 3D | 15 |
| [HF Viewer](https://hfviewer.com) | Zoom into real open-model architectures layer by layer | 15, 23 |
| [Embedding Projector (TensorFlow)](https://projector.tensorflow.org) | Rotate a 3D cloud of word embeddings; find nearest neighbours | 16 |
| [Visual guide to attention variants (Sebastian Raschka)](https://magazine.sebastianraschka.com) | MHA vs GQA vs MQA: how attention heads share keys and values (search the magazine for "attention variants") | 22, 23 |
| [LLM Inference Handbook (Modular)](https://handbook.modular.com) | Watch inference go from prefill to decode; batching, KV cache, latency | 22 |
| [A Visual Guide to Mixture of Experts (Maarten Grootendorst)](https://newsletter.maartengrootendorst.com) | How a router sends each token to a few experts | 23 |
| [Neuronpedia](https://www.neuronpedia.org) | Inspect the features inside a model (interpretability) | 23 (curiosity) |

| GitHub repository | Use it for | Best weeks |
|---|---|---|
| [rasbt/LLMs-from-scratch](https://github.com/rasbt/LLMs-from-scratch) | Build a GPT-style LLM in PyTorch, chapter by chapter (tokenizer → attention → pre-training → fine-tuning) | 15–16 deep track, 23 |
| [microsoft/generative-ai-for-beginners](https://github.com/microsoft/generative-ai-for-beginners) | 21 short lessons on building GenAI apps (prompting, RAG, agents, security) | 15–17 supplement |
| [Shubhamsaboo/awesome-llm-apps](https://github.com/Shubhamsaboo/awesome-llm-apps) | 100+ runnable agent and RAG app examples: project ideas and reference code | 17–24 |
| [donnemartin/system-design-primer](https://github.com/donnemartin/system-design-primer) | General system design: scaling, caching, queues, consistency, plus worked designs | 12–14, 23, 26 |
| [yangshun/tech-interview-handbook](https://github.com/yangshun/tech-interview-handbook) | Interview process, coding patterns, behavioural answers, résumé tips | 14, 26–27 |

**A word of caution on example repos:** collections like awesome-llm-apps are great for ideas but vary in quality. Read the code critically. Is there evaluation? Error handling? Secrets kept out of code? Spotting those gaps is itself interview practice.

---

## By week

### Weeks 3–4: Spark internals and performance
Official pages for the next time a job is slow (from a post you shared, with its shortened links replaced by the originals). Start at the stage that takes the most time and let its metrics decide which page you open.
- **[Databricks: Diagnose cost and performance issues using the Spark UI](https://docs.databricks.com/aws/en/optimizations/spark-ui-guide):** the step-by-step method (Days 15–20, lab A1).
- **[Longest stage](https://docs.databricks.com/aws/en/optimizations/spark-ui-guide/long-spark-stage) → [skew or spill](https://docs.databricks.com/aws/en/optimizations/spark-ui-guide/long-spark-stage-page) → [is it I/O bound?](https://docs.databricks.com/aws/en/optimizations/spark-ui-guide/long-spark-stage-io) → [slow stage with little I/O](https://docs.databricks.com/aws/en/optimizations/spark-ui-guide/slow-spark-stage-low-io)** (small files, slow UDFs, inefficient joins): Days 19–22.
- **[Apache Spark: SQL performance tuning](https://spark.apache.org/docs/latest/sql-performance-tuning.html):** AQE, join strategy hints, statistics and partition tuning (Days 17–18).
- **[Databricks: liquid clustering](https://docs.databricks.com/aws/en/tables/clustering)** and **[deletion vectors](https://docs.databricks.com/aws/en/tables/features/deletion-vectors):** current guidance for layout and fast MERGE (Days 24 and 30).

### Week 14: Data engineering interview sprint
- **system-design-primer:** read the sections on caching, asynchronism (queues), and consistency/availability. Data engineering design rounds borrow these ideas.
- **tech-interview-handbook:** the behavioural-interview and "questions to ask the interviewer" sections; pair them with [07-behavioral.md](../../01-data-engineering/interview-prep/07-behavioral.md).

### Week 15: LLM foundations for engineers
**Before Day 99 (a weekend, ~2 hours, optional):** the math intuition that makes everything after this easier.
1. Setosa: matrix multiplication and eigenvectors (15 min).
2. 3Blue1Brown: the first two neural-network chapters (40 min).
3. TensorFlow Playground: make a network separate the spiral dataset; notice what more layers and features change (20 min).
4. Seeing Theory: "Basic probability" and "Probability distributions" (20 min).

**During the week:**
- **Tiktokenizer** (with Day 99/100): count tokens for English, Hindi and code. Why does Hindi cost more tokens? (Token count drives cost and context limits.)
- **The Illustrated Transformer**, then **Transformer Explainer**: what Q, K and V are, and why attention lets "it" refer to "animal".
- **LLM Visualization:** follow one token through the whole model once.
- **Deep track (optional, runs alongside Weeks 15–16):** Karpathy's micrograd video, then *LLMs-from-scratch* chapters 2–4 (tokenisation, attention, a GPT model).
- **Supplement:** microsoft/generative-ai-for-beginners lessons on prompt engineering.

### Week 16: Embeddings and retrieval
- **Embedding Projector** (with Day 106): search a word, look at its nearest neighbours, and switch between PCA and t-SNE. Similar meaning = nearby vectors; that's what vector search uses.
- **Setosa PCA explainer:** what dimension reduction keeps and loses.

### Week 17: RAG applications
- **[Production concepts: RAG](ai-engineering-production-concepts.md#1-rag-retrieval-augmented-generation)**: the ingest-and-index vs query-and-answer split, and the common failures.
- **microsoft/generative-ai-for-beginners:** the RAG lesson, as a second explanation.
- **awesome-llm-apps:** pick one RAG example and list what it lacks for production (evaluation, permissions, incremental indexing).

### Week 18: Evaluation and quality
- **[Production concepts: Evals](ai-engineering-production-concepts.md#3-evals-evaluations)** and **[Feedback loops](ai-engineering-production-concepts.md#7-user-feedback-loops)**.
- **MLU-Explain:** precision/recall and ROC curves; the same thinking applies to retrieval metrics (recall@k) and judges.
- **Seeing Theory:** "Frequentist inference": why one eval run isn't enough when outputs vary (connects to pass@k).

### Weeks 19–20: Agents
- **[Production concepts: Guardrails](ai-engineering-production-concepts.md#6-guardrails)** (Days 131, 137): "the model proposes, the application decides".
- **Stanford CS329Z lectures** ([field note 14.6](field-notes.md#146-six-stanford-lectures-on-agents)): tools and MCP, agent design patterns (ReAct, CodeAct), multi-agent systems, agent safety. RAG (Weeks 16–17) and LLM-as-a-judge (Week 18) lectures are in the same note.
- **awesome-llm-apps:** read two agent examples; sketch their tool schemas and where a human approval step belongs.

### Week 21: Project 3 (data incident agent)
- **[Production concepts: Observability](ai-engineering-production-concepts.md#4-observability)**: what to trace in every agent run.

### Week 22: LLMOps and deployment
- **LLM Inference Handbook:** prefill vs decode, why time-to-first-token and tokens-per-second are different metrics, batching and the KV cache (Days 149, 152).
- **Raschka's attention variants:** why grouped-query attention (GQA) shrinks the KV cache, so serving is cheaper.
- **[Production concepts: Caching](ai-engineering-production-concepts.md#5-caching)** (Day 152) and **[Observability](ai-engineering-production-concepts.md#4-observability)** (Day 150).

### Week 23: Advanced topics and AI system design
- **[Production concepts: Fine-tuning vs RAG](ai-engineering-production-concepts.md#2-fine-tuning)** (Day 155).
- **Mixture of Experts guide:** why a model can have huge total parameters but cheap inference (only a few experts run per token).
- **HF Viewer:** compare two open models' architectures (layers, attention type, MoE or dense).
- **Neuronpedia** (curiosity): what "features" inside a model look like.
- **system-design-primer:** reuse its framework for Days 159–160 AI system design.
- **LLMs-from-scratch:** the fine-tuning chapters, to see LoRA-style training concretely.

### Week 24: Model training: CPT, post-training and multimodal LLMs
- **[rasbt/LLMs-from-scratch](https://github.com/rasbt/LLMs-from-scratch):** the pre-training, classification fine-tuning and instruction fine-tuning chapters, plus its LoRA and preference-tuning (DPO) bonus material (Days 164–166).
- **[Hugging Face TRL](https://huggingface.co/docs/trl) and [PEFT](https://huggingface.co/docs/peft) docs:** the libraries the hands-on uses for SFT, DPO and LoRA adapters.
- **Papers worth one careful read** (abstract, figures, conclusion): [LoRA](https://arxiv.org/abs/2106.09685) (Day 165), [DPO](https://arxiv.org/abs/2305.18290) (Day 166), [CLIP](https://arxiv.org/abs/2103.00020) and [LLaVA](https://arxiv.org/abs/2304.08485) (Day 167).
- **HF Viewer:** open a vision-language model and find its vision encoder, projector and language model (Day 167).
- **Free GPU notebooks:** [Kaggle](https://www.kaggle.com/code) or [Google Colab](https://colab.research.google.com); quotas change, so check them before Day 162.

### Weeks 25–27: Project 4, portfolio, mock sprint
- **awesome-llm-apps:** compare your Project 4 with a similar example; write down what yours does better (evaluation, governance, Databricks-native data pipeline). That's your interview story.
- **tech-interview-handbook:** final behavioural prep and offer negotiation.
