-- Q1 attribution: who produced the current definition of finance.fct_revenue.net_revenue?
SELECT json_extract(e.event, '$.eventTime')                                          AS at,
       json_extract(e.event, '$.run.facets.ainp_agentAction.agent.id')               AS agent,
       json_extract(e.event, '$.run.facets.ainp_agentAction.model.version')          AS model_version,
       json_extract(e.event, '$.run.facets.ainp_agentAction.policyDecision.decisionId') AS decision,
       json_extract(e.event, '$.run.facets.ainp_agentAction.approval.approverRefs')  AS approvers
FROM   ol_events e,
       json_each(e.event, '$.outputs') o,
       json_each(o.value, '$.facets.ainp_agentChange.columns') c
WHERE  json_extract(o.value, '$.name') = 'finance.fct_revenue'
  AND  json_extract(o.value, '$.facets.ainp_agentChange.applied') = 1
  AND  json_extract(c.value, '$.name') = 'net_revenue'
ORDER  BY at DESC
LIMIT  1;
