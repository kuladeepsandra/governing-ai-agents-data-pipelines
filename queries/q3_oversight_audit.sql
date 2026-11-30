-- Q3 oversight audit: applied changes to high-risk assets without a verified human approval
-- bound to the same action digest. A missing approval record, a missing approval digest, or
-- any other missing field counts as "not approved": COALESCE turns the SQL NULL that a missing
-- field produces into false, so the change is reported instead of silently dropped.
-- (Owner identity is checked against the catalogue separately.)
SELECT json_extract(e.event, '$.eventTime')                            AS at,
       json_extract(e.event, '$.run.facets.ainp_agentAction.agent.id') AS agent,
       json_extract(o.value, '$.name')                                 AS dataset,
       CASE
         WHEN json_extract(e.event, '$.run.facets.ainp_agentAction.approval') IS NULL
           THEN 'no approval record'
         WHEN NOT COALESCE(
                json_extract(e.event, '$.run.facets.ainp_agentAction.approval.mode') IN ('human', 'two_person')
                AND json_extract(e.event, '$.run.facets.ainp_agentAction.approval.status') = 'approved'
                AND json_extract(e.event, '$.run.facets.ainp_agentAction.approval.verified') = 1, 0)
           THEN 'no verified human approval'
         WHEN json_extract(e.event, '$.run.facets.ainp_agentAction.approval.actionDigest') IS NULL
           THEN 'approval has no action digest'
         ELSE 'approval issued for a different action'
       END                                                             AS reason
FROM   ol_events e,
       json_each(e.event, '$.outputs') o
WHERE  json_extract(o.value, '$.facets.ainp_agentChange.effectiveRiskTier') = 'high'
  AND  json_extract(o.value, '$.facets.ainp_agentChange.applied') = 1
  AND  NOT COALESCE(
         json_extract(e.event, '$.run.facets.ainp_agentAction.approval.mode') IN ('human', 'two_person')
         AND json_extract(e.event, '$.run.facets.ainp_agentAction.approval.status') = 'approved'
         AND json_extract(e.event, '$.run.facets.ainp_agentAction.approval.verified') = 1
         AND json_extract(e.event, '$.run.facets.ainp_agentAction.approval.actionDigest') IS NOT NULL
         AND json_extract(e.event, '$.run.facets.ainp_agentAction.approval.actionDigest')
             = json_extract(e.event, '$.run.facets.ainp_agentAction.action.digest'),
         0);
