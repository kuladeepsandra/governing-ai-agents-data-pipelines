-- Q2 model blast radius: production datasets changed by model version 2026-09 since 2026-10-31.
SELECT DISTINCT json_extract(o.value, '$.name')                                 AS dataset
FROM   ol_events e,
       json_each(e.event, '$.outputs') o
WHERE  json_extract(e.event, '$.run.facets.ainp_agentAction.model.version') = '2026-09'
  AND  json_extract(e.event, '$.run.facets.ainp_agentAction.action.environment') = 'prod'
  AND  json_extract(o.value, '$.facets.ainp_agentChange.applied') = 1
  AND  json_extract(e.event, '$.eventTime') >= '2026-10-31'
ORDER  BY dataset;
