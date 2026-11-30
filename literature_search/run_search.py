"""Documented re-run of the database search reported in the article.

Index: OpenAlex (https://openalex.org), which covers arXiv, ACM, IEEE, VLDB/PVLDB and
other venues searched in the original review. Each query matches the TITLE (OpenAlex
`title.search`), publication years 2022-2026. Agent terms are combined with three topic
groups, which correspond to the paper's three sub-questions.

Outputs:
  search_log.csv     query, run date, hits reported by OpenAlex, records fetched
  records_raw.jsonl  every fetched record (one line per record and query)

Usage: python run_search.py
"""
import csv
import datetime
import json
import os
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "ainp-literature-search/1.0 (reproducibility script)"}
YEARS = "2022-2026"
AGENT = ('("LLM agent" OR "LLM agents" OR "data agent" OR "data agents" OR "agentic" OR '
         '"AI agent" OR "AI agents" OR "language model agent")')
GROUPS = {
    "SQ1 agentic pipelines": '("text-to-SQL" OR "ELT" OR "ETL" OR "data pipeline" OR "data engineering" '
                             'OR "data management" OR "data governance")',
    "SQ2 observability": '("lineage" OR "provenance" OR "observability")',
    "SQ3 governance": '("autonomy" OR "policy as code" OR "governance" OR "AI Act")',
}


def get(url, tries=5):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                return json.loads(r.read())
        except Exception:  # noqa: BLE001
            if k == tries - 1:
                raise
            time.sleep(4 * (k + 1))


def abstract(inv):
    if not inv:
        return ""
    words = sorted((p, w) for w, ps in inv.items() for p in ps)
    return " ".join(w for _, w in words)


def fetch(group, topic):
    flt = f"title.search:{AGENT} AND {topic},publication_year:{YEARS}"
    page, recs, total = 1, [], None
    while page:
        params = {"filter": flt, "per-page": 200, "page": page, "sort": "publication_date:desc",
                  "select": "id,doi,title,publication_year,type,ids,primary_location,abstract_inverted_index"}
        d = get("https://api.openalex.org/works?" + urllib.parse.urlencode(params))
        total = d["meta"]["count"]
        for w in d["results"]:
            loc = (w.get("primary_location") or {}).get("source") or {}
            recs.append({"group": group, "openalex": w["id"].rsplit("/", 1)[-1],
                         "doi": (w.get("doi") or "").replace("https://doi.org/", "").lower() or None,
                         "title": " ".join((w.get("title") or "").split()),
                         "year": w.get("publication_year"), "type": w.get("type"),
                         "venue": loc.get("display_name"),
                         "abstract": abstract(w.get("abstract_inverted_index"))})
        page = page + 1 if d["results"] and len(recs) < total else None
        time.sleep(0.6)
    return flt, total, recs


def main():
    run_date = datetime.date.today().isoformat()
    log, raw = [], []
    for group, topic in GROUPS.items():
        flt, total, recs = fetch(group, topic)
        log.append({"run_date": run_date, "index": "OpenAlex", "group": group,
                    "filter": flt, "hits_reported": total, "records_fetched": len(recs)})
        raw.extend(recs)
        print(f"{group:24s} hits={total:5d} fetched={len(recs):5d}")
    with open(os.path.join(HERE, "search_log.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(log[0])); w.writeheader(); w.writerows(log)
    with open(os.path.join(HERE, "records_raw.jsonl"), "w", encoding="utf-8") as f:
        for r in raw:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("records fetched (with overlap):", len(raw))


if __name__ == "__main__":
    main()
