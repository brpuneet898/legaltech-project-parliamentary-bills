# Feasibility error and risk register

Observed 2/5 local document identity failures: wrong enacted Act and wrong introduced bill. These are not solver prediction errors; exclude and retain audit trail. No mismatches against self-authored expected labels in the fixed cases. That result can be produced by correct rule execution on an incorrectly encoded legal rule, so it cannot establish doctrinal correctness. No independent gold standard exists. No statistical confidence intervals for ten development cases.

| Priority | Failure mode / example | Action before scaling |
|---|---|---|
| P0 | Wrong PDF/version under plausible metadata (2009, 2013) | Reacquire exact as-introduced texts, verify direct authoritative provenance; gate import by cover, version, canonical identity and hash; quarantine mismatches. |
| P0 | Confusing complaint escalation with appeal (FOOD-04) | Keep remedy taxonomy and exact authorization distinct; no positive appeal inferred from escalation. |
| P0 | Unknown principal Act/rules (FOOD-05, AIR-02, PG-02) | Preserve unresolved reference and abstain where material; negative scope limited to express introduced clauses. |
| P0 | Self-validated legal readings | Independent blinded qualified readers, adjudication after authorization; never present regression checks as gold standard. |
| P1 | Wrong start event (FOOD-06) | Encode receipt/submission/ack separately; verify source-specific counting and actual trace. |
| P1 | Calendar conventions and hours/months (FOOD) | Implement source-supported calendar logic and explicit assumptions; do not present day-grid calculations as civil dates. |
| P1 | Scope and provisos (FOOD s23(5), PG cl4(2), AIR cl4 proviso) | Model scoped exceptions, distinguish entitlement vs remedy, test with actual appeal-timing exceptions once approved. |
| P1 | Missing real categories A/C/D/E | Acquire diverse genuine introduced-bill examples only with supervisor approval; synthetic tests do not close coverage. |
| P1 | Multiple rule paths, correlated variables, contradictory clauses, decision extensions | Extend formal solver and independent oracle tests; current priority-fragment abstains for unsupported cases, no full graph solver claim. |
| P1 | Extractor errors, scans and annexure confusion | Audit exact page visuals, OCR quality/offset drift, section mapping, no enacted annexure as new law; test extraction sensitivity. |
| P2 | Rare outcome, clustering, leakage, weak baselines | Freeze protocol; bill/family grouping, independent held-out, sample-size and coverage justification. |
| P2 | Lawful-use/redistribution, LegalBench-India | Verify permissions and separation before release or API processing. |

Resources: local Python, PyMuPDF, JSON Schema; future legal review time, provenance repair, curated source access, baseline/API budget and secure test handling require approval. Decision REVISE, not No-Go because interpretable execution is feasible and one real proposal contains meaningful temporal escalation, but not Go for scale. No legal advice, deployment or publication claim.
