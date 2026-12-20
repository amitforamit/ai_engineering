# Day 1 design worksheet: daily sales reporting

Status: not started. Use the fictional scenario in [the lesson](../lessons/day_01.md).

## 1. Prioritized clarifying questions

Write five questions and explain briefly which design decision each answer affects.

1. Question / decision affected:
2. Question / decision affected:
3. Question / decision affected:
4. Question / decision affected:
5. Question / decision affected:

## 2. Assumptions and scope

- Assumption 1:
- Assumption 2:
- Assumption 3:
- Out of scope:
- Largest unresolved risk:

## 3. Proposed data flow

Fill in responsibilities before naming products:

```text
Sources:
Ingestion and durable progress:
Storage and replay inputs:
Transformation and business rules:
Serving and report readiness:
Orchestration and monitoring:
Identity and sensitive-data access:
```

Trace an order update through the flow in a few sentences:

[Your explanation]

## 4. Failure and recovery

| Failure | How detected | Recovery | How correctness is verified |
| --- | --- | --- | --- |
| Your first case | | | |
| Your second case | | | |

## 5. One decision and its alternative

- Decision:
- Requirement that supports it:
- Alternative considered:
- Tradeoff:
- Evidence needed to validate it:

## 6. Interview summary

Write or rehearse a 60-90 second explanation:

[Your summary]

## Optional stretch: estimate scale

- Average order-change records per second:
- Logical order-change bytes per day:
- What is missing before you can estimate physical storage or peak capacity?

## Mentor feedback

Leave blank until review:

- Strongest reasoning:
- Assumption to revisit:
- Failure mode missed:
- Next practice target:
