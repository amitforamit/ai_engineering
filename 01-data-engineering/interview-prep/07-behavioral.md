# Behavioral / Managerial Round

Every interview loop has this round, and strong technical candidates often lose offers here. Prepare 6 stories, then reuse them across questions.

## STAR, tuned for engineers
- **S**ituation (1 line): system, scale, stakes.
- **T**ask (1 line): what *you* owned.
- **A**ction (60% of the answer): what you did, with technical specifics and decisions.
- **R**esult: a number (minutes saved, % fewer failures, ₹ cost reduction, an SLA met) plus what you learned.

## Your 6-story bank (fill these in)
| # | Story type | Covers these questions | Your story |
|---|---|---|---|
| 1 | Production incident you fixed | "Production issue under pressure", "a problem you faced and fixed" | |
| 2 | Explaining tech to non-tech people | "Explain technical problems to non-technical teams/clients" | |
| 3 | Conflicting priorities / stakeholders | "Tight deadlines and multiple stakeholders", "conflicting priorities" | |
| 4 | Pushing back on a timeline | "Client with unrealistic expectations" | |
| 5 | Improvement you drove | "Optimised something", "initiative" | |
| 6 | Mistake / failure | "A time you were wrong" | |

**Use your Dev Hero client work for stories 2 and 4.** Handling real clients' expectations and explaining WhatsApp API limits to business owners are exactly what these questions look for. Use your portfolio project for stories 1 and 5 if your day job doesn't give you data engineering examples yet.

## Answer skeletons
**Production issue under pressure**
> "Our daily sales pipeline (≈X M rows) failed at 7 am, and the leadership dashboard was due at 9. I owned the pipeline. First I told stakeholders the impact and an ETA. The logs showed a schema change upstream: a new column broke the Silver write. I unblocked by evolving the schema additively, reran the job (safe, because the writes were idempotent MERGEs), and reconciled totals against source. The dashboard was live by 8:40. Afterwards I added schema-drift alerts and a data contract with the source team, and we've had no repeat."

**Explaining to non-technical people**
Use an analogy plus the business impact plus a decision they need to make. "Late data is like receipts arriving after you've closed the books. We can either reopen the last 3 days automatically, or freeze numbers and log corrections. Which matters more to finance: speed or never changing a published number?"

**Unrealistic timelines**
Acknowledge the goal → break the work into scope pieces → show what fits by the date (an MVP) vs what doesn't → state the risks → agree in writing. Never just say "no", and never just say "yes".

**Conflicting priorities**
Make the trade-off visible (impact × urgency), escalate with options rather than complaints, and get the decision from whoever owns the priority.

**Why this company?**
Three specifics: their data platform or stack (from the job description or engineering blog), the domain problem that interests you, and how your experience fits it. Never mention only salary.

## Questions to ask them
- "What does the data platform look like today, and what's the biggest pain point?"
- "How do you measure data quality and pipeline reliability?"
- "What would success look like for this role in 6 months?"
