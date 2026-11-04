# Detailed teaching requirements

Every lesson must explain concepts fully, with context, examples, and all practical steps. Follow the shared teaching structure in [the Python track's guide](../python_lerning/MENTORING_GUIDE.md); it applies equally here.

For this track, also:

- Every interview, baseline, reflection, and review question must have an explained answer in the same lesson Markdown file: concise spoken answer, step-by-step reasoning, example, and common mistake or tradeoff. State runtime assumptions. Answers remain available for self-study even before a mentoring session.

- Explain the business data, schema, null behavior, and expected result before transformations.
- Distinguish local Python code, Spark column expressions, driver coordination, and distributed execution.
- Show notebook setup, required imports, cell order, actions, expected output, and how to inspect plans or metrics.
- Explain each transformation and why it was selected. Discuss ordering, duplicates, shuffle, memory, and correctness where relevant.
- State runtime/compute assumptions and verify version-specific claims using official documentation when preparing lessons.
- Include complete worked examples, then separate exercises with hints. Do not replace explanations with a list of APIs.
- Distinguish syntax checks from execution on Spark. Use tiny fixtures for examples and discuss how production scale changes the design.

Preserve the 30-minute core session, with optional deep dives or follow-up sessions for additional detail.
