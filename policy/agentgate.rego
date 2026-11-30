# Control-gated autonomy policy (as presented in the article). Fails closed: a
# missing or unknown fact never permits an action. Input field names match
# the ainp_agentAction and ainp_agentChange facets.
package agentgate

import rego.v1

# Facts from the registry and catalogue, never from the agent
asset  := data.assets[input.asset.name]
domain := asset.domain
tier   := asset.effective_tier
role   := data.agents[input.agent.id].role
level  := data.agents[input.agent.id].levels[domain]

registered_agent if data.agents[input.agent.id]
known_asset if data.assets[input.asset.name]
known_env if input.action.environment in {"prod", "nonprod"}
has_level if level >= 0
budget_defined if is_number(data.budgets[input.agent.id].remaining)

prod if input.action.environment == "prod"
nonprod if input.action.environment == "nonprod"
write if input.action.kind in {"create", "modify", "annotate"}
restricted if asset.classification == "restricted"

# Context labels must be present; their absence denies (see invariants)
context_labelled if {
  is_array(input.contextSources)
  count(input.contextSources) > 0
}

tainted if {
  some s in input.contextSources
  s.label == "retrieved_data"
}

# Validation counts only if an independent validator attested this action
validated if {
  input.validation.contracts == "pass"
  input.validation.attestedBy in data.validators
  input.validation.attestedBy != input.agent.id
  input.validation.actionDigest == input.action.digest
}

has_rollback if {
  is_string(input.rollback.planId)
  input.rollback.planId != ""
}

# Approvals count only if verified and issued for exactly this action
approved if {
  input.approval.status == "approved"
  input.approval.verified == true
  input.approval.actionDigest == input.action.digest
}

owner_approved if {
  approved
  asset.owner in input.approval.approverRefs
}

# Two distinct human approvers, neither of them the requesting agent
humans := {a |
  some a in input.approval.approverRefs
  startswith(a, "approver:")
  a != input.agent.id
}

two_person if {
  owner_approved
  count(humans) >= 2
}

# What each level adds (automatic permits)
default allow := false

allow if { input.action.kind == "read"; level >= 1; not restricted }
allow if { write; nonprod; level >= 2; validated; not tainted }
allow if { write; prod; tier == "low"; level >= 3; validated; has_rollback; not tainted }
allow if {
  write; prod; tier == "medium"; level >= 4
  validated; has_rollback; not tainted
  input.validation.canary == "pass"
}
allow if { input.action.kind == "annotate"; role == "steward"; level >= 3; tier != "high"; not tainted }

# What a human approval can permit (outcome of escalation)
allow if { input.action.kind == "read"; level >= 1; restricted; owner_approved }
allow if { write; level >= 2; approved; validated; has_rollback; tier in {"low", "medium"} }
allow if { write; level >= 2; owner_approved; validated; has_rollback; tier == "high" }
allow if { input.action.kind == "destructive"; level >= 2; two_person; has_rollback }

# Invariants: no level and no approval overrides these
deny contains "unregistered agent" if not registered_agent
deny contains "uncatalogued asset" if not known_asset
deny contains "unknown environment" if not known_env
deny contains "context labels missing" if not context_labelled
deny contains "rejected by approver" if input.approval.status == "rejected"
deny contains "no autonomy grant for this domain" if {
  registered_agent; known_asset; not has_level
}
deny contains "velocity budget not defined" if {
  input.action.kind != "read"; not budget_defined
}
deny contains "velocity budget exhausted" if {
  input.action.kind != "read"
  data.budgets[input.agent.id].remaining <= 0
}
deny contains "change freeze in effect" if {
  input.action.kind != "read"
  data.freeze[domain] == true
}
deny contains "destructive action influenced by data content" if {
  input.action.kind == "destructive"
  tainted
}

default permit := false
default escalate := false

permit if { allow; count(deny) == 0 }
escalate if { not permit; count(deny) == 0 }

decision := "permit" if {
  permit
} else := "escalate" if {
  escalate
} else := "deny"
