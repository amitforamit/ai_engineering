# 30-session architecture and system design roadmap

Each row is one 30-minute session with a bounded deliverable. Day 1 is ready now; later lessons will be developed and adjusted as you progress. Repeat checkpoints when needed.

| Day | Topic | Interview deliverable |
| --- | --- | --- |
| 1 | Requirements and system boundaries | Clarifying questions, assumptions, and a first design outline. |
| 2 | Capacity estimation | Estimate daily volume, average/peak rates, and retained storage with units. |
| 3 | Batch versus streaming | Choose a processing mode from freshness and business needs. |
| 4 | Layered data platforms | Assign ownership and contracts to ingestion, storage, processing, and serving. |
| 5 | Data modeling | Compare normalized, dimensional, and event-oriented models. |
| 6 | Storage and file layout | Discuss formats, partition choices, file sizes, and access patterns. |
| 7 | Checkpoint: daily reporting platform | Defend a small end-to-end design and its alternatives. |
| 8 | Incremental extraction and CDC | Discuss snapshots, change ordering, deletes, and source impact. |
| 9 | Idempotency and duplicate handling | Define replay behavior and business keys. |
| 10 | Event time and late data | Define lateness, corrections, and completeness expectations. |
| 11 | Orchestration and dependencies | Define retries, backfills, scheduling, and parameter boundaries. |
| 12 | Schema evolution and contracts | Handle incompatible changes without silent corruption. |
| 13 | Data quality and reconciliation | Define acceptance rules, quarantine, and source-to-target checks. |
| 14 | Checkpoint: incremental customer pipeline | Handle duplicate events, deletions, and a failed run. |
| 15 | Distributed processing and Python boundaries | Choose local Python, SQL pushdown, or distributed compute. |
| 16 | Performance diagnosis | Form a measurable hypothesis about a pipeline bottleneck. |
| 17 | Serving analytics and APIs | Match warehouse, lakehouse, and serving-store choices to queries. |
| 18 | Security and identity | Trace access, least privilege, secrets, and sensitive data handling. |
| 19 | Governance and retention | Define ownership, lineage, discoverability, deletion, and audit needs. |
| 20 | Reliability and disaster recovery | Agree on RPO/RTO and describe recovery and verification. |
| 21 | Checkpoint: production incident | Respond to stale or incorrect data and propose prevention. |
| 22 | Observability and service objectives | Define freshness, correctness, availability, and actionable alerts. |
| 23 | Cost and capacity planning | Identify cost drivers and compare alternatives using assumptions. |
| 24 | Testing, CI/CD, and infrastructure | Define promotion, compatibility checks, rollback, and infrastructure boundaries. |
| 25 | Platform and multi-team design | Define tenancy, ownership, reusable interfaces, and isolation. |
| 26 | Migration architecture | Plan parallel validation, reconciliation, cutover, and rollback. |
| 27 | System design: orders and revenue | Sketch batch reporting with corrections and reconciliation. |
| 28 | System design: near-real-time events | Sketch ingestion, state, late-event handling, and serving. |
| 29 | Mock interview | Present a design, respond to new constraints, and defend tradeoffs. |
| 30 | Review and next learning cycle | Rework weak decisions and create a targeted practice plan. |

For full mock interviews, we can spread the design across sessions or agree on a longer slot. In 30 minutes, prioritize the most consequential decisions rather than attempt every detail.
