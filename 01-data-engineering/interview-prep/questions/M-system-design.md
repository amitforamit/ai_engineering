# M. System design ★★

[← Question bank](../02-question-bank.md) · Full worked designs: [06-system-design.md](../06-system-design.md) · Mentored practice: [architecture track](../../tracks/architecture/ROADMAP.md)

---

### M1. You're tasked with migrating a large on-prem data warehouse to the cloud. How would you plan it? ★

**Short answer:** assess what exists, choose the target and a migration pattern per workload, migrate in waves starting with low-risk data, run old and new in parallel with automated reconciliation, cut over consumer group by consumer group, and decommission only after sign-off.

**Example plan for a 40 TB Teradata / SQL Server warehouse with 2,000 tables and 600 ETL jobs:**

1. **Assess (4–6 weeks):** inventory tables, jobs, reports and users. Query logs show that 35% of tables haven't been read in a year, so archive them instead of migrating. Map dependencies (job A feeds report B).
2. **Target design:** a lakehouse on ADLS + Databricks, Unity Catalog, medallion layers, with Power BI on Databricks SQL.
3. **Pattern per workload:**
   - *Lift and shift* (convert the SQL, keep the logic) for stable, low-value marts.
   - *Re-architect* (rebuild as Lakeflow pipelines) for core, frequently changed models.
   - Automated **SQL dialect conversion** tools for the bulk, with manual review of stored procedures.
4. **Waves:** wave 1 is a self-contained mart (marketing), to learn the process. Wave 2 is finance (high scrutiny). Wave 3 is everything else.
5. **Parallel run + reconciliation:** both systems load the same data for 2–4 weeks, and an automated job compares row counts, sums per key column, and samples of row hashes for every migrated table. Sign-off requires 100% matching on agreed checks.
6. **Cut over** by consumer group: repoint reports, freeze changes on the old system, keep it read-only for one month as a fallback.
7. **Decommission** and capture the cost savings.

**Risks to name:** hidden dependencies (an Excel macro reading a table directly), differences in SQL semantics (NULL ordering, integer division, timestamp precision), performance surprises on unoptimised layouts, and cost overruns from always-on clusters.

---

### M2. Other design questions in this bank

| Question | Worked design |
|---|---|
| Real-time pipeline for millions of financial transactions | [06 design 1](../06-system-design.md#design-1-real-time-pipeline-for-millions-of-financial-transactions) |
| Data lake vs data warehouse vs lakehouse | [06 design 2](../06-system-design.md#design-2-data-lake-vs-data-warehouse-vs-lakehouse) and [C6](C-pipeline-design.md) |
| Multi-cloud (AWS + Azure) access | [06 design 4](../06-system-design.md#design-4-multi-cloud-aws--azure-data-access) and [L3](L-governance.md) |
| Make PDFs and images queryable | [06 design 5](../06-system-design.md#design-5-make-pdfs-and-images-queryable) and [C9](C-pipeline-design.md) |
| Logs: fast writes, moderate reads | [D5](D-modelling.md) |
| WhatsApp messaging analytics (your own domain) | [06 design 6](../06-system-design.md#design-6-your-own-domain-whatsapp-business-messaging-analytics) |
