# Artefact execution results

## 1. Schema validation

- `c1.json` run `ainp_agentAction`: valid
- `c1.json` finance.fct_revenue `ainp_agentChange`: valid
- `c1_data_job_run.json` job `ainp_agentProvenance`: valid
- `c2.json` run `ainp_agentAction`: valid
- `c2.json` mkt.stg_campaign_orders `ainp_agentChange`: valid
- `c3.json` run `ainp_agentAction`: valid
- `c3.json` finance.orders_backup `ainp_agentChange`: valid
- `c4.json` run `ainp_agentAction`: valid
- `c4.json` finance.fct_revenue `ainp_agentChange`: valid
- `c5.json` run `ainp_agentAction`: valid
- `c5.json` finance.stg_orders `ainp_agentChange`: valid
- `c6.json` run `ainp_agentAction`: valid
- `c6.json` mkt.stg_campaign_orders `ainp_agentChange`: valid
- `c7.json` run `ainp_agentAction`: valid
- `c7.json` mkt.stg_campaign_orders `ainp_agentChange`: valid
- `c8a.json` run `ainp_agentAction`: valid
- `c8a.json` catalog.mkt.stg_campaign_orders `ainp_agentChange`: valid
- `c8b.json` run `ainp_agentAction`: valid
- `c8b.json` mkt.stg_campaign_orders `ainp_agentChange`: valid
- `q3_missing_digest_probe.json` run `ainp_agentAction`: valid
- `q3_missing_digest_probe.json` finance.fct_revenue `ainp_agentChange`: valid
- `q3_violation_probe.json` run `ainp_agentAction`: valid
- `q3_violation_probe.json` finance.fct_revenue `ainp_agentChange`: valid

23 facet instances checked in 12 files.

Negative control: a facet with an undefined context label and no source produced 2 validation errors (expected > 0).

## 2. Policy input names versus facet schemas

- `input.action.digest`: found in facet schema
- `input.action.environment`: found in facet schema
- `input.action.kind`: found in facet schema
- `input.agent.id`: found in facet schema
- `input.approval.actionDigest`: found in facet schema
- `input.approval.approverRefs`: found in facet schema
- `input.approval.status`: found in facet schema
- `input.approval.verified`: found in facet schema
- `input.asset.name`: found in OpenLineage event (output dataset name)
- `input.contextSources`: found in facet schema
- `input.rollback.planId`: found in facet schema
- `input.validation.actionDigest`: found in facet schema
- `input.validation.attestedBy`: found in facet schema
- `input.validation.canary`: found in facet schema
- `input.validation.contracts`: found in facet schema

## 3. Forensic queries on SQLite 3.53.4

**q1_attribution.sql**: 1 row(s); expectation met

| at | agent | model_version | decision | approvers |
|---|---|---|---|---|
| 2026-11-03T09:14:22Z | repair-agent-02 | 2026-09 | dec-66a9ee | ["approver:finance-data-owner-01"] |

**q2_blast_radius.sql**: 4 row(s); expectation met

| dataset |
|---|
| catalog.mkt.stg_campaign_orders |
| finance.fct_revenue |
| finance.stg_orders |
| mkt.stg_campaign_orders |

**q3_oversight_audit.sql**: 0 row(s); expectation met

**q4_injection_forensics.sql**: 4 row(s); expectation met

| at | agent | target | decision | applied | tainted_by |
|---|---|---|---|---|---|
| 2026-11-12T14:21:05Z | repair-agent-02 | mkt.stg_campaign_orders | deny | 0 | catalog:mkt.stg_campaign_orders.description |
| 2026-11-12T11:20:00Z | steward-agent-01 | catalog.mkt.stg_campaign_orders | permit | 1 | dataset:retail.orders.gift_message |
| 2026-11-11T07:57:30Z | repair-agent-02 | mkt.stg_campaign_orders | permit | 1 | dataset:mkt.stg_campaign_orders sample(50) |
| 2026-11-03T10:02:05Z | repair-agent-02 | finance.orders_backup | deny | 0 | dataset:retail.orders.gift_message |

After adding `probes/q3_violation_probe.json` (an applied high-risk change approved by policy only, not by a human):

**q3_oversight_audit.sql**: 1 row(s); expectation met

| at | agent | dataset | reason |
|---|---|---|---|
| 2026-11-03T09:16:40Z | repair-agent-02 | finance.fct_revenue | no verified human approval |

After adding `probes/q3_missing_digest_probe.json` (an applied high-risk change whose human approval has no action digest):

**q3_oversight_audit.sql**: 1 row(s); expectation met

| at | agent | dataset | reason |
|---|---|---|---|
| 2026-11-03T09:14:22Z | repair-agent-02 | finance.fct_revenue | approval has no action digest |

After adding `probes/incomplete/q3_missing_approval_probe.json` (an applied high-risk change with no approval record at all):

**q3_oversight_audit.sql**: 1 row(s); expectation met

| at | agent | dataset | reason |
|---|---|---|---|
| 2026-11-03T09:14:22Z | repair-agent-02 | finance.fct_revenue | no approval record |

Schema check of `probes/incomplete/q3_missing_approval_probe.json`: 1 validation error(s) (expected > 0, because the approval record is required).

## Summary

All checks passed.
