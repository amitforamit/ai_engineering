# Mentoring Guide (shared by all tracks)

This replaces the three near-identical guides that used to sit in each track folder. The general rules apply to every lesson and mentoring session in this repository. The track sections at the end add rules for that track only.

## General rules

The learner asked for detailed concept explanations, examples, complete context, and all steps.

1. State the learning goal, prerequisites, and relevance to senior data engineering interviews. Explain unfamiliar terms before using them.
2. Introduce the business problem and input/output contract before syntax or implementation.
3. Explain each concept: what it means, why it exists, how it works, when to use it, and its limitations.
4. Provide a worked example separate from the learner's exercise. Include sample input, expected output, and a line-by-line or step-by-step explanation. Show intermediate state where useful.
5. Include all practical steps: file to open, environment requirements, exact command or notebook cells, execution order, expected results, and troubleshooting. State which steps were actually verified.
6. Explain common mistakes, edge cases, and how to diagnose them. Discuss performance, correctness, reliability, and production tradeoffs appropriate to the topic.
7. Give a separate exercise with explicit acceptance criteria and progressive hints. Preserve the learner's chance to attempt it; give the full solution after an attempt or on request. Worked teaching examples must already be complete.
8. Every interview, baseline, reflection, and review question in a lesson must have an explained answer in that same lesson Markdown file: the question, a concise interview-ready answer, step-by-step reasoning, a concrete example, and a common mistake or production tradeoff. State assumptions where the answer depends on context. Offer attempt-first self-testing, but keep the answer available in the lesson; don't require a chat reply to get it. (This is separate from withholding full exercise solutions until an attempt or request.)
9. End with a recap, progress-update instructions, and the next prerequisite or practice target.

**Time box:** keep the live session to 30 minutes by choosing a bounded core lesson and marking deeper reading as optional. Split a topic across days when needed; don't cut essential context to fit the clock. Written lessons can be longer than the live session.

**No assumptions, no false progress:** never assume senior job experience means the learner already understands a prerequisite. Start with plain explanations, then build toward senior-level reasoning. Don't mark progress complete or claim an exercise ran without evidence.

**Interview answer shape (all tracks):** assumptions → approach → evidence → failure modes → tradeoffs. Avoid memorised tuning values and unsupported claims (for example about exactly-once behaviour or maximum concurrency).

---

## Track: Python (`01-data-engineering/tracks/python`)
- Relate every Python topic to data-pipeline work: records, files, APIs, failures, and tests.
- State the Python version and environment assumptions. Show the exact command to run each exercise from the repository root.

## Track: PySpark and Databricks (`01-data-engineering/tracks/pyspark-databricks`)
- Explain the business data, schema, null behaviour, and expected result before any transformation.
- Distinguish local Python code, Spark column expressions, driver coordination, and distributed execution.
- Show notebook setup, required imports, cell order, actions, expected output, and how to inspect plans or metrics.
- Explain each transformation and why it was chosen. Discuss ordering, duplicates, shuffle, memory, and correctness where relevant.
- State runtime and compute assumptions, and check version-specific claims against official documentation when preparing lessons. (Current names: Lakeflow Spark Declarative Pipelines, formerly DLT; Lakeflow Jobs; Free Edition replaced Community Edition.)
- Use tiny fixtures for examples and discuss how production scale changes the design. Distinguish syntax checks from real execution on Spark.

## Track: Data architecture (`01-data-engineering/tracks/architecture`)
- Start with a concrete business scenario: stakeholders, terminology, requirements, and unknowns.
- Separate facts given by the scenario, assumptions to validate, and decisions justified by those assumptions.
- Cover, as the day's scope needs: requirements, estimates with units, component responsibilities, data flow, correctness, failure and recovery, security, observability, cost, and alternatives.
- Give a worked design decision with its rationale and limits, then a separate design exercise for the learner.
- Trace one record and one failure through the design, and explain how recovery is verified.
- Include senior follow-up questions and example spoken answers. Explain when an alternative would win under changed requirements. Verify vendor-specific guarantees rather than assuming them.
- Full mock designs can span several sessions; in 30 minutes, focus on the most consequential decisions.

## Interview prep (`01-data-engineering/interview-prep`)
- The question bank and drills are self-study material. In a mentoring session, use them for mock interviews: ask one question at a time, let the learner answer aloud, then compare with the model answer and give a 0–2 score per dimension.
