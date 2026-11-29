# Four-day feasibility note
**LegisComprehend | Clause-Grounded Temporal Reasoning for Statutory Remedies: Administrative Silence in Indian Parliamentary Bills**

**Decision: REVISE before any scale-up.** The constrained reasoning task is technically feasible on manually encoded cases. The pilot neither establishes legal validity nor demonstrates automatic text comprehension or incremental scientific value. All findings concern proposed procedures as introduced, not binding law or advice.

## 1. Day 1 — doctrine, question and provenance

The old LCCI complexity index is not the target. New question: conditional on introduced bill B, scenario s, target statutory remedy r and time t, can a transparent rule model determine availability and temporal bounds, provide exact supporting clauses, and abstain correctly when the available text does not determine an answer? Falsifiable hypothesis for later evaluation: clause-grounded temporal constraint reasoning reduces unsupported affirmative appeal claims relative to retrieval-only, direct LLM and RAG baselines without unacceptable loss of supported-answer coverage, while improving timing and evidence support. See unchanged `project_proposal.md`, `mathematical_formulation.md`, and implementation scope note.

The five records were selected by the user as the first five metadata records, not stratified by desired outcomes. The supplied metadata snapshot contains 6,061 rows (not 6,061 verified unique introduced bills). Only the first five were inspected; the local metadata snapshot and repo blob differ, so the full CSV is not overwritten. Both charter files match repository blobs at inspection. The five PDFs have distinct SHA-256 hashes. Metadata catalogue URL is generic. Each document was inspected against its cover; official references were separately located. Three match the expected introduced identity; two fail. No local-vs-official byte matching or corpus-wide deduplication was performed.

| Metadata target | Local cover | Disposition | External source verification |
|---|---|---|---|
| Indian Trusts (Amendment) Bill, 2009, 61 | Employees' State Insurance (Amendment) Act, 2010, No. 18; Gazette/assent | Quarantine, wrong Act | [Official introduction record, 3 Aug 2009](https://sansad.in/getFile/debatestextmk/15/II/0308.pdf?source=loksabhadocs); [PRS copy marked as introduced, 61/2009](https://prsindia.org/files/bills_acts/bills_parliament/2009/Indian_Trusts_Bill_2009.pdf) is a possible recovery lead, not an official verified replacement. |
| Nationalisation of Inter-State Rivers Bill, 2013, 11 | National Parks Bill, 2000, 167, introduced LS | Quarantine, wrong bill | [Official introduction record, 8 Mar 2013](https://sansad.in/getFile/debatestextmk/15/XIII/0803.pdf?source=loksabhadocs); correct PDF not recovered. |
| Airlines (Fare Structure) Bill, 2015, 291 | As introduced LS, 291, M.K. Raghavan | Provisional | [Official introduction, 18 Dec 2015](https://eparlib.sansad.in/bitstream/123456789/758888/1/1812F_16_VI.pdf); direct official bill-text URL not located. |
| Financial Assistance to Unemployed Post-Graduates Bill, 2019, 216 | As introduced LS, 216, Ramesh Bidhuri | Provisional | [Official introduced PDF](https://sansad.in/getFile/BillsTexts/LSBillTexts/Asintroduced/216%20of%202019%20as.pdf?source=legislation), cover and relevant clause text match; bytes not compared. Metadata gives 3 Dec 2021 introduction, not verified independently; 2019 printed year is distinct. |
| Food Safety and Standards (Amendment) Bill, 2026, XI | As introduced RS, 6 Feb 2026, XI, Swati Maliwal | Provisional | [Official introduction debate](https://cms.rajyasabha.nic.in/UploadedFiles/Debates/OfficialDebatesDatewise/Floor/270/622026/06022026.pdf); direct official bill-text URL not located. |

Provenance is thus partially verified, not passed. The 2009 and 2013 files are scan-only or almost entirely so; visual covers establish mismatch without OCR. Text-bearing pages of retained bills were read; Food Safety existing-Act annexure and blank page are not new operative text. Full page extracts and offsets are retained for repeatable checks. Permissions for public redistribution and LegalBench-India separation are not inferred from public availability.

## 2. Day 2 — clause-spanning cases

Ten real-bill hypothetical scenarios, from three matching PDFs, and eight explicitly synthetic cases. The labels are AI-assisted draft judgments after reading the clauses; independent human legal review has not occurred. `annotations/bill_annotations.json` records all five identities and case links; `pilot_cases.json` contains actor, authority, scope, fact pattern, triggers, constraints, provisos, references, source offsets, competing readings, resolution and expected status. The two wrong documents have no purported legal annotations for their intended titles.

| ID | Source/target | Draft output at checkpoint |
|---|---|---|
| AIR-01 | 2015 cls 2–6; appeal against excess-fare complaint silence | NO_EXPRESS_REMEDY |
| AIR-02 | 2015 cls 3–6; compensation claim procedure | INDETERMINATE |
| PG-01 | 2019 cls 1,2,4,6; appeal for unanswered assistance request | NO_EXPRESS_REMEDY |
| PG-02 | 2019 cls 1–3,5,6; prescribed training procedure | INDETERMINATE |
| FOOD-01 | 2026 cl 3, proposed s23(7)(b); State escalation at day 60 | NOT_AVAILABLE |
| FOOD-02 | same, day 61 | AVAILABLE (conditional trigger) |
| FOOD-03 | same, Food Authority supervisory review at day 91 | AVAILABLE (conditional trigger) |
| FOOD-04 | 2026 cl 3; appeal against silence at day 91, amendment text only | NO_EXPRESS_REMEDY |
| FOOD-05 | 2026 cls 3–4; advertising complaint, day 91 | INDETERMINATE |
| FOOD-06 | 2026 cl 3; receipt date unknown, day 61 since submission | INDETERMINATE |

Key case: proposed s23(7)(b)(i)–(v), PDF p3, gives distinct clocks: acknowledgment within 24h from submission; routing within 48h from receipt; preliminary verification within 15 days of receipt; final action/closure within 60 days from receipt; automatic escalation beyond 60 and 90 days. Under stipulated implementation, receipt on day 0, continued unresolved status and the illustrative elapsed-day grid, day 60 is still the closure deadline; day 61 is the first modeled State escalation checkpoint and day 91 the first modeled supervisory review checkpoint. These are conditional model indices, not verified civil-date bounds, actual transfer guarantees, or rights to file an appeal. The proposal does not expressly create a deemed refusal. Section 23(5) extends operator compliance timelines, not necessarily complaint clocks; section 24(8) establishes another system with no stated identical timeline. Exact source references and counterreadings are in JSON.

Required adversarial coverage:

| Professor category | Real sample | Synthetic computation fixture |
|---|---|---|
| A express deemed refusal and appeal | Not found | SYN-A |
| B decision deadline, no appeal against silence | FOOD-04 | SYN-B |
| C appeal only against written order | Not found; hearing/order is not an appeal | SYN-C |
| D acknowledgement starts unbounded clock | Not found; FOOD-06 is receipt uncertainty and has an express acknowledgement duty | SYN-D |
| E proviso changes timing | Not found for remedy clock; operator-compliance proviso and eligibility exclusions are different | SYN-E, SYN-H |
| F unavailable external rule | AIR-02, PG-02, FOOD-05 | SYN-F |

SYN-G checks deemed approval is not refusal. Real coverage is incomplete; synthetic success cannot close this gap. A separate enacted RTI illustration is optional and intentionally omitted to avoid conflation. No additional bills were added outside the user's five.

## 3. Day 3 — schema and prototype

`schema/case.schema.json` validates the annotation contract. `src/solver.py` is a transparent, deterministic event-window constraint baseline. It enumerates unknown Boolean guards, applies explicit priority, computes possible/guaranteed windows analytically, and returns reason/evidence references. It separates decision deadlines from remedies. It abstains for material missing dependencies, unsupported priority conflict and unresolved time convention. A known absence of written order is not represented as unknown. `src/validation.py` rejects invalid ranges, missing anchor/evidence, quarantined source use and offset mismatch. `src/verify_extraction.py` re-extracts all five PDFs. No NLP extraction or LLM used for solver reasoning; AI assisted annotation preparation. General temporal networks, multiple simultaneously active routes and civil calendar arithmetic remain outside the executable fragment.

Actual run: 10/10 real draft expectations matched (3 no express, 4 indeterminate, 1 not available, 2 available); 8/8 synthetic expectations matched. Sixteen unit tests passed, including exhaustive interval checks on bounded examples, missing-event/extension/precedence tests, source integrity and mutation tests. These are self-authored regression checks, not accuracy estimates, not independent legal checks. Results/logs in `results/`. All ten real labels were inspected against the clause-grounded draft reasoning; no external legal reader validation. There are zero affirmative statutory appeal findings on real cases. The two affirmative findings concern automatic escalation triggers.

## 4. Day 4 — closeout and gates

| Gate | Status | Evidence / remaining work |
|---|---|---|
| A doctrinal validity | NOT PASSED | Draft codebook and source spans; independent legal readers, disagreement/adjudication still needed after authorization. |
| B computational validity | PARTIAL | Tested constrained fragment, repeatable results; no independent legal encoding validation or full model implementation. |
| C statistical validity | NOT PASSED | Convenience sample, ten correlated cases across three bills; no held-out set or independent labels. Proposed protocol in validation_plan.md, not frozen. |
| D scientific validity | NOT PASSED | Candidate contribution: evidence-linked possible/necessary remedy windows with conservative abstention; no novelty or incremental value demonstrated. |
| E corpus governance | NOT PASSED | Two mismatches; direct official text and byte matching incomplete; permissions, unique identities, near-duplicates and extraction quality unresolved. |

**REVISE**: present the sprint package to the professor, request direction on repairing the two records and selecting genuine missing adversarial categories. Obtain provenance and lawful-use clearance. Only after approval, refine solver and freeze the statistical protocol before a larger study. No 100–200 provision expansion, full corpus run, expert recruitment, production application, or publication commitment. Risks and prioritized fixes in `results/error_analysis.md`. Resources: Python and a local machine suffice for this prototype; legal review and provenance repair require authorized human effort; API budget only after approval. The requested tiny sprint does not certify any of the five gates as passed.
