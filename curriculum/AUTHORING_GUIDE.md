# ✍️ Authoring guide: how every piece of study material is made

This is the **project memory** for the curriculum: the standard every new lesson, case study and lab follows, so Week 2 (and every later week and course) is built the same way as Week 1. Anyone writing material, whether you, Claude, or another assistant, reads this first.

**Reference implementations (copy their shape):**
- Daily lesson: [Day 1](phase-1-data-engineering/week-01-foundations/day-001-lakehouse-and-databricks.md) (concepts) and [Day 6](phase-1-data-engineering/week-01-foundations/day-006-mini-project-medallion-v0.md) (mini-project)
- Weekly review: [Day 7](phase-1-data-engineering/week-01-foundations/day-007-week-1-review-and-mock.md)
- System design: [SD-01](system-design/SD-01-retail-pos-nightly-batch.md)
- Azure lab: [A0](azure-labs/A0-azure-setup-and-budget-guardrails.md)
- Templates: `tools/templates/` (day, day-7 review, system design, Azure lab)

---

## 1. Who the learner is (design every lesson for this)

| | |
|---|---|
| **Learner** | Amit, Pune. Comfortable with SQL and Python; new-ish to Spark |
| **Goal** | Interview-ready for **Databricks data engineering + AI engineering** roles; real-world projects, tricky scenarios, tricky concepts |
| **Pace** | **1 hour a day, 27 weeks (189 days)**, plus ~10 min/day system design |
| **Environments** | **Databricks Free Edition** daily (serverless, Spark Connect). **Paid Azure Databricks with a $10/month budget** only for ☁️ labs. Local Python/DuckDB/PySpark for drills |
| **Focus** | Databricks platform first; structured AI engineering in Phase 2 |
| **Context** | Indian companies and examples welcome (₹, IST, UPI, Indian retail/telecom); he runs a WhatsApp Business API venture (Dev Hero), useful for streaming/messaging examples |
| **Working style** | Ask when something is genuinely unclear. Deliver **one week at a time**, after he's had a chance to give feedback on the previous week. Real interview questions he shares get answered and mapped into lessons |

---

## 2. Repository layout and naming

```
curriculum/
├── SYLLABUS.md                      189 days; one row per day; ☁️ and 🏗️ markers
├── progress.csv                     one row per day (mirror of the course DB)
├── session-progress.csv             every session (mirror of the course DB)
├── MY-PROGRESS.md                   dashboard page
├── interview-question-log.md        RQ-### real interview questions
├── AUTHORING_GUIDE.md               this file
├── phase-1-data-engineering/week-NN-<slug>/day-NNN-<slug>.md
├── phase-2-ai-engineering/week-NN-<slug>/day-NNN-<slug>.md
├── phase-3-interview-readiness/week-NN-<slug>/day-NNN-<slug>.md
├── system-design/SD-NN-<slug>.md    one per week (catalog in system-design/README.md)
└── azure-labs/A<N>-<slug>.md        ☁️ labs (schedule in azure-labs/README.md)
```

| Rule | Detail |
|---|---|
| Day file names | `day-NNN-` with **3-digit global day number** (Day 8 = `day-008-…`), lowercase hyphenated slug. Week folders `week-NN-<slug>` |
| Session IDs | Derived from file names, **don't change the prefixes**: `day-NNN`, `SD-NN`, `A<N>`. The progress buttons, course DB and My progress page depend on them |
| Titles | First line `# Day N — Title` / `# 🏗️ SD-NN — Title` / `# ☁️ Azure Lab A<N> — Title` (em dash) |
| Links | Relative Markdown links between `.md` files. Anchors are GitHub-style slugs; a heading starting with an emoji gets a leading `-` (e.g. `#-monday--why-the-business-problem-10-min`). The HTML build checks every link and anchor |
| Hidden answers | `<details markdown="1"><summary>Model answer</summary> … </details>`; always `markdown="1"` so Markdown renders inside |
| Diagrams | Mermaid code blocks. In HTML every diagram gets zoom (− / + / reset), drag-to-pan, Ctrl+scroll zoom and a full-screen button automatically (`tools/assets/diagram.js`) |

---

## 3. The daily lesson (Days 1–6 of each week)

**Time budget (60 min):** 🔁 Warm-up 5 · 📖 Learn 20 · 🛠️ Hands-on 25 · 🎯 Interview 10. Wrap-up is part of the last minutes. Plus 🏗️ System design 10 min (extra block). A mini-project day (usually Day 6) can be Learn 10 / Build 35.

**Sections, in this order:**

1. **Header table:** Phase · Week; Time split; You'll need; By the end you can. Then nav: `[← Curriculum home](../../README.md) · [Syllabus](../../SYLLABUS.md) · [Next: Day N+1 →](…)`.
2. **🔁 Warm-up (5 min):** 2–3 recall questions on **earlier days** (spaced repetition), answers hidden.
3. **📖 Learn (20 min):** 3–5 numbered subsections. Each concept: plain-English explanation → *why it exists / what problem it solves* → a concrete example (code or table) → common misconception. Tables for comparisons. Mermaid when a picture helps.
4. **🛠️ Hands-on (25 min):** numbered steps with time estimates; complete code; **expected output after each step** (real numbers, verified); a "find the bug / investigate" step whenever possible; a **Challenge** with hidden solution.
5. **🎯 Interview questions (10 min):** 🟢 Easy ×3 · 🟡 Medium ×3 · 🔴 Hard ×2 · 🧩 Tricky scenario ×1, labelled E1–E3, M1–M3, H1–H2, T1. Full model answers.
6. **🎯 Interview drill+ (extra practice):** about **15 more items** (see §4).
7. **🏗️ System design (10 min): SD-NN part N:** one line pointing to that weekday's part of the week's case study (Mon why · Tue what · Wed how · Thu nuances · Fri failure & trade-offs · Sat build a slice).
8. **📌 Key takeaways:** 4–6 bullets.
9. **✅ Checklist:** what he can now do (checkboxes).
10. **🔗 Go deeper:** docs + **his own course folders** in `I:\Learning\…` (see `01-data-engineering/interview-prep/09-my-resources.md`) + course labs. End with `**Tomorrow:** … [Day N+1 →](…)`.

(The **progress buttons** are added automatically by the HTML build at the top of every day/SD/lab page; don't write them in Markdown.)

---

## 4. Interview depth standard (every daily lesson)

Core block (§3.5) **plus** the 🎯 Interview drill+ block:

| Part | Count | Content |
|---|---|---|
| Intro | — | "How to use" line + **What interviewers are really testing today:** one sentence |
| 🧩 Tricky scenarios | 3–4 (S1…) | Production situations: silent data bugs, failures, performance, governance, "it worked yesterday" |
| 🔍 Predict the output / spot the problem | 2–3 (P1…) | Short code/SQL; ask for output, row counts, or the bug. Use exact numbers |
| 🔗 Follow-up chain | 1 (F1) | One topic, **3 levels deep** (L1 → L2 → L3), the way real interviewers dig |
| ⚡ Rapid-fire | 5 (R1–R5) | One-breath answers |

Rules: every answer hidden; answers explain **why**, give the fix **and** the prevention; mention trade-offs; no vague "it depends" without saying on what. Avoid repeating questions from earlier days (check them). Day 7 adds **Part 2b — Extra cross-topic scenarios** (3, X1–X3) mixing the week's days.

---

## 5. Day 7: weekly review and mock

Header table (Quiz 15 · Tricky scenarios 15 · Mock interview 20 · Reflection 10), "How to use today: no notes first, mark ✅🟡❌".
- **Part 1:** rapid quiz, 15 questions across the week.
- **Part 2:** 2 tricky scenarios (multi-step, with model walkthroughs).
- **Part 2b:** 3 extra cross-topic scenarios.
- **Part 3:** mock interview, 10 questions with a 0–2 rubric each.
- **Part 4:** reflection: weak-spots table, real interview questions this week (link RQ-###), week log, 🏗️ **defend this week's SD** (link to its Sunday section), any ☁️ lab due this week, "Looking ahead" to next week.

---

## 6. Weekly system design (SD-NN)

One per week, **matched to the week's topic** (catalog in `system-design/README.md`), data-engineering perspective, real industry scenario. Sections (headings exactly like SD-01, each with 📅 and time):

1. Header table: Week, Industry, Pipeline type, **The nuance this week teaches**, Time
2. 📅 **Monday — WHY:** company, stakeholder/SLA table (who, needs, by when, cost of wrong/late), why it's hard, the one sentence to remember, interview habit
3. 📅 **Tuesday — WHAT:** functional + non-functional requirements (table), **back-of-the-envelope sizing with arithmetic**, what the numbers imply
4. 📅 **Wednesday — HOW:** Mermaid architecture, component table (what + why this choice), one file/event's journey in words
5. 📅 **Thursday — NUANCES:** 4–6 tricky details, each with the bug it prevents and the fix
6. 📅 **Friday — FAILURE MODES, TRADE-OFFS, COST:** failure table (failure, symptom, defence), trade-off table (A vs B, which and why), rough cost
7. 📅 **Saturday — BUILD A SLICE (~20 min):** runnable cells on Free Edition (or Azure on ☁️ weeks), small synthetic data, **expected outputs**, a deliberate "wrong way first" where possible
8. 📅 **Sunday — DEFEND IT:** timed prompt, interviewer follow-ups table (what a strong answer includes), 0–2 × 5 self-score rubric
9. 🎯 Interview questions 🟢🟡🔴🧩, then "Patterns you now own" + link to next week

After writing: mark ✅ in the catalog, add its patterns to "Patterns you'll collect", link it from that week's SYLLABUS line and Days 1–7.

---

## 7. ☁️ Azure labs

Only for what Free Edition can't do (schedule in `azure-labs/README.md`). Header table: When, **Cost estimate**, You'll need, By the end you have. Always: cost-safe compute (`learning-single-node` policy, jobs compute, auto-terminate), a **✅ Teardown checklist**, a line to log the cost in the cost log, interview questions on the topic. Keep every lab ≤ ~$1–2 and every month under $10. Never leave always-on services (endpoints, warehouses, Event Hubs, Vector Search) running.

---

## 8. Technical correctness rules

- **Free Edition limits:** serverless only, Spark Connect: no RDD API, no `spark.sparkContext`, no Spark UI (query profile instead), ANSI mode on by default, streaming triggers `availableNow`/once only, caching restricted, small quotas (one pipeline per type, one Vector Search endpoint). Write code that runs there, or mark it ☁️ / local.
- **Paths and names:** Unity Catalog three-level names (`workspace.<schema>.<table>`); files in volumes `/Volumes/workspace/default/raw/…`. Money is `DECIMAL`, never DOUBLE.
- **Datasets:** prefer data in the repo (`01-data-engineering/databricks-course/data/`, e.g. `wine-prices.csv`: 32,780 rows; needs `escape='"'`) or small synthetic data created in the notebook. Known-good numbers are in the Week 1 lessons; reuse them consistently.
- **Verify before publishing:** run every SQL/Python example you can (DuckDB, local PySpark 4.x, Python) and put the **real** output in the lesson. For Databricks-only features (Delta history metrics, `read_files`, UC), describe outputs structurally and say what to look for; don't invent exact numbers.
- **Current terminology:** Lakeflow Spark Declarative Pipelines (formerly DLT), Lakeflow Jobs, Unity Catalog, liquid clustering, MLflow 3, Mosaic AI Agent Framework. Search docs when unsure; product facts change.
- **Honesty:** when an example story is illustrative (e.g. behavioural STAR answers), say so.

---

## 8b. SQL practice (interactive drills)

Local SQL practice lives in `01-data-engineering/interview-prep/drills/`: exercises in `drill_tasks.py` (task fields: kind `result`/`state`, setup, verify, repeat, ordered, hints, solution, explain, takeaway), graded in notebooks by `drillkit.py` (`%%sql --check ID`, `dk.hint`, `dk.solution`, `dk.progress`). To add exercises for a new week: add tasks (or a new drill id) to `drill_tasks.py`, add its intro/peek/outro in `tools/make_drill_notebooks.py`, run `course notebooks` (new notebooks only; never `--force` over Amit's answers), and verify every solution passes its own check on DuckDB 1.4+ and 2.x (avoid `relation.fetchone()`, removed in 2.0). Lessons can point to specific exercises, e.g. "practise in drill 01, exercise 1.10".

## 9. Writing style

Plain English, short sentences, active voice. Explain **why** before **how**. Every concept gets a concrete example. Use tables for comparisons, numbered steps for procedures, real numbers instead of "some". Indian context where natural. No filler, no hype. Headings with the emoji conventions above (🔁 📖 🛠️ 🎯 🏗️ ☁️ 📌 ✅ 🔗 📅).

---

## 10. When a new week is written: checklist

1. Folder `phase-X-…/week-NN-<slug>/` with `day-NNN-….md` × 7, following §3–§5 (check the SYLLABUS rows for that week; keep topics consistent, or update SYLLABUS if they change).
2. SD-NN case study (§6); Azure lab(s) due that week (§7).
3. Update: SYLLABUS (links), `system-design/README.md` status, `azure-labs/README.md` status, `interview-question-log.md` if real questions map to the week, previous Day 7's "Looking ahead" and the previous day's "Tomorrow" link.
4. Verify code (§8); then `course build` (Windows; `python3 tools/build_html.py` from Linux) → **must report `broken: 0`**.
5. Check a page in a browser: sidebar, progress buttons, hidden answers, Mermaid.
6. Commit locally (the Cowork environment cannot push; Amit pushes): stage with `git update-index --add --stdin` from a file list (avoids slow `git add -A` on the LLM course folder), then `git -c user.name=amitforamit -c user.email=amitforamit@gmail.com commit`. Never commit `.env`, credentials or `curriculum/course.db`.

---

## 11. Tools

| Tool | What it does |
|---|---|
| `setup_env.bat` · `course <command>` | Create the project `.venv` (Python 3.13, `requirements.txt`; extras `spark`, `ai`, `all`) and run everything through it: `course build`, `serve`, `start`, `drills`, `lint`, `test`, `python`, `pip`, `shell`, `info`. Lessons tell Amit to install packages with `course pip install …` (and add them to `requirements.txt`) |
| `python tools/build_html.py` | Builds `html/` from every `.md`: collapsible sidebar (collapsed by default, scrollable over 7 items), filter, progress widgets on session pages, `assets/sessions.js` manifest for My progress, link + anchor checker |
| `python tools/course_server.py` | Serves the site at http://127.0.0.1:8765; stores progress in `curriculum/course.db` (SQLite: `sessions`, `events`); mirrors to `progress.csv` and `session-progress.csv`; rebuilds the DB from `session-progress.csv` on a new machine |
| `tools/assets/tracker.js` | Progress buttons + My progress dashboard (falls back to browser storage when the server isn't running, then syncs) |
| `tools/templates/` | Starting skeletons for day, Day 7, SD and Azure lab files |

**Other courses:** the same standard applies to any new course or track added to this repo: same lesson skeleton, interview depth, verification and build/commit steps. Give its sessions their own ID prefix only after updating `SESSION_PATTERNS` in `build_html.py`, `ID_RE` in `course_server.py` and the manifest builder.

---

## 12. Current Databricks names (2026) and extra resources

Use the **current product names** and mention the former name once per lesson, since interviewers and older docs still use them (verified table in [field notes §1](resources/field-notes.md#1-databricks-product-names-in-2026)): Declarative Automation Bundles (ex-Asset Bundles), Databricks AI Search (ex-Vector Search), Unity Gateway (ex-AI Gateway), OpenSharing (ex-Delta Sharing), Genie Agents (ex-Genie spaces), Genie Code (ex-Databricks Assistant), Lakeflow Jobs (ex-Workflows), Lakeflow Spark Declarative Pipelines (ex-DLT), AUTO CDC (ex-APPLY CHANGES), Git folders (ex-Repos). Re-check the official name-change page when writing each week.

**Extra resources to weave in** (the SYLLABUS 📚 line for each week lists them):
- [resources/field-notes.md](resources/field-notes.md): lessons from real posts and interview reports. Turn the mapped section into Learn content, scenarios or drill+ questions in that week.
- [resources/external-resources.md](resources/external-resources.md): visual guides and GitHub repos per week; link them under 🔗 Go deeper.
- [resources/ai-engineering-production-concepts.md](resources/ai-engineering-production-concepts.md): RAG, fine-tuning, evals, observability, caching, guardrails, feedback loops. Phase 2 lessons go deeper than this page, never shallower.
- [interview-question-log.md](interview-question-log.md): every RQ and every question in the coverage map must be answerable from the lessons of its mapped week.
- [resources/jd-coverage-map.md](resources/jd-coverage-map.md): job descriptions Amit shares. Follow its "How a new JD is processed" steps; when writing a week, check the map for SYLLABUS rows changed because of a JD and teach the added items, and turn its likely interview questions into that week's questions.
- New screenshots or posts from Amit: verify claims, then add to field notes, the log, drills or the right week. Never copy text; explain in your own words.
