# LegisComprehend
## Clause-Grounded Temporal Reasoning for Statutory Remedies: Administrative Silence in Indian Parliamentary Bills

**Status:** Revised research charter — four-day feasibility sprint only  
**Companion specification:** [mathematical_formulation.md](mathematical_formulation.md)  
**Repository:** https://github.com/brpuneet898/legaltech-project-parliamentary-bills

## 1. Motivation and revised research direction

Consider a proposed statutory procedure requiring an authority to decide an application within 30 days. If no decision has been received on day 31, can the applicant appeal under that proposed procedure? The answer depends on more than the decision deadline. The bill may make acknowledgement, rather than submission, the triggering event; require a written order before an appeal; explicitly deem silence to be refusal or approval; allow an extension; or leave a material condition to rules not available in the introduced text.

The research problem is to determine whether a computational model can combine such clause-level conditions, identify the expressly provided remedy, compute its temporal bounds where supported, and explain why a conclusion is not determined where the text is incomplete or ambiguous.

The previous LegisComprehend charter proposed a Legislative Cognitive Complexity Index (LCCI), explainable NLP/ML complexity scoring, expert complexity comparisons, a web application and a research manuscript. The revised charter studies procedural remedy availability rather than legislative complexity. LCCI, corpus-wide complexity measurement and the earlier application/paper deliverables are not part of this sprint. LegisComprehend is retained as the project name only; no commitment to a conference, journal, thesis or production application is made.

## 2. Corpus and legal status

The project has an existing collection of more than 4,500 Indian parliamentary bills (approximately 4,700 in the previous charter), reported by the project owner to consist of bills **as introduced**. This is the available corpus, not a verified count of unique eligible bills. The present repository contains the previous proposal, not the underlying corpus; its completeness, version labels and official provenance have not yet been audited.

The study will use **only the introduced versions of Indian parliamentary bills** as its substantive research corpus. Each bill is treated as a proposed statutory text, even if it later became law. Enacted Acts, amended/passed versions, later legislative developments, judicial decisions and external rules will not be silently substituted for the introduced text. If an amending bill depends on the text of a principal Act not reproduced in the bill, the dependency will be identified and any affected conclusion treated as unresolved unless the relevant condition is determined independently by the available introduced text.

Questions are conditional on the proposed procedure being operative and applicable to a specified hypothetical fact pattern; this does not imply actual commencement, enactment or enforceability. The project neither determines current legal rights nor provides case-specific legal advice. An enacted RTI Act illustration, if used, must be independently sourced, explicitly labelled as enacted-law calibration and stored outside the introduced-bill sample, with no contribution to sample counts or performance estimates.

**Immediate scope:** select 3–5 diverse introduced bills and produce 5–10 clause-spanning, manually checked fact-pattern examples. The previously contemplated 100-bill pilot, any 100–200 provision/bill expansion and full corpus analysis are deferred until supervisor review and authorization.

## 3. Research question and falsifiable objectives

**Core research question:** Given an introduced bill B, specified facts s, a particular statutory remedy r and a query time t, can a clause-grounded temporal reasoning model determine whether that remedy is available under the proposed procedure, what conditions and time bounds govern it, and whether the available text leaves the answer indeterminate?

The model must return the exact supporting clauses and identify relevant countervailing clauses, unavailable cross-references and assumptions. The decision deadline, earliest possible appeal date, earliest guaranteed appeal date and any last filing date must be represented separately. A precise date is not an acceptable answer if its triggering event or computation rule is unresolved.

**Proposed scientific contribution (not yet established):** a provenance-preserving temporal-deontic event/constraint representation combining explicit remedy authorization, event-triggered deadlines, exceptions and open-world uncertainty; and a solver that distinguishes possible from guaranteed temporal availability while returning verifiable evidence and justified abstentions.

**Falsifiable feasibility claim:** for the predefined supported fragment, manually encoded and internally consistent cases can be executed deterministically, with correct boundary behavior, no unsupported affirmative remedy claims and clause-level traces sufficient for manual checking. A counterexample to these properties requires revision; a small set of successful cases demonstrates feasibility only.

**Candidate later-study hypothesis:** relative to retrieval/rule-only, direct LLM and retrieval-augmented baselines, the proposed method improves clause-supported remedy reasoning and reduces false-positive appeal claims without unacceptable loss of coverage, while improving or preserving timing accuracy and justified abstention. The null is no incremental improvement under the frozen primary endpoint(s). Effect sizes, non-inferiority/coverage margins, statistical tests and sample size are to be specified prospectively before larger evaluation; no performance claim is made here.

## 4. Doctrinal specification

The following are conservative operational interpretation rules for proposed texts, to be reviewed by qualified legal readers. They do not purport to exhaust Indian administrative law.

### 4.1 Remedy taxonomy

| Remedy | Operational meaning and scope |
|---|---|
| Statutory appeal | Expressly provided route to an identified appellate authority/forum against a specified decision, order, omission or deemed outcome, subject to the bill's conditions. Primary target. |
| Review / reconsideration | Re-examination of a decision by an authorized body; not relabelled an appeal. |
| Representation | Submission or request for administrative consideration; not automatically an appeal or review. |
| Complaint / grievance | Express process for reporting or redressing a grievance or failure; separately typed, even if its forum resembles an appellate body. |
| Other expressly provided procedural remedy | Separately named and classified according to the bill's language and operative effect. |
| Constitutional / judicial remedies | Distinct from an express appeal under the introduced bill. Outside the primary statutory-remedy question; no inference as to availability in actual law. |

The initial query concerns a particular remedy, not whether any conceivable legal remedy exists. If the text provides a complaint but not an appeal, report those separately. A decision deadline or breach, by itself, does not confer appeal rights or create a deemed outcome. A negative finding is confined to the specified proposed route and fact pattern. An absence finding requires adequate coverage of the relevant bill text and is never a statement that all legal remedies are unavailable.

### 4.2 Administrative event and outcome taxonomy

| Event / state | Interpretation rule |
|---|---|
| Administrative silence | No relevant decision or communication by the query time as specified in the facts. Distinguish silence from a decision made but not communicated. |
| Express deemed refusal | Refusal follows only where a provision expressly creates that legal fiction and all its conditions are satisfied. Appealability still requires a separate authorization covering that outcome. |
| Express deemed approval | Approval follows only under an express deeming provision and its conditions. Do not substitute refusal or assume an applicant has an appeal. |
| Actual decision / written order | Decision, issuance, service, communication and receipt are distinct events unless the text equates them. |
| Pending / incomplete application | A prerequisite may be unsatisfied, unknown or disputed; the clock need not have started. |

### 4.3 Required clause-level representation

For each relevant rule, record:

- Legal actor/applicant, legal capacity, eligibility, competent authority, appellate forum, subject-matter/territorial jurisdiction and remedy type.
- Application submission, receipt, completion, acknowledgement, decision, issuance, communication, receipt of order and relevant non-occurrence events.
- Triggering event and event identity; operative commencement/applicability assumptions; explicit obligation, permission, prohibition or deeming effect.
- Duration, unit, calendar, counting convention, inclusivity/exclusivity, start and end events, limitation, extension and condonation conditions.
- Prerequisites (fees, form, standing, exhaustion, prior representations, actual or written order), provisos, exceptions, overriding language, scope and cross-references.
- Whether external legislation, delegated rules, prescribed forms/calendars or missing text are needed; extraction uncertainty and competing readings.
- Exact source: bill identity/version, official URL, PDF page and printed page where available, clause/subclause/proviso, verbatim excerpt, character offsets in versioned extraction and extraction hash.

Record the legal role of each clause, not just its keywords. Distinguish an authority's duty to decide from the applicant's permission to appeal; a breached duty does not imply that permission. An acknowledgement trigger cannot be replaced by submission merely because acknowledgement has no stated deadline. Do not infer a limitation period, extension, deemed refusal, calendar convention or exception without support. If an explicitly applicable override is established, record its scope and evidence. Otherwise preserve competing interpretations rather than inventing a priority order.

### 4.4 Outcome taxonomy and abstention

| Output | Meaning |
|---|---|
| `AVAILABLE` | The expressly provided target remedy is available at the query time under every admissible completion of the relevant facts and supported readings. |
| `NOT_AVAILABLE` | The specified remedy is not available at that time under all admissible completions (e.g., premature, expired, prerequisite known false, written order absent). |
| `NO_EXPRESS_REMEDY` | No express authorization for the target remedy is found after adequate review of the applicable introduced text and relevant dependencies. This is not a claim about other remedies or current law. |
| `INDETERMINATE` | Material facts, trigger, time rules, interpretation, source coverage or external dependencies leave the answer open; also used for inconsistent/unsupported models with a reason code. |

Uncertainty about an outcome is separate from uncertainty about timing. A remedy may be expressly provided while its present availability or filing date remains indeterminate. Each answer must identify the target remedy, relevant facts, status, reason, temporal bounds (or their absence/uncertainty), exact supporting and opposing clauses, and unresolved dependencies. Unknown is not false; not stated is not necessarily forbidden. See the companion mathematical specification for semantics.

## 5. Adversarial feasibility design

Select bills and fact patterns purposively to expose hard cases, not to estimate population performance. The following are required design targets, not verified findings from actual bills:

| Target case | Main interpretation to test | Counterinterpretation to consider |
|---|---|---|
| A. Express deemed refusal plus appeal | Silence after expiry triggers refusal and a covered appeal. | Appeal clause may require an actual or communicated order, or another prerequisite. |
| B. Decision deadline, no appeal against silence | Breach of the duty to decide is not an appeal grant. | Broad omission/grievance language elsewhere may expressly provide a route. |
| C. Written-order-only appeal | No written order means the stated trigger is unsatisfied. | A separate clause may explicitly deem an order or excuse that requirement. |
| D. Acknowledgement-dependent clock, no acknowledgement deadline | No fixed expiry measured from application submission. | A separate provision may equate receipt and acknowledgement or impose a time bound. |
| E. Exception/proviso or extension | Applicable exception changes the decision or filing period. | Extension may require notice, reasons, approval or be limited to a particular class. |
| F. Unavailable external rule | A material prescribed condition cannot be decided from the bill alone. | The bill may independently settle the particular query notwithstanding the missing rule. |

Include deemed approval, precise boundary dates and expired filing periods where the 5–10 examples allow. For every actual example record the strongest apparent interpretation, a plausible counterinterpretation, evidence on both sides and the supported or indeterminate resolution. Do not fabricate an example's clause or bill to fill a category; record a coverage gap if the category is not found in the selected bills. Synthetic tests may supplement, but never replace, the introduced-bill examples.

## 6. Four-day feasibility sprint and deliverables

| Day | Work | Proposed repository artifacts |
|---|---|---|
| 1 | Finalize scope and falsifiable question; verify 3–5 introduced bills with official versions and provenance. | `project_proposal.md`, `mathematical_formulation.md` (initial design), `pilot_bill_manifest.csv` |
| 2 | Manually inspect relevant full texts; produce 5–10 examples including negative and indeterminate cases; record source offsets and competing readings. | `annotations/pilot_cases.json`, `annotations/annotation_guidelines.md` |
| 3 | Freeze a minimal transparent schema; implement a hand-checkable baseline if feasible; compare each output with the manual interpretation and test boundaries. | `schema/case.schema.json`, `src/solver.py`, `tests/test_solver.py`, `results/pilot_results.json` |
| 4 | Consolidate evidence, error log, counterexamples, unresolved dependencies, resource requirements, risks and explicit decision. | `feasibility_note.md`, `README.md`, reproducible run instructions, test logs |

The listed paths are proposed, not existing files. The model starts with manual clause encoding and deterministic rule execution; automated extraction, retrieval or LLMs are not necessary to demonstrate the initial reasoning feasibility. The sprint annotations are provisional researcher checks, not independently validated gold labels. No external expert recruitment, large-scale annotation/analysis, production application or publication commitment is authorized in this sprint.

## 7. Mandatory gates before scaling

All five gates must be assessed separately. A successful sprint permits supervisor consideration of a larger validation design, not an automatic scale-up or a scientific/legal validity claim.

| Gate | Required evidence before scaling / making the relevant claims |
|---|---|
| A — Doctrinal validity | Independent suitably qualified legal readers defend interpretations and exact supporting clauses; document disagreements, counterreadings and adjudication. No self-validated gold standard. |
| B — Computational validity | Reproducible execution, correct event and temporal boundaries, exceptions, precedence, abstention and trace integrity on documented tests. Distinguish encoding errors from solver errors. |
| C — Statistical validity | Prospectively freeze population, taxonomy, sampling frame, hypotheses, primary metrics, baselines and analysis plan; independently blinded annotations by at least two qualified legal readers, agreement and adjudication; powered or precision-justified stratified sample with bill-level held-out evaluation. |
| D — Scientific validity | Specify and test a novel, falsifiable mathematical contribution; demonstrate incremental value over credible baselines with genuinely independent evaluation. An answer-producing interface alone is not evidence. |
| E — Corpus governance | Verify unique bill identity, introduced version, authoritative URL, permissions/lawful use, extraction quality and deduplication; keep LegalBench-India separate. |

### 7.1 Prospective statistical protocol (design only; not executed)

- Define the target population as eligible introduced Indian parliamentary bills within a frozen coverage period and source frame; define units (bill, proposed procedure, remedy-specific fact pattern), inclusion/exclusion rules and missing-source handling. Record denominator and selection process. Distinguish representative sampling from deliberately oversampled adversarial strata; use sampling weights for population estimates where appropriate.
- Stratify by bill, subject/procedure and outcome type, with hard negatives and indeterminate cases; predefine rare-category coverage and sampling/weighting method. Prevent duplicate, near-duplicate and related-version leakage by grouping at bill level (and duplicate family level where necessary). Keep development separate from an untouched held-out test set.
- Have at least two qualified legal readers independently annotate while blinded to model outputs and each other's labels. Report pre-adjudication agreement (raw agreement and a suitable chance-corrected statistic, e.g., Cohen's kappa for two categorical raters), disagreements, class imbalance, adjudication protocol and remaining uncertainty. Do not force a determinate label where text is indeterminate.
- Benchmark retrieval/rule-only, direct LLM and retrieval-augmented LLM against the proposed solver using matched source access, fact patterns and output requirements; separately assess oracle/manual encoding versus automatic extraction. Define the retrieval/rule-only baseline to omit the proposed joint constraint/uncertainty mechanism, and document differences and ablations.
- Report class-wise precision/recall, false-positive appeal claims (including a rate among non-available/indeterminate reference cases and counts), citation support accuracy, timing/interval errors, correct abstention, coverage and performance on rare categories. Track determinate answers on indeterminate gold cases as errors. Report uncertainty intervals accounting for clustering by bill (e.g., bill-level bootstrap); compare methods on the same cases. If probabilistic confidence is issued, assess calibration; none is issued in the minimal solver.
- Predefine the primary endpoint(s), meaningful effect/precision, acceptable coverage loss, multiple-comparison handling and sample-size/power or confidence-interval precision justification using anticipated cluster sizes, intra-bill dependence and class prevalence. Do not treat provisions as independent bills. The sprint cannot estimate statistical validity reliably.
- Conduct error analysis and sensitivity to OCR/extraction quality, missing cross-references, perturbations of facts and time boundaries, and robustness across subjects and rare categories.

## 8. Corpus governance and provenance

For the selected pilot documents record canonical identity (title, bill number/year and House where applicable, introduction date, language and version), authoritative source URL, retrieval date, PDF hash, page count, version verification evidence and extraction method/version/hash. Record original PDF and extracted text separately, with reproducible offsets. Compare exact hashes and near-duplicate candidates; do not count duplicates as distinct bills. Inspect relevant pages against the source PDF, especially scanned pages, provisos and tables. Track permissions, licensing/reuse restrictions and lawful use before redistribution or scaling; link rather than redistribute where permission is unresolved.

Keep LegalBench-India, any enacted-law calibration, and synthetic counterexamples outside the introduced-bill evaluation corpus and its counts. Maintain separate namespaces/paths and a manifest that distinguishes sources and roles. The full corpus size, completeness, source rights and deduplication remain unverified; only a limited pilot manifest is in scope now.

## 9. Sprint exit decision

**GO (to seek approval for the next validation-design stage only):** source/version provenance is verified for the pilot, case traces are inspectable, required adversarial categories are addressed or explicitly identified as gaps, the baseline (if implemented) is reproducible and manually checked, and critical unsupported affirmative claims and timing defects are resolved within the supported fragment. All limitations and unpassed gates are disclosed.

**REVISE:** material ambiguity, extraction, representation, exception/trigger logic, provenance or test coverage prevents a credible feasibility finding, but a targeted correction is plausible.

**NO-GO:** the scoped representation cannot faithfully express the selected procedures, evidence cannot be obtained lawfully/reliably, or core questions are systematically unsupported by the available source material with no credible bounded remedy.

The exit decision is not yet made. Independent doctrinal, statistical and scientific validation remain future gates; no larger study starts without supervisor review and authorization.

## 10. Basis and open decisions

This charter revises the original repository proposal in response to the supervisor's supplied feasibility instructions. It sets a research protocol, not an independently verified doctrinal opinion. Exact bills, legal annotations, supported time conventions, corpus inventory, source permissions, solver implementation, test results, novelty relative to prior work and statistical design parameters remain to be established. The proposed paths, outcome labels and conditional exit criteria are design choices for review. The companion specification defines the initial mathematical semantics and synthetic checks.
