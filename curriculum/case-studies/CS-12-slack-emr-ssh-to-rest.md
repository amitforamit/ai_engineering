# 🏢 CS-12 — Slack: moving 700+ EMR jobs off SSH

| | |
|---|---|
| **Source** | [From SSH to REST: a security-driven modernization of Slack's EMR data pipelines](https://slack.engineering/from-ssh-to-rest-a-security-driven-modernization-of-slacks-emr-data-pipelines/) (Slack Engineering, 2026) |
| **Scale (as published)** | 700+ jobs · 7 operator types · 5 teams · 8 regions · three quarters of work |
| **Read it with** | Week 10 (orchestration, CI/CD, Days 64–68), Week 11 (security, service principals, Day 71), Week 26 (migration) |
| **The lesson in one line** | Submit jobs through an authenticated API, not a shell on the cluster; then migrate hundreds of jobs in phases with a rollback at each step. |

[← Case studies home](README.md) · [Curriculum home](../README.md)

---

## 1. The problem

By 2024, Slack's Airflow ran **700+ jobs by SSH-ing into the master nodes** of production AWS EMR clusters and running commands there. That caused:

- **Security:** SSH keys to distribute and rotate; a wider attack surface; audit trails hard to tie to a job.
- **Reliability:** jobs ran *on the master node* and competed with it for resources; when an Airflow worker pod restarted, the SSH session died, leaving **zombie jobs** and unclear success or failure.
- **Blocked roadmap:** SSH stood in the way of Spark on Kubernetes and of moving clusters into a new AWS account structure.

## 2. How they built it

- **Quarry**, Slack's REST job-submission gateway: Airflow operators call Quarry, which submits to YARN's ResourceManager using **service-to-service tokens** instead of SSH keys, and **tracks job state on the server**.
- **Per engine:** Spark through the **Livy** REST API, Hive through **HiveServer2**, and MapReduce or arbitrary shell commands through **YARN Distributed Shell** (the script is stored in S3 and runs inside a YARN container, not on the master).
- **Migration in five phases:** proof of concept → security review → OKR-driven execution to 80% → bulk migration across eight regions → cleanup to 100%. Rollout went dev → government/commercial dev → prod, deprecating old operators one type at a time.

## 3. Diagram

```mermaid
flowchart LR
  subgraph Before
    AF1[Airflow worker pod] -- SSH --> M1[EMR master node<br/>job runs here]
  end
  subgraph After
    AF2[Airflow operator] -- REST + token --> Q[Quarry gateway<br/>tracks job state]
    Q --> LV[Livy: Spark]
    Q --> HS[HiveServer2: Hive]
    Q --> DSH[YARN Distributed Shell<br/>script from S3]
    LV --> Y[YARN ResourceManager]
    HS --> Y
    DSH --> Y
    Y --> C[Containers on core nodes]
  end
```

## 4. Design decisions and trade-offs

| Decision | Why | What it costs |
|---|---|---|
| One REST gateway for all job types | One auth model, one audit log, server-side state | A critical service to run |
| Tokens instead of SSH keys | No key distribution; identity per service | Token issuing and rotation infrastructure |
| Run work in YARN containers, not on the master | No master-node contention | Container limits now apply (see challenges) |
| Phased rollout with OKR milestones | Visible progress, rollback per stage | Takes longer than a big bang |

## 5. Implementation challenges

1. **Hidden behaviour change:** YARN's virtual-memory check rejected containers that SSH had silently allowed. Following AWS guidance they disabled `yarn.nodemanager.vmem-check-enabled`.
2. **Network differences:** a dev search job hit STS timeouts on a stricter staging network and was moved to a dev ETL cluster.
3. **Eight regions** meant separate configs, staggered deployments and multiplied testing.

**Results reported:** SSH fully removed, no downtime for business-critical services, no master-node contention, jobs survive pod restarts, structured logs for every submission; in production for two years since completion.

## 6. On Databricks

The Databricks equivalent is the default: jobs are submitted through the **Jobs API** or bundles from CI, running as a **service principal** with OAuth tokens, and run state lives in the platform, so an orchestrator restart doesn't orphan a run (Days 64, 66–68, 71). If Airflow drives Databricks, use `DatabricksRunNowOperator` or the workflow task group rather than shelling into anything ([field note 12.5](../resources/field-notes.md#125-airflow-and-snowflake)).

## 7. Interview questions

**🟢 1. Why is submitting jobs over SSH a problem?**
<details markdown="1"><summary>Model answer</summary>Keys must be distributed and rotated, access is broad, auditing who ran what is hard, the job's state lives in a fragile SSH session (dies with the client), and the work often runs on a node that should only coordinate. An authenticated API with server-side state fixes all of these.</details>

**🟡 2. What's a zombie job and how do you prevent it?**
<details markdown="1"><summary>Model answer</summary>A job still running (or dead) whose orchestrator lost track of it, often because the client process that started it died. Prevent it by submitting through a service that owns job state, polling that state from the orchestrator, using idempotent job IDs so a retry doesn't start a duplicate, and timeouts that cancel orphans.</details>

**🟡 3. Why run production jobs as a service principal rather than a person?**
<details markdown="1"><summary>Model answer</summary>Jobs shouldn't break when someone leaves or changes role, permissions can be limited to exactly what the job needs, credentials are machine-managed and rotated, and audit logs show the job's identity clearly.</details>

**🔴 4. Plan the migration of 700 jobs from one submission method to another without downtime.**
<details markdown="1"><summary>Model answer</summary>Inventory jobs by type and owner; build the new path and prove it on representative jobs; get security sign-off; migrate low-risk jobs first with an easy rollback (keep the old operator available); compare outputs and run times; set milestones (e.g. 80%) and dashboards; migrate region by region; deprecate old operators type by type; remove access to the old path at the end so nothing creeps back.</details>

**🧩 5. After the migration, a job that always worked now fails with containers killed for memory. Nothing in the code changed. Why?**
<details markdown="1"><summary>Model answer</summary>The execution environment changed: the job now runs in a resource-limited container where limits are enforced (Slack hit YARN's virtual-memory check). Compare the old and new limits, set memory requests explicitly or adjust the check per guidance, and add a canary run of each job type in the new environment before bulk migration.</details>
