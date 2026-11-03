# Day 1: clarify requirements before choosing tools

Goal: turn an ambiguous business request into a small, defensible design outline.

## Prerequisites and vocabulary

No cloud deployment is needed. You should understand a database table, a data pipeline, and a report. A source is where data originates; a sink is a destination. A data contract describes agreed structure and meaning. Freshness describes how current the available data is. Idempotency means repeating the same logical operation produces the same intended business result rather than accumulating duplicate effects.

For a senior Python data engineer, architecture means deciding boundaries as well as writing code: which system owns a rule, which records can be replayed, how failures are detected, and how correctness is checked. Python is an implementation option, not the starting requirement.

## Worked example: clarify a customer-count report

Consider a separate fictional request: "Give the operations team a daily active-customer count."

Step 1: clarify meaning. Ask whether "active" means an enabled account or a customer who placed an order. These definitions produce different datasets and transformations.

Step 2: clarify time. Ask which timezone defines the day and when results are needed. Assume, only for this example, that active means account status at midnight Asia/Kolkata and the report is due at 08:00.

Step 3: establish source availability. Assume the account system supplies a complete snapshot by 01:00, with a snapshot date and completion manifest. A manifest is metadata describing an extract; its presence is useful only if its completeness semantics are agreed with the producer.

Step 4: choose a provisional flow: receive the dated snapshot -> validate schema and completeness -> retain replay input under the agreed access/retention policy -> calculate counts -> publish a dated result -> signal report readiness. Daily batch is reasonable under these assumptions; five-minute streaming would add complexity without satisfying an additional stated need.

Step 5: define replay behavior. Write or replace the result for the same logical business date using an appropriate transactional or controlled publish mechanism. Do not append another total on every retry. The precise implementation depends on the chosen storage system.

Step 6: handle failure. If the snapshot is incomplete, withhold the new report, alert its owner, and expose the previous report's date clearly. After the source is repaired, rerun from retained input and reconcile counts before publication. Do not silently label stale results as current.

Step 7: state the limitation. The snapshot gives the account state at its agreed cutoff; it does not describe every intraday status change. If the requirement changes, revisit the source contract and ingestion approach.

This example is deliberately different from your order-revenue exercise. Use its reasoning sequence, then make your own decisions for the order scenario.

## Step-by-step worksheet workflow

1. Open `data_engineer_architect/exercises/day_01_design.md`. No software installation or credentials are required.
2. Read the scenario below and separate given facts from unknowns. Keep its 07:00 deadline distinct from the worked example's 08:00 deadline.
3. List your five questions in priority order. For each, name the decision its answer changes.
4. If an answer is unavailable, write an assumption explicitly. Do not present it as a confirmed requirement.
5. Complete the flow by responsibility before choosing products. Trace an order update, not only a new order.
6. Fill both failure rows, including detection, recovery, and verification. "Retry" alone does not establish that duplicate effects are prevented.
7. Compare one decision with one alternative. Explain what changed requirement would favor the alternative.
8. Rehearse your summary aloud for 60-90 seconds and note where your explanation becomes vague.
9. Share the worksheet for review and record the next practice target in `../PROGRESS.md`.

Completion means all five required artifacts below are present and internally consistent. It does not mean a production platform has been built or validated.

## Common mistakes and senior interview follow-ups

- Choosing services before defining the problem: connect every component to a requirement and explain its operating burden.
- Treating ingestion completion as business correctness: also check completeness, business rules, reconciled totals, and report publication.
- Saying "exactly once" without boundaries: explain source replay, deduplication identity, durable progress, sink behavior, and failure windows.
- Assuming ten million events require a particular platform: estimate bytes, burst rates, processing window, transformations, and operational constraints first.
- Ignoring personal information: identify who needs which fields, how access is granted, and which retention/deletion requirements must be confirmed.

Example spoken answer to "Why ask about corrections?": "A daily total can change after its first publication if orders are cancelled or corrected. I need an agreed cutoff and restatement policy so I can choose whether to recompute past dates or apply controlled adjustments. I would make the report's business date and revision visible and reconcile the results against the agreed source of truth."

Optional estimation example: 10,000,000 changes/day multiplied by 1,000 bytes/change is 10,000,000,000 bytes/day, or 10 decimal GB/day of logical payload. Dividing changes/day by 86,400 gives about 116 changes/second on average. Neither number establishes peak throughput, physical storage, or required compute. Those require additional assumptions and measurement.

## Minutes 0-5: baseline

An interviewer asks: **"Design a data platform for daily sales reporting."**

What are your first three questions? Write them before reading further. Avoid selecting products until you can explain what the system needs to achieve.

## Minutes 5-12: concept

Functional requirements describe what the platform does: ingest orders, apply corrections, calculate daily revenue, and serve reports. Quality attributes describe how well it must do that: freshness, correctness, recovery time, access control, cost, and maintainability.

"Daily reporting" is incomplete. It could mean a once-a-day snapshot, an hourly dashboard, or a report that must be complete by a specific local time. Likewise, "revenue" needs a business definition: refunds, cancellations, currency, timezone, and correction rules may change the result.

An architect makes these ambiguities visible, records assumptions, and chooses the simplest approach that satisfies the agreed requirements. Senior answers also describe failure and verification, rather than only a list of services.

## Minutes 12-25: design exercise

Open `../exercises/day_01_design.md` and complete the learner sections.

Fictional scenario:

- A retailer has an operational order database and a separate daily customer extract.
- It produces 10 million order-change records per day, averaging 1 KB per record. Treat 1 KB as 1,000 bytes for today's estimates.
- Analysts need the previous business day's report available by 07:00 Asia/Kolkata.
- Orders may be updated or cancelled; retries can deliver duplicates.
- Customer data includes personal information.

The deadline alone does not establish ingestion availability, business-day cutoff, correction policy, retention, budget, or recovery objectives. Ask about these or record assumptions. Your design is provisional until they are agreed.

Deliver only these bounded artifacts today:

1. Five prioritized clarifying questions.
2. Three explicit assumptions and one scope exclusion.
3. A component-neutral data-flow outline.
4. Two failure cases with recovery and verification steps.
5. A 60-90 second spoken summary.

Capacity calculations are a stretch task; Day 2 will develop them. No cloud deployment or executable pipeline is required.

## Minutes 25-30: defend your design

- Why is your chosen processing frequency sufficient?
- What does "correct revenue" mean in your design, and who agrees on it?
- If the ingestion job retries, what prevents duplicate business results?
- How would you know the report is ready and trustworthy at 07:00?
- What changes if the interviewer asks for five-minute freshness?

Write your attempt before requesting a model answer. During mentoring, we will challenge one decision at a time and record feedback in `../PROGRESS.md`.
