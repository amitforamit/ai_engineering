# Project memory: ai_engineering (Amit's learning repo)

Read **[curriculum/AUTHORING_GUIDE.md](curriculum/AUTHORING_GUIDE.md)** before writing or changing any study material. It is the standard for every lesson, case study and lab in this repo and in any course added later.

## Essentials
- Learner: Amit (Pune). SQL + Python comfortable, new-ish to Spark. Goal: interview-ready for Databricks data engineering + AI engineering.
- Curriculum: 27 weeks × 7 days × 1 hour (`curriculum/SYLLABUS.md`), plus a weekly system-design case study (~10 min/day) and ☁️ Azure labs ($10/month budget).
- Environments: Databricks Free Edition (serverless, Spark Connect: no RDD, no Spark UI, ANSI on) daily; paid Azure Databricks only for labs.
- Write one week at a time; ask Amit when something is genuinely unclear; map real interview questions he shares into `curriculum/interview-question-log.md` and the matching day.

## Every new week must
1. Follow the day skeleton and the interview-depth standard (core 🟢🟡🔴🧩 + 🎯 Interview drill+ ≈15 items) in the guide; Day 7 = review + mock.
2. Include its SD-NN system-design case study and any ☁️ lab due.
3. Use verified code and real outputs; keep session IDs `day-NNN`, `SD-NN`, `A<N>` (progress tracking depends on them).
4. Rebuild: `course build` (Windows) or `python3 tools/build_html.py` (Linux) must print `broken: 0`.
5. Commit locally (`git update-index --add --stdin` + commit as amitforamit). Don't push from Cowork; never commit secrets or `curriculum/course.db`.

## Python environment
- On Amit's Windows PC everything runs from the project venv `.venv` (repo root): create/update with `setup_env.bat` (`spark` / `ai` / `all` extras), run with `course <command>` (`build`, `serve`, `start`, `drills`, `lint`, `test`, `python`, `pip`, `shell`, `info`). Write instructions in lessons that way, e.g. `course python file.py`, `course pip install x`; add new packages to `requirements.txt`.
- Automated or remote runs in a Linux shell can't use the Windows `.venv`: use `python3` (install `requirements.txt` into a throwaway venv outside the repo if packages are missing). Never create a venv inside the repo from Linux.

## Extra material
`curriculum/resources/` (field notes from real posts, visual guides and repos, production AI concepts) and `curriculum/interview-question-log.md` must be woven into the weeks they're mapped to (see the 📚 lines in SYLLABUS and guide §12). Use the 2026 Databricks product names (guide §12).

## Templates
`tools/templates/day.md`, `day-7-review.md`, `system-design.md`, `azure-lab.md`.
