# L. Governance and security ★★

[← Question bank](../02-question-bank.md) · Your material: `Databricks-Certified-Data-Engineer-Associate\5- Data Governance`, `Snowflake\…\Section 18 - Dynamic Data Masking`

---

### L1. How do you secure PII data in data lakes and ensure compliance? ★★

**Short answer:** know where PII is (classify and tag it), minimise who can see it (masking, tokenisation, least-privilege access), protect it everywhere (encryption, private networking), prove who touched it (audit logs), and be able to delete it on request.

**Example for a customers table:**

| Control | How |
|---|---|
| Classify | Tag columns `pii=email`, `pii=phone` in Unity Catalog |
| Minimise | Silver stores `sha2(email)` for joins; raw email only in a restricted table |
| Mask | Column mask: analysts see `a***@gmail.com`, the support group sees the full value |
| Access | Groups, not individuals; analysts get Gold only, never Bronze |
| Encrypt | At rest (storage-level, customer-managed keys if required); TLS in transit |
| Audit | System audit logs: who queried which table, when |
| Delete (right to be forgotten) | `DELETE FROM … WHERE customer_id = …` across layers, then `VACUUM` to remove old files after the retention window |

**Pitfall to mention:** deleting from Delta doesn't remove the data from old file versions until `VACUUM` runs. Time travel can still read it within the retention period, so the compliance process must include `VACUUM`.

---

### L2. How do you enforce row-level access controls in a lakehouse? ★★

**Short answer:** in Unity Catalog, attach a **row filter** function to the table, and Databricks applies it automatically to every query. Use **column masks** for column-level hiding. The older alternative is dynamic views using `current_user()` / `is_account_group_member()`.

**Example: regional managers see only their region:**
```sql
CREATE FUNCTION governance.region_filter(region STRING)
RETURN is_account_group_member('admins')
    OR (region = 'WEST' AND is_account_group_member('west_managers'))
    OR (region = 'EAST' AND is_account_group_member('east_managers'));

ALTER TABLE sales.orders SET ROW FILTER governance.region_filter ON (region);

-- Column mask: only HR sees salaries
CREATE FUNCTION governance.mask_salary(s DECIMAL(12,2))
RETURN CASE WHEN is_account_group_member('hr') THEN s ELSE NULL END;
ALTER TABLE hr.employees ALTER COLUMN salary SET MASK governance.mask_salary;
```
A member of `west_managers` running `SELECT * FROM sales.orders` gets only WEST rows, with nothing to remember in each query.

**Scalable version:** instead of hard-coding regions, the function looks up a mapping table (`user_region_access(group, region)`), so access changes are data updates, not code changes.

---

### L3. Suppose your pipeline needs to run across AWS and Azure. How would you design secure and cost-effective data access? ★

**Short answer:** avoid copying data between clouds where possible. Keep a primary copy in one place and **share** it (Delta Sharing), govern centrally (one catalog), connect over private networking, federate identities, and keep an eye on egress costs.

**Example:** the company's lakehouse is on Azure, and an acquired team runs analytics on AWS.
- **Delta Sharing** exposes selected Gold tables to the AWS side, read-only, without copying pipelines. The recipient reads the data directly, under access you control and can revoke.
- **Identity:** federate Entra ID with AWS IAM Identity Center, so one set of groups decides access.
- **Network:** private endpoints and links; no public storage URLs.
- **Cost:** cross-cloud egress is charged per GB. If the AWS team scans the same 2 TB table daily, replicate *that table* incrementally to AWS once a day, rather than paying egress on every query.
- **Governance:** one owner and one catalog entry per dataset; lineage shows what's shared where.
