"""Deduplicate the fetched records and match them against the paper's reference list.

Duplicates: same OpenAlex id, same DOI, or same normalised title (preprint and
published versions of one work are counted once).
Outputs: records_dedup.jsonl, reference_match.csv
"""
import csv
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))


def norm(t):
    return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()


raw = [json.loads(l) for l in open(os.path.join(HERE, "records_raw.jsonl"), encoding="utf-8")]
seen_id, seen_doi, seen_title, dedup = {}, {}, {}, []
for r in raw:
    key = seen_id.get(r["openalex"])
    if key is None and r["doi"]:
        key = seen_doi.get(r["doi"])
    if key is None and norm(r["title"]):
        key = seen_title.get(norm(r["title"]))
    if key is None:
        key = len(dedup)
        dedup.append(dict(r, groups=[r["group"]]))
    elif r["group"] not in dedup[key]["groups"]:
        dedup[key]["groups"].append(r["group"])
    seen_id[r["openalex"]] = key
    if r["doi"]:
        seen_doi[r["doi"]] = key
    if norm(r["title"]):
        seen_title[norm(r["title"])] = key
for d in dedup:
    d.pop("group", None)
with open(os.path.join(HERE, "records_dedup.jsonl"), "w", encoding="utf-8") as f:
    for d in dedup:
        f.write(json.dumps(d, ensure_ascii=False) + "\n")

refs = json.load(open(os.path.join(HERE, "references.json"), encoding="utf-8"))
by_doi = {d["doi"]: d for d in dedup if d["doi"]}
by_title = {norm(d["title"]): d for d in dedup}
rows = []
for ref in refs:
    hit = None
    if ref["doi"] and ref["doi"] in by_doi:
        hit = by_doi[ref["doi"]]
    if not hit and ref["arxiv"]:
        hit = by_doi.get("10.48550/arxiv." + ref["arxiv"])
    if not hit:
        hit = by_title.get(norm(ref["title"]))
    rows.append({"ref": ref["n"], "title": ref["title"][:120], "found_by_search": bool(hit),
                 "openalex": hit["openalex"] if hit else "", "groups": ";".join(hit["groups"]) if hit else ""})
with open(os.path.join(HERE, "reference_match.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print("raw", len(raw), "dedup", len(dedup), "refs found by search", sum(r["found_by_search"] for r in rows))
for r in rows:
    if r["found_by_search"]:
        print("  found:", r["ref"], r["title"][:80])
