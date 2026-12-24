# 🏢 CS-10 — Stripe: real-time analytics for Billing

| | |
|---|---|
| **Source** | [How we built it: real-time analytics for Stripe Billing](https://stripe.dev/blog/how-we-built-it-real-time-analytics-for-stripe-billing) (Stripe) |
| **Scale (as published)** | Billions of historical events replayed to build state · subscription updates reflected in as little as 15 minutes, most under 1 minute · queries under 300 ms |
| **Read it with** | Week 7 (stateful streaming, Day 44), Day 80–81 (serving metrics), SD-14 (batch + streaming) |
| **The lesson in one line** | Keep compact state per subscription and aggregate at query time, so metrics are fresh and definitions can change. |

[← Case studies home](README.md) · [Curriculum home](../README.md)

---

## 1. The problem

Stripe Billing customers watch subscription metrics: **MRR** (monthly recurring revenue), MRR growth, churn rate, trial conversion. The old analytics ran as **batch jobs with about a 24-hour lag**, so a pricing change's effect showed up a day late. Customers also want to define metrics their own way and pick any date range, which rules out pre-computing every answer.

## 2. How they built it

1. **Events.** Changes to subscription and invoice objects become analytics events.
2. **Flink keeps state per subscription:** a compressed history it updates incrementally, instead of recomputing from the full history each time.
3. **Bootstrapping state.** A custom tool runs **the same streaming logic as a Spark batch job** to build Flink's initial state from billions of historical events in parallel. The same job feeds a redundant offline pipeline used for validation and exports.
4. **Apache Pinot** (its multi-stage engine) computes windowed aggregations and joins **at query time**, so there's no offline pre-aggregation and any date range works.
5. **Definition changes.** When a customer changes how a metric is defined, Flink buffers new events in memory, patches the state with recalculated history, then replays the buffer, so the dashboard never shows a half-updated view.

## 3. Diagram

```mermaid
flowchart LR
  OBJ[Subscription and invoice<br/>changes] --> EV[(Analytics events)]
  EV --> FL[Flink<br/>state per subscription]
  HIST[(Billions of historical events)] --> SPB[Same logic as a Spark batch job]
  SPB -- initial state --> FL
  SPB --> OFF[(Offline pipeline<br/>validation and export)]
  FL --> PIN[(Apache Pinot<br/>query-time aggregation)]
  PIN --> DASH[Billing dashboard<br/>MRR, churn, trials<br/>under 300 ms]
```

## 4. Design decisions and trade-offs

| Decision | Why | What it costs |
|---|---|---|
| Stateful streaming per subscription | Update a metric without rereading history | State size and recovery to manage |
| Same logic for batch bootstrap and streaming | One definition; consistent results | Code must run on both engines |
| Aggregate at query time (Pinot) | Any date range, custom definitions, no stale pre-aggregates | Needs a fast OLAP store; query cost per request |
| Redundant offline pipeline | Independent check that streaming is right | Two pipelines to run |
| Buffer-patch-replay on definition change | Consistent dashboard during recalculation | Hours of recompute for long-standing customers |

## 5. Implementation challenges

1. **Bootstrapping** state for long-standing customers meant replaying billions of events in order.
2. **New technology at scale:** Pinot's new engine hadn't run user-facing at this size; Stripe tested it with its maintainers.
3. **Recalculating history** on a definition change could take hours for one customer, all while keeping the dashboard consistent.

## 6. On Databricks

Stateful streaming in Structured Streaming (`transformWithState`, Day 44) keeps per-key state; materialized views or metric views serve the aggregates (Days 54, 81). The "same logic for batch and streaming" idea is what Lakeflow pipelines give you: one definition, run as a full refresh for history or incrementally for new data. For sub-second dashboards on fresh data, you'd compare a SQL warehouse on gold tables with a dedicated real-time OLAP store and say which latency the business actually needs.

## 7. Interview questions

**🟢 1. What is MRR, and why is it tricky to compute?**
<details markdown="1"><summary>Model answer</summary>Monthly recurring revenue: the normalised monthly value of active subscriptions. Tricky because subscriptions change mid-period (upgrades, downgrades, pauses, cancellations, trials, discounts, annual plans), so you need each subscription's state over time, not a sum of invoices.</details>

**🟡 2. Why aggregate at query time instead of pre-computing daily metrics?**
<details markdown="1"><summary>Model answer</summary>Users pick arbitrary date ranges and can change metric definitions; pre-computed tables would be stale or need recomputing for every variation. Query-time aggregation over compact per-subscription data keeps answers fresh and flexible, at the cost of a fast serving engine.</details>

**🟡 3. How do you initialise a streaming job's state from years of history?**
<details markdown="1"><summary>Model answer</summary>Run the same logic as a batch job over history (in parallel), write the resulting state, then start the stream from the point the history ended. Using one code path for both avoids two definitions drifting apart. Validate the bootstrapped state against an offline calculation.</details>

**🔴 4. Design real-time subscription analytics with 1-minute freshness and customer-defined metrics.**
<details markdown="1"><summary>Model answer</summary>CDC or events from billing objects into a stream; stateful processing keyed by subscription that emits compact state changes; a serving store that aggregates at query time; a batch path over the same logic for bootstrap and validation; a recompute workflow for definition changes that buffers live events and swaps state atomically; freshness and reconciliation monitoring against the billing ledger.</details>

**🧩 5. A customer changes its churn definition and its dashboard briefly shows churn at 0%. What went wrong?**
<details markdown="1"><summary>Model answer</summary>The state was reset before the recalculated history was ready, so queries saw empty or partial state. Recalculate into new state while serving the old, buffer live events, then switch atomically and replay the buffer (Stripe's approach), or show the old definition with a "recalculating" note until the switch.</details>
