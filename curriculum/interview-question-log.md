# Real Interview Question Log

Real questions from interviews you or your network attend go here. Each one gets a model answer, a difficulty level, a topic, and the curriculum day where it's practised. It then appears in that day's 🎯 Interview section and in the next weekly review.

**How to add one:** share the question in chat (text or screenshot), with the company and round if you know them. It will be answered, filed here and linked into the right lesson.

| Field | Meaning |
|---|---|
| ID | `RQ-###`, in the order received |
| Source | Company / round / date (or "LinkedIn post") |
| Level | 🟢 Easy · 🟡 Medium · 🔴 Hard · 🧩 Tricky |
| Day | Curriculum day where it's practised |

---

## Summary

| ID | Question (short) | Source | Topic | Level | Day |
|---|---|---|---|---|---|
| RQ-001 | Top 2 highest salaries per department | NTT DATA, round 1 (LinkedIn post) | SQL | 🟢 | [8](SYLLABUS.md#week-2--spark-sql-semi-structured-data-and-tricky-types) |
| RQ-002 | Pipeline failed halfway; rerun made revenue jump 40%: why and how to prevent? | Senior DE (LinkedIn post) | Idempotency | 🧩 | [6](phase-1-data-engineering/week-01-foundations/day-006-mini-project-medallion-v0.md) |
| RQ-003 | Your billion-row Delta table returns 10 rows slowly: why? | Senior DE (LinkedIn post) | Delta layout | 🔴 | [24](SYLLABUS.md#week-4--performance-tuning-and-data-layout) |
| RQ-004 | Design an SCD pipeline supporting Type 1 and Type 2 at high scale | Microsoft (LinkedIn post) | Modelling / Delta | 🔴 | [31](SYLLABUS.md#week-5--delta-lake-deep-dive) |
| RQ-005 | Join a 2 TB table with a 200 MB table | Microsoft (LinkedIn post) | Spark joins | 🟡 | [17](SYLLABUS.md#week-3--spark-internals-how-your-code-actually-runs) |
| RQ-006 | Hourly pipeline shows duplicates downstream: debug step by step | Microsoft (LinkedIn post) | Reliability | 🧩 | [41](SYLLABUS.md#week-6--incremental-ingestion-and-structured-streaming-basics) |

Earlier questions from your LinkedIn screenshots (80+) are already answered in the [question bank](../01-data-engineering/interview-prep/02-question-bank.md), and each lesson links the relevant ones.

---

## Entries

<!-- New entries go below, newest first. Template:

### RQ-### · <short title>
- **Source:** <company, round, date>
- **Level / topic / day:** <🟡 Medium> · <topic> · Day <n>
- **Question:** <full wording as asked>

**Model answer:** <short answer first, then explanation and example>

**Follow-ups they may ask:** <list>
-->

### RQ-002 · Rerun after a partial failure inflated revenue by 40%
- **Source:** LinkedIn post by a principal data engineer (Dec 2026)
- **Level / topic / day:** 🧩 Tricky · Idempotency · Day 6
- **Question:** "Yesterday's data pipeline failed halfway. You reran it this morning and suddenly the company's revenue went up by 40%. What went wrong, and how would you prevent it from happening again?"

**Model answer:** the write wasn't idempotent. The failed run had already committed part of the data (appends without one atomic transaction), and the rerun appended the full day again, so those rows were counted twice. To fix the data: remove the duplicates by replacing that date's partition from source, or restore the table to its version before the failed run (Delta `RESTORE`) and rerun once. To prevent it: write with `MERGE` on the business key, or atomically overwrite the date slice (`replaceWhere`); add a uniqueness check on `order_id` that fails the job; reconcile daily totals with the source.

**Follow-ups:** "How would you detect this automatically?" (uniqueness test + reconciliation) · "What if the source itself sends duplicates?" (deduplicate within the batch before the MERGE) · "Is overwrite always safe?" (only for the slice you fully reload).
