# Regulatory control mapping (crosswalk)

This file is the full mapping of platform controls to governance frameworks referred to in the article.
It records the authors' reading of each framework, was not checked by a second coder, and is not legal advice.

## How to read it

- The obligations of the EU AI Act attach to AI systems classified as high risk, and to their providers and deployers. A data platform, and the agents that maintain it, are not in general a high-risk AI system. The Act becomes relevant when a pipeline produces training, validation, or testing data sets for a high-risk system (Article 10, a provider duty) or input data for one (Article 26(4), a deployer duty, to the extent the deployer controls the input data).
- **Rel.** marks each row's EU AI Act entry as **S** (supporting: the control supplies evidence or a mechanism that the obligated party can use for that obligation) or **A** (analogous: the control applies a similar idea to the data agents, which does not by itself satisfy the obligation). Entries in the other columns are supporting.
- The NIST AI RMF, NIST AI 600-1, and ISO/IEC 42001 are voluntary. The GDPR applies wherever the assets hold personal data; financial-reporting rules such as Sarbanes-Oxley Section 404 require controls over changes to systems that produce financial statements.
- Section references in the first column (IV-B, V, VI, and so on) refer to the longer technical version of the article; the short article describes the same controls without section numbers.

## Verification (29 November 2026)

- NIST AI RMF subcategories and NIST AI 600-1 risk names: checked against the official NIST PDFs.
- EU AI Act article and paragraph numbers: checked against the article texts, including the European Commission AI Act Service Desk.
- ISO/IEC 42001: clauses 9 and 10 and Annex A.7 checked against a public summary; sub-clauses 5.3, 6.1, 7.5, and 8.1 follow the ISO harmonized structure and were not checked against a licensed copy of the standard.

## Mapping

**Table. Mapping of platform controls to governance frameworks (Rel.: relation of the EU AI Act entry, S supporting, A analogous)**

| Platform control (section) | Rel. | NIST AI RMF 1.0 | NIST AI 600-1 risk | EU AI Act (Regulation (EU) 2024/1689) | ISO/IEC 42001:2023 | Other |
|---|---|---|---|---|---|---|
| Asset risk catalogue, effective tiers, owners (IV-B) | S | GOVERN 1.6 inventory; MAP 4 | Value chain and component integration | Art. 10(2) data governance for training, validation, and testing data sets; Art. 26(4) input data (deployer) | Cl. 6.1; Annex A.7 data for AI systems | GDPR Art. 30 records of processing |
| Data contracts and independent Validator (IV-B) | S | MEASURE 2 | none | Art. 10(3) quality of training, validation, and testing data sets; Art. 26(4) input data (deployer) | Annex A.7 | SOX §404 controls over reporting data |
| Agent-aware lineage, audit ledger, retention (V) | S | GOVERN 1.4; MEASURE 2.8 | Value chain and component integration | Art. 12 record-keeping; Arts. 19 and 26(6) retention of logs for at least six months, for logs under the provider's or deployer's control | Cl. 7.5 documented information | GDPR Art. 5(2) accountability |
| Approval service, escalation, freeze (IV-C, VI) | A | GOVERN 3.2; MANAGE 2.4 | Human-AI configuration | Art. 14 human oversight applies to the high-risk system; approvals of agent changes are analogous | Cl. 8.1 operational planning and control | SOX §404 change management |
| PDP, least-privilege tools, context labelling, credential broker (IV-B, VI-B) | S | MEASURE 2.7; MANAGE 2 | Information security | Art. 15(5) resilience against attempts to alter use or outputs, where the agents act on the high-risk system's data | Cl. 8.1 | GDPR Arts. 25, 32 |
| Evidence-driven promotion and demotion (VI-C) | A | MEASURE 2.4; MANAGE 4.1 | Human-AI configuration | Art. 72 post-market monitoring is a provider duty for the AI system; analogous | Cl. 9 performance evaluation; Cl. 10 improvement | none |
| Autonomy registry, versioned policies (VI) | S | GOVERN 1; GOVERN 2 | none | Art. 17 quality management, where the provider's system includes the data pipeline | Cl. 5.3 roles, responsibilities, authorities | none |
| Rollback and velocity budgets (IV-C, VI-D) | S | MANAGE 2.4; MANAGE 4 | none | Art. 15(4) resilience to errors and faults | Cl. 8.1 | none |
| Access-controlled prompts, restricted-read escalation (V-C, VI-B) | S | MEASURE 2.10 | Data privacy | none | Annex A.7 | GDPR Arts. 5(1)(c), 32 |
