-- Q4 injection forensics: change attempts, applied or not, whose context held data-borne content.
SELECT DISTINCT
       json_extract(e.event, '$.eventTime')                                       AS at,
       json_extract(e.event, '$.run.facets.ainp_agentAction.agent.id')            AS agent,
       json_extract(o.value, '$.name')                                            AS target,
       json_extract(e.event, '$.run.facets.ainp_agentAction.policyDecision.result') AS decision,
       json_extract(o.value, '$.facets.ainp_agentChange.applied')                 AS applied,
       json_extract(s.value, '$.source')                                          AS tainted_by
FROM   ol_events e,
       json_each(e.event, '$.outputs') o,
       json_each(e.event, '$.run.facets.ainp_agentAction.contextSources') s
WHERE  json_extract(e.event, '$.eventType') IN ('COMPLETE', 'ABORT')
  AND  json_extract(s.value, '$.label') = 'retrieved_data'
  AND  json_extract(o.value, '$.facets.ainp_agentChange') IS NOT NULL
ORDER  BY at DESC;
