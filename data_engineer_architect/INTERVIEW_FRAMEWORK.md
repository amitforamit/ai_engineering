# A reusable system design interview framework

Use this as a reasoning guide. Adapt timing to the interview and avoid spending the entire slot gathering requirements.

1. **Clarify the outcome.** Who consumes the data, which decisions depend on it, and what is in scope?
2. **Define contracts.** Establish sources, keys, schema changes, duplicates, updates/deletes, freshness, correctness, retention, and access needs.
3. **Estimate scale.** Write units and assumptions. Distinguish average from peak throughput and logical data size from physical storage.
4. **Sketch the flow.** Describe ingestion -> storage -> processing -> serving. Identify control/orchestration, identity, and observability responsibilities.
5. **Explain correctness and failure.** Trace one record, one retry, one late event, and one recovery. State where durable progress is recorded.
6. **Evaluate alternatives.** Compare two realistic choices using requirements, operating effort, cost, and failure modes.
7. **Validate and summarize.** Explain tests, reconciliation, metrics, rollout, and the main unresolved risk.

## Estimation prompts

- Average events/second = events/day divided by 86,400.
- Logical bytes/day = events/day multiplied by average bytes/event.
- A first retention estimate = logical bytes/day multiplied by retention days.
- Add explicit assumptions for compression, copies, intermediate datasets, indexes, metadata, and growth before treating that estimate as physical capacity.
- Do not invent a peak multiplier as a measured fact. Ask for burst behavior or label a multiplier as an assumption to validate.

## Senior-level follow-up questions

- What happens if the source replays yesterday's data?
- What happens if processing succeeds but the orchestrator sees a timeout?
- What defines the authoritative business record when events conflict?
- How will you detect a successful job that produced incorrect data?
- How do you recover without making an incident worse?
- Who owns the contract, alerts, access decisions, and operating cost?
- What evidence would make you change your technology choice?

## Concise decision template

"Given [requirement] and [assumption], I choose [approach] because [reason]. Compared with [alternative], it trades [benefit] for [cost or limitation]. I would validate it using [test or metric]."

Keep documented product guarantees separate from your design assumptions. Verify vendor-specific behavior for the relevant version before relying on it.
