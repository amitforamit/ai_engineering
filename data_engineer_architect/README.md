# Data engineering architecture and system design mentorship

Teaching standard: [detailed concepts, worked examples, context, and all steps](MENTORING_GUIDE.md). This applies to every current and future lesson.

For a senior Python data engineer preparing for architect and senior engineering interviews. Build the habit of turning business requirements into a defensible design, with clear assumptions, capacity estimates, failure handling, and tradeoffs.

## Daily 30-minute routine

| Minutes | Activity |
| --- | --- |
| 0-5 | Recall a previous concept and answer one interview question. |
| 5-12 | Learn one architecture concept with a concrete example. |
| 12-25 | Solve one bounded system design exercise. |
| 25-30 | Defend a decision, receive feedback, and record the next practice target. |

Start with [Day 1](lessons/day_01.md), complete [the design worksheet](exercises/day_01_design.md), and update [your progress](PROGRESS.md). The [30-session roadmap](ROADMAP.md) connects fundamentals to mock interviews. Sessions can span multiple days when a topic needs more practice; this is a starting cycle, not a deadline for mastery.

## How mentoring works

Say **"Start Data Engineer Architect Day 1 - I have 30 minutes."** Later, say **"Continue my data architecture learning"** and share your latest worksheet or progress entry.

I will play the interviewer and mentor: ask one question at a time, let you attempt a design, offer incremental hints, challenge assumptions, and review your reasoning. We will develop solutions after your attempt or when you ask. Each session ends with a short interview answer and a focused next step.

During the first session, we will calibrate your experience, target role, interview timeline, and preferred cloud. The core curriculum is cloud-neutral; later discussions can map decisions to Azure, AWS, GCP, or Databricks using documentation appropriate to your environment.

Sessions begin when you message me. No automated reminder or cloud resource has been created. Keep the progress file updated as the handoff between sessions.

## What you will practice

- Requirements, data contracts, service objectives, and capacity estimation.
- Batch, streaming, CDC, lakehouse and warehouse designs.
- Storage models, incremental processing, orchestration, and data serving.
- Reliability, recovery, quality, security, governance, and cost.
- Python service boundaries, distributed processing choices, testing, and deployment.
- Communicating alternatives, defending decisions, and handling interviewer changes.

Use [the interview framework](INTERVIEW_FRAMEWORK.md) to structure answers. Connect this track with `../python_lerning` for Python implementation and `../databricks_pyspark_learning` for Spark execution details. This track concentrates on system-level choices.

## Review rubric

Score each dimension 0-2: 0 = needs help, 1 = partly independent, 2 = independent with a clear explanation.

- Requirements and explicit assumptions.
- Capacity estimates and justified component choices.
- Data correctness and recovery behavior.
- Security, operability, and cost awareness.
- Clear communication and tradeoff analysis.

Use scores to choose practice, not to predict a hiring outcome. A design is reviewed against its requirements; there is no single architecture that wins every scenario.
