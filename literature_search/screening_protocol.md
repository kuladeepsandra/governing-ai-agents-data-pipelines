# Screening protocol (fixed before screening, 29 Nov 2026)

The review question is the paper's research question. What architectural components, autonomy levels, and observability and governance controls does a data platform need so that LLM-based agents can build, operate and repair data pipelines under enforceable controls?

## Inclusion criteria

A record is **INCLUDED** when it is a scholarly work (paper, preprint, thesis, standard, or technical report), published 2022–2026, that substantively addresses at least one of the following:

- **SQ1.** LLM or AI agents performing data work: data management, data engineering, ETL/ELT, text-to-SQL, data pipelines, data preparation, data analysis, or data governance tasks.
- **SQ2.** Observability, tracing, lineage, or provenance of LLM or AI agents and their actions.
- **SQ3.** Governance, oversight, autonomy levels, permissions, policy enforcement, accountability, security controls, or regulatory compliance for LLM or AI agents that act in software or data systems.

## Exclusion criteria

A record is **EXCLUDED** when any of the following applies. Each code says why.

| Code | Reason |
|---|---|
| E1 off-topic | "Agent" or "agentic" in another sense: agent-based modelling, chemical/biological agents, insurance or travel agents, human agency, agentic in philosophy or education with no AI-agent systems. Or the topic terms are in another sense: cell lineage, art provenance, and so on. |
| E2 domain | AI agents applied in a domain unrelated to data platforms (for example clinical care, robotics hardware, games, marketing), with no contribution to SQ1–SQ3 that transfers to data systems. |
| E3 general governance | General AI policy, ethics or society commentary that does not address agents acting in systems (for example opinion pieces on AI regulation). |
| E4 not scholarly | Editorial, news item, book review, abstract only, erratum, or paratext. |
| E5 language | Not in English. |

## Procedure

1. **Stage 1, title screening.** Every deduplicated record is judged on its title. A record with a plausibly relevant title, or an uncertain one, passes to Stage 2. A record is excluded at this stage only when its title clearly meets E1–E5.
2. **Stage 2, abstract screening.** Every record that passed Stage 1 is judged on its title and abstract. When OpenAlex has no abstract, the title decides, and the reason column says `no abstract`.
3. **Recording.** Every decision is written to `screening_decisions.csv` with record id, stage, decision and reason code.

**Clarification recorded during Stage 1 (applied in Stage 2).** Stage 1 screeners treated deposits that are not themselves papers differently. These are code, data or replication packages, supplementary-material files, review reports, decision letters, and preregistrations. One batch excluded them under E4 and the others passed them on. From Stage 2 onward, all such deposits are excluded under E4. A paper that presents a dataset or tool is still eligible. The inclusion criteria are unchanged.

Title and abstract screening was performed by a language model applying this protocol; every decision is logged in `screening_decisions.csv`.

## Judgement calls recorded by the Stage 2 screeners

- **SQ1.** Agent-driven IT operations (root-cause analysis, alert triage, self-healing pipelines) are included as data-pipeline operation.
- **E2 and SQ3.** Agent-memory papers that use provenance only to improve retrieval are excluded under E2. Memory-poisoning defences and governed or authorisation-gated memory are included under SQ3.
- **E1.** "Provenance" in an unrelated sense (watermarking, clone detection, art provenance) is excluded under E1.
- **E5.** A record with an English abstract is not excluded under E5. A record with an English title but a non-English abstract is excluded under E5.
- **Content over record type.** Records typed as "dataset" whose text is a paper or framework are judged on their content.
- **E3.** Broad economic, managerial or philosophical commentary on agentic AI is excluded under E3.

## Results

See `flow.md` for the selection counts and `screening_decisions.csv` for every decision.
