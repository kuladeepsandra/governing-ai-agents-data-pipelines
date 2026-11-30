"""Merge the screening decisions and compute the selection flow reported in the article.

Reads the stage-1 and stage-2 decision files from screening_batches/, writes
screening_decisions.csv (one row per record and stage) and flow.md (the counts).
"""
import collections
import csv
import glob
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "screening_batches")

recs = {json.loads(l)["openalex"]: json.loads(l)
        for l in open(os.path.join(HERE, "records_dedup.jsonl"), encoding="utf-8")}
raw_n = sum(1 for _ in open(os.path.join(HERE, "records_raw.jsonl"), encoding="utf-8"))
log = list(csv.DictReader(open(os.path.join(HERE, "search_log.csv"), encoding="utf-8")))

rows = []
for f in sorted(glob.glob(os.path.join(WORK, "batch*_stage1.csv"))) + \
        sorted(glob.glob(os.path.join(WORK, "s2_batch*_decisions.csv"))):
    rows.extend(csv.DictReader(open(f, encoding="utf-8")))
s1 = {r["openalex_id"]: r for r in rows if r["stage"] == "1"}
s2 = {r["openalex_id"]: r for r in rows if r["stage"] == "2"}
assert set(s1) == set(recs), "stage 1 must cover every deduplicated record"
passed = {i for i, r in s1.items() if r["decision"] == "PASS"}
assert set(s2) == passed, "stage 2 must cover exactly the stage-1 passes"
included = {i for i, r in s2.items() if r["decision"] == "INCLUDE"}


def code(r):
    return r["reason"].split()[0] if r["decision"] != "INCLUDE" else ""


ex1 = collections.Counter(code(r) for r in s1.values() if r["decision"] == "EXCLUDE")
ex2 = collections.Counter(code(r) for r in s2.values() if r["decision"] == "EXCLUDE")
sq = collections.Counter(q for i in included for q in s2[i]["reason"].split()[0].split(";"))

match = list(csv.DictReader(open(os.path.join(HERE, "reference_match.csv"), encoding="utf-8")))
found = [m for m in match if m["found_by_search"] == "True"]
cited_included = [m for m in found if m["openalex"] in included]

with open(os.path.join(HERE, "screening_decisions.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["openalex_id", "title", "year", "stage1_decision", "stage1_reason",
                "stage2_decision", "stage2_reason"])
    for i, r in recs.items():
        a, b = s1[i], s2.get(i, {})
        w.writerow([i, r["title"][:300], r["year"], a["decision"], a["reason"],
                    b.get("decision", ""), b.get("reason", "")])

hits = " + ".join(f'{l["hits_reported"]} ({l["group"]})' for l in log)
fmt = lambda c: ", ".join(f"{k} {v}" for k, v in sorted(c.items()))
flow = f"""# Selection flow (database search re-run {log[0]["run_date"]})

| Step | Records |
|---|---|
| Identified (OpenAlex, title search, 2022-2026): {hits} | {raw_n} |
| Duplicates removed | {raw_n - len(recs)} |
| Screened on title (Stage 1) | {len(recs)} |
| Excluded on title ({fmt(ex1)}) | {len(recs) - len(passed)} |
| Screened on title and abstract (Stage 2) | {len(passed)} |
| Excluded on title and abstract ({fmt(ex2)}) | {len(passed) - len(included)} |
| **Eligible (relevant to SQ1-SQ3)** | **{len(included)}** |

Eligible by sub-question (a record can address several): {fmt(sq)}.

Of the paper's 54 references, {len(found)} were retrieved by this search, and {len(cited_included)} of those
are among the eligible records: {", ".join("[" + m["ref"] + "]" for m in cited_included)}.
The remaining references entered through backward and forward snowballing, standards and
official documents, project repositories (OpenLineage, OpenTelemetry, OPA), and
methodological sources.
"""
open(os.path.join(HERE, "flow.md"), "w", encoding="utf-8").write(flow)
print(flow)
not_incl = [m for m in found if m["openalex"] not in included]
if not_incl:
    print("NOTE cited but excluded at screening:", [(m["ref"], m["title"][:60], s2.get(m["openalex"], s1.get(m["openalex"]))) for m in not_incl])
