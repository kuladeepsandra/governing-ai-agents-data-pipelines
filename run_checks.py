"""Execute the checkable artefacts and write results.md.

1. Validate every ainp_* facet in events/ and probes/ against its JSON Schema
   (Draft 2020-12), with the OpenLineage 2-0-2 base definitions from a local stub.
2. Check that every input field the Rego policy reads exists in a facet schema.
3. Load the events into SQLite and run queries Q1 to Q4, asserting the expected
   results; then add three non-compliant probes one at a time and confirm Q3 reports each.

The Rego policy itself is executed with OPA:  opa test policy -v
Usage:  python run_checks.py
"""
import glob
import json
import os
import re
import sqlite3
import sys

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

HERE = os.path.dirname(os.path.abspath(__file__))
out = []


def log(s=""):
    print(s)
    out.append(s)


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


schemas = {os.path.basename(p): load(p) for p in glob.glob(os.path.join(HERE, "schemas", "*.json"))}
registry = Registry().with_resources(
    [(s["$id"], Resource.from_contents(s)) for s in schemas.values()])

FACETS = {  # facet key -> (schema $id, $defs name)
    "ainp_agentAction": ("AinpAgentActionRunFacet.json", "AinpAgentActionRunFacet"),
    "ainp_agentChange": ("AinpAgentChangeDatasetFacet.json", "AinpAgentChangeDatasetFacet"),
    "ainp_agentProvenance": ("AinpAgentProvenanceJobFacet.json", "AinpAgentProvenanceJobFacet"),
}
validators = {}
for key, (fname, defname) in FACETS.items():
    sid = schemas[fname]["$id"]
    validators[key] = Draft202012Validator({"$ref": f"{sid}#/$defs/{defname}"},
                                           registry=registry, format_checker=FormatChecker())


def facets_in(ev):
    yield "run", ev["run"].get("facets", {})
    yield "job", ev["job"].get("facets", {})
    for d in ev.get("inputs", []) + ev.get("outputs", []):
        yield d["name"], d.get("facets", {})


failures = 0
log("# Artefact execution results\n")
log("## 1. Schema validation\n")
files = sorted(glob.glob(os.path.join(HERE, "events", "*.json"))) + \
    sorted(glob.glob(os.path.join(HERE, "probes", "*.json")))
checked = 0
for p in files:
    ev = load(p)
    for where, facets in facets_in(ev):
        for key, val in facets.items():
            if key not in validators:
                continue
            errs = list(validators[key].iter_errors(val))
            checked += 1
            expected_url = schemas[FACETS[key][0]]["$id"] + "#/$defs/" + FACETS[key][1]
            if val.get("_schemaURL") != expected_url:  # string match against the local schema $id
                errs.append(f"_schemaURL {val.get('_schemaURL')} != {expected_url}")
            status = "valid" if not errs else "INVALID: " + "; ".join(str(getattr(e, 'message', e)) for e in errs)
            failures += bool(errs)
            log(f"- `{os.path.basename(p)}` {where} `{key}`: {status}")
log(f"\n{checked} facet instances checked in {len(files)} files.\n")

# Negative control: a broken facet must be rejected.
bad = load(os.path.join(HERE, "events", "c1.json"))["run"]["facets"]["ainp_agentAction"]
bad = dict(bad, contextSources=[{"label": "agent"}])
n_bad = len(list(validators["ainp_agentAction"].iter_errors(bad)))
log(f"Negative control: a facet with an undefined context label and no source "
    f"produced {n_bad} validation errors (expected > 0).\n")
failures += n_bad == 0

log("## 2. Policy input names versus facet schemas\n")
rego = open(os.path.join(HERE, "policy", "agentgate.rego"), encoding="utf-8").read()
paths = sorted(set(re.findall(r"input\.([A-Za-z_.]+)", rego)))


def props(schema, root):
    """Collect property paths of a $defs facet schema, following allOf."""
    found = set()

    def walk(node, prefix):
        if not isinstance(node, dict):
            return
        for sub in node.get("allOf", []):
            walk(sub, prefix)
        for k, v in node.get("properties", {}).items():
            found.add(prefix + k)
            walk(v, prefix + k + ".")
            if isinstance(v, dict) and "items" in v:
                walk(v["items"], prefix + k + ".")
    walk(schema["$defs"][root], "")
    return found


known = props(schemas["AinpAgentActionRunFacet.json"], "AinpAgentActionRunFacet") | \
    props(schemas["AinpAgentChangeDatasetFacet.json"], "AinpAgentChangeDatasetFacet")
EVENT_FIELDS = {"asset.name"}  # the output dataset name: an OpenLineage event field, not a facet field
for path in paths:
    ok = path in known or path in EVENT_FIELDS
    failures += not ok
    where = "facet schema" if path in known else "OpenLineage event (output dataset name)"
    log(f"- `input.{path}`: {'found in ' + where if ok else 'NOT FOUND'}")
log()

log("## 3. Forensic queries on SQLite " + sqlite3.sqlite_version + "\n")
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE ol_events (event TEXT NOT NULL)")
for p in sorted(glob.glob(os.path.join(HERE, "events", "*.json"))):
    db.execute("INSERT INTO ol_events VALUES (?)", (json.dumps(load(p)),))


def q(name):
    sql = open(os.path.join(HERE, "queries", name), encoding="utf-8").read()
    cur = db.execute(sql)
    cols = [c[0] for c in cur.description]
    return cols, cur.fetchall()


def show(name, expect):
    global failures
    cols, rows = q(name)
    ok = expect(rows)
    failures += not ok
    log(f"**{name}**: {len(rows)} row(s); expectation {'met' if ok else 'NOT MET'}")
    log("")
    if rows:
        log("| " + " | ".join(cols) + " |")
        log("|" + "---|" * len(cols))
        for r in rows:
            log("| " + " | ".join(str(v) for v in r) + " |")
        log("")


show("q1_attribution.sql", lambda r: len(r) == 1 and r[0][1] == "repair-agent-02"
     and "finance-data-owner-01" in r[0][4])
show("q2_blast_radius.sql", lambda r: [x[0] for x in r] == [
    "catalog.mkt.stg_campaign_orders", "finance.fct_revenue", "finance.stg_orders",
    "mkt.stg_campaign_orders"])
show("q3_oversight_audit.sql", lambda r: len(r) == 0)
show("q4_injection_forensics.sql", lambda r: len(r) == 4 and
     {x[3] for x in r} == {"deny", "permit"} and sum(x[4] for x in r) == 2)

# Q3 probes: each is added on its own to the scenario events, and Q3 must report exactly that change.
PROBES = [
    ("probes/q3_violation_probe.json", "an applied high-risk change approved by policy only, not by a human",
     "no verified human approval"),
    ("probes/q3_missing_digest_probe.json", "an applied high-risk change whose human approval has no action digest",
     "approval has no action digest"),
    ("probes/incomplete/q3_missing_approval_probe.json", "an applied high-risk change with no approval record at all",
     "no approval record"),
]
for rel, what, reason in PROBES:
    db.execute("SAVEPOINT probe")
    db.execute("INSERT INTO ol_events VALUES (?)", (json.dumps(load(os.path.join(HERE, *rel.split("/")))),))
    log(f"After adding `{rel}` ({what}):" + chr(10))
    show("q3_oversight_audit.sql", lambda r, reason=reason: len(r) == 1 and r[0][3] == reason)
    db.execute("ROLLBACK TO probe")
    db.execute("RELEASE probe")

# The incomplete probe is also a schema negative control: its approval record is missing,
# which the facet schema rejects.
inc = load(os.path.join(HERE, "probes", "incomplete", "q3_missing_approval_probe.json"))
n_inc = len(list(validators["ainp_agentAction"].iter_errors(inc["run"]["facets"]["ainp_agentAction"])))
log(f"Schema check of `probes/incomplete/q3_missing_approval_probe.json`: {n_inc} validation error(s) "
    f"(expected > 0, because the approval record is required)." + chr(10))
failures += n_inc == 0

log(f"## Summary\n\n{'All checks passed.' if failures == 0 else str(failures) + ' check(s) FAILED.'}")
with open(os.path.join(HERE, "results.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(out) + "\n")
sys.exit(1 if failures else 0)
