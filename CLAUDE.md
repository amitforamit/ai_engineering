# Project memory: ai_engineering (Amit's learning repo)

Read **[curriculum/AUTHORING_GUIDE.md](curriculum/AUTHORING_GUIDE.md)** before writing or changing any study material. It is the standard for every lesson, case study and lab in this repo and in any course added later.

## Essentials
- Learner: Amit (Pune). SQL + Python comfortable, new-ish to Spark. Goal: interview-ready for Databricks data engineering + AI engineering.
- Curriculum: 26 weeks × 7 days × 1 hour (`curriculum/SYLLABUS.md`), plus a weekly system-design case study (~10 min/day) and ☁️ Azure labs ($10/month budget).
- Environments: Databricks Free Edition (serverless, Spark Connect: no RDD, no Spark UI, ANSI on) daily; paid Azure Databricks only for labs.
- Write one week at a time; ask Amit when something is genuinely unclear; map real interview questions he shares into `curriculum/interview-question-log.md` and the matching day.

## Every new week must
1. Follow the day skeleton and the interview-depth standard (core 🟢🟡🔴🧩 + 🎯 Interview drill+ ≈15 items) in the guide; Day 7 = review + mock.
2. Include its SD-NN system-design case study and any ☁️ lab due.
3. Use verified code and real outputs; keep session IDs `day-NNN`, `SD-NN`, `A<N>` (progress tracking depends on them).
4. Rebuild: `python tools/build_html.py` must print `broken: 0`.
5. Commit locally (`git update-index --add --stdin` + commit as amitforamit). Don't push from Cowork; never commit secrets or `curriculum/course.db`.

## Templates
`tools/templates/day.md`, `day-7-review.md`, `system-design.md`, `azure-lab.md`.
