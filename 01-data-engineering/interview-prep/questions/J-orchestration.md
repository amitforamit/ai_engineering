# J. Orchestration and reliability ★★

[← Question bank](../02-question-bank.md) · Concepts: [01 §9–11](../01-concepts-cheatsheet.md#9-orchestration) · Practice: `I:\Learning\airflow\airflow-materials`

---

### J1. How would you design a monitoring system for your data pipelines? ★★

**Short answer:** monitor four signals for every important table (did it run, is it fresh, is the volume normal, did quality checks pass) plus cost. Alert on *risk to the SLA*, not just on failure, and use lineage to see who is affected.

**Example dashboard rows for `gold.daily_sales`:**

| Signal | Metric | Alert when |
|---|---|---|
| Run status | Last run succeeded? Duration vs 14-day median | Failed, or duration > 2× median |
| Freshness | `now − MAX(order_ts)` | > 2 hours during business hours |
| Volume | Rows loaded today vs same weekday last 4 weeks | Outside ±30% |
| Quality | Expectations pass rate; reconciliation diff | Any *fail* rule; diff > 0.1% |
| Cost | DBUs per run (from tags) | > 1.5× the 30-day average |
| SLA | Expected finish 7:30; deadline 8:00 | Not finished by 7:15 |

**Where the data comes from:** Lakeflow job run history and system tables (`system.lakeflow.*`, `system.billing.usage`), pipeline event logs for expectation results, and a small SQL check job writing to a `monitoring.checks` table. Alerts go to Slack or Teams via webhooks, with a runbook link in each alert.

**Follow-up:** *"How do you avoid alert fatigue?"* Use severity levels, alert only on actionable conditions, group related alerts (one upstream failure shouldn't page 12 times), and review noisy alerts weekly.

---

### J2. What would you do if your data pipeline fails during peak business hours? ★★

**Short answer:** communicate first, then restore, then fix properly. Tell affected users the impact and an ETA, check whether a rerun is safe (an idempotent job?), rerun or roll back, verify the numbers, and follow up with a root-cause analysis and a guardrail.

**Example timeline:**
- **10:02** Alert: `gold.inventory` failed. Stores rely on it for restocking.
- **10:05** Message to stakeholders: "Inventory numbers are from 09:00, not current. Investigating, next update 10:30."
- **10:08** Logs: a source file had a new column, and schema enforcement rejected it.
- **10:15** Quick, safe fix: enable additive schema evolution for that column in Bronze and rerun. Safe because the load is a MERGE.
- **10:27** Run succeeds; row counts and totals reconcile with the source. Message: "Resolved, numbers current."
- **Next day:** blameless postmortem. Root cause: the vendor changed the format without notice. Actions: a schema-drift alert, rescue mode in Auto Loader, and a data contract with the vendor.

---

### J3. How do you ensure pipeline reliability and monitoring in production? ★★

**Short answer:** design every task to be safe to retry, make failures visible quickly, and make recovery routine.

**Checklist with examples:**
- **Idempotent writes:** MERGE or `replaceWhere`, so any rerun is safe.
- **Retries with backoff** for transient errors: 3 attempts at 1, 2 and 4 minutes. No retries for logic errors.
- **Timeouts** at about 2× normal duration, so a hung job doesn't block the next one.
- **Concurrency limit of 1** per pipeline, so overlapping runs can't double-write.
- **Checkpoints** for streams and long backfills, so a restart resumes rather than starting over.
- **Tests in CI:** unit tests on transformation functions with tiny DataFrames, plus a dry run on a dev catalog. Databricks Asset Bundles deploy the same job definition to dev, test and prod.
- **Runbooks:** "if X fails, check Y, then rerun with Z". On-call isn't the time to work this out.
- **Observability:** the four signals from J1.

**Example of a retry that's *not* safe:** a task that calls an external API to send customer emails. Retrying after a partial failure sends duplicate emails. Fix: record each email's ID in a sent-log table, and check it before sending (idempotency key).
