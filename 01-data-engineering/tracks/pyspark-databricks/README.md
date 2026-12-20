# Databricks and PySpark interview mentorship

Teaching standard: [detailed concepts, worked examples, context, and all steps](../../../MENTORING_GUIDE.md). This applies to every current and future lesson.

Audience: a learner preparing for senior data engineer interviews. Learn fundamentals step by step, then defend performance, reliability, governance, and cost decisions.

## Your daily 30 minutes

| Minutes | Activity |
| --- | --- |
| 0-5 | Recall the previous lesson and answer one interview question. |
| 5-12 | Learn one concept using a small example. |
| 12-25 | Implement an exercise and check edge cases. |
| 25-30 | Explain execution behavior and production tradeoffs; log feedback. |

Start with [Day 1](lessons/day_01.md), implement [the notebook exercise](exercises/day_01.py), and record results in [PROGRESS.md](PROGRESS.md). Follow [ROADMAP.md](ROADMAP.md) for the sequence. Thirty sessions are a starting cycle; we will repeat difficult topics rather than rush.

## Mentoring workflow

Message **"Start Databricks PySpark Day 1 - I have 30 minutes."** Later, say **"Continue my Databricks PySpark learning."** Share your solution, output, errors, or execution plan.

I will ask one question at a time, let you attempt it, give incremental hints, and review correctness, Spark reasoning, and senior-level tradeoffs. Solutions follow your attempt or an explicit request. Each session ends with feedback, a concise interview answer, and a next practice target. Keep the progress file updated so another session can resume reliably.

Sessions start when you message; no recurring reminder has been created. During the first session, we will calibrate your Python/SQL/Spark experience, target interview date, cloud, and available compute.

## Practice environment

- Preferred: import `exercises/day_01.py` as a Databricks Python notebook and attach permitted Python/Spark compute. It uses the notebook's existing `spark` session.
- Use synthetic records only. Day 1 reads no external files and writes no tables.
- If you do not have a workspace, start with the written reasoning exercise. We can choose a local Spark setup together; no packages or cloud resources were installed by this folder creation.
- Record your Databricks Runtime, Spark version, and compute type. Feature availability and tuning behavior depend on these; later lessons should use matching official documentation.
- Small `collect()` calls in exercise checks are only for tiny, known fixtures. They are not a pattern for retrieving production datasets.

## Assessment

Score each area 0-2: 0 = needs help, 1 = partly independent, 2 = independent with a clear explanation.

- Correctness and edge cases.
- Spark execution reasoning and evidence from plans/metrics.
- Performance and cost tradeoffs.
- Reliability, data quality, and governance.
- Clear interview communication and explicit assumptions.

These scores guide practice; they do not predict interview outcomes.
