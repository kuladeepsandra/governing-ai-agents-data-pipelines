# Governing AI Agents That Change Production Data Pipelines: supplementary artefacts

Supplementary material for the article "Governing AI Agents That Change Production
Data Pipelines" (K. Sandra, A. Ramesh Kumar, T. Gankidi, K. Bhusanurmath, and
P. Maganur), submitted for publication, 2026.

The repository contains every checkable artefact described in the paper: the three
agent-aware OpenLineage facets, the events of the demonstration scenario, the autonomy-gate
policy and its tests, the forensic queries, and a script that executes them.

## Contents

| Path | Contents |
|---|---|
| `schemas/` | JSON Schemas (Draft 2020-12) for `ainp_agentAction`, `ainp_agentChange`, and `ainp_agentProvenance`, in the OpenLineage custom-facet layout. Also a local stub of the OpenLineage 2-0-2 base facet definitions for offline validation |
| `events/` | OpenLineage events for every case of the demonstration scenario (c1 to c8b), and one later run of the data job |
| `probes/` | Three non-compliant change events used to test query Q3: approval by policy only, a human approval with no action digest, and (in `probes/incomplete/`) a change with no approval record, which the facet schema also rejects |
| `policy/` | The Rego autonomy-gate policy (`agentgate.rego`), its 40 tests, and the registry and catalogue data used by the tests |
| `queries/` | Forensic queries Q1 to Q4 (SQLite JSON functions). Q1 returns the latest recorded applied change to a column definition; Q3 reports applied high-risk changes without a verified human approval bound to the action digest, treating a missing approval record or digest as not approved; Q4 reports attempts whose context contained retrieved data (presence, not causation) |
| `figures/` | Fig. 1 (vector PDF and PNG) and the script that draws it |
| `literature_search/` | Documented re-run of the database search (29 Nov 2026): scripts, search log, all fetched and deduplicated records, screening protocol, every screening decision, selection flow (`flow.md`), and the match against the paper's references |
| `prov_o_mapping.md` | Full W3C PROV-O reading of the facets |
| `regulatory_mapping.md` | Full crosswalk of platform controls to the NIST AI RMF, NIST AI 600-1, the EU AI Act, ISO/IEC 42001, the GDPR, and SOX 404, with supporting/analogous marks and the verification status of each framework's references |
| `make_fixtures.py` | Generates the events, policy tests, and policy data from one set of case definitions |
| `run_checks.py` | Validates the events against the schemas, checks policy-input names, runs Q1 to Q4, and writes `results.md` |
| `results.md` | Output of the last run of `run_checks.py` |

## Reproduce

Requirements: Python 3.10 or later with the `jsonschema` package, and
[Open Policy Agent](https://www.openpolicyagent.org/) 1.x.

```
python make_fixtures.py     # regenerate events, policy tests, and policy data
python run_checks.py        # schema validation, name check, queries Q1-Q4 -> results.md
opa check --strict policy   # policy syntax check
opa test policy -v          # 40 policy tests

# literature search (needs internet access to api.openalex.org)
cd literature_search
python run_search.py        # re-runs the search; counts change as OpenAlex grows
python dedup_and_match.py
python finalize.py          # needs the screening decision files
```

Results reported in the paper (OPA 1.23.0, SQLite 3.53.4, run 29 November 2026, release 1.0.1):

- all 23 facet instances in ten scenario events and two probe events are valid, and the malformed and incomplete probes are rejected;
- Q1 to Q4 return their expected rows, and Q3 reports each of the three probes exactly once, with its reason;
- 40/40 policy tests pass;
- four deliberately broken copies of the policy each fail at least one test (3, 1, 2, and 1 tests);
- `opa bench` measured a mean of 0.15 ms per decision (7,766 evaluations).

## Licence

- Code (`*.py`, `*.rego`, `*.sql`, and the JSON schemas and data): MIT licence, see `LICENSE`.
- Documentation and figures (`*.md`, `figures/*.pdf`, `figures/*.png`): Creative Commons Attribution 4.0, see `LICENSE-DOCS.md`.

## How to cite

To cite this software archive, use the DOI of its Zenodo record (linked from the
repository's release page), or see `CITATION.cff`.
