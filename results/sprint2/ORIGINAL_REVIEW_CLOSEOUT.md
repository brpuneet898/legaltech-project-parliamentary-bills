# Sprint 2 — original PDF review and closeout status

Decision: **HOLD / REVISE**, not a completed prevalence study. Fixed draw of 100 metadata candidates (N=4,732, seed 20261213), unchanged.

## Original PDF audit

All 17 supplied original PDFs match both the collection manifest and frozen review-sheet SHA-256 values. Nine of the twelve previously visually flagged records were draft-screened negative after reviewing operative text and visual pages. Three were wrong documents (39, 40, 72). Five priority cases were checked against original headers and relevant clauses: 17, 20 (positive broad-remedy candidates), 12, 51, 76 (order-conditioned appeal, category C candidates). No authoritative external source verification was performed in this step.

| Sample | Expected | Observed |
|---|---|---|
| 39 | Population Control Bill, 2004 | Constitution (Amendment) Bill, 2005, no. 4, article 1 |
| 40 | Constitution (Amendment) Bill, 2005, Eighth Schedule | Juvenile Justice (Care and Protection of Children) Amendment Act, 2006, no. 33 |
| 72 | Food Safety and Standards (Amendment) Bill, 2012 | Declaration of Assets by Ministers, Members of Parliament and Civil Servants Bill, 1998, no. 13 |

Together with earlier packet mismatches (5, 23, 85), six of the 100 candidate records have identified document/version mismatches. Three other metadata discrepancies and missing sample 35 remain unresolved. Six is an observed mismatch count in the candidate draw, not an estimated population prevalence of remedies.

## Draft triage totals

- CLAUSE_CANDIDATE: 8
- DRAFT_NEGATIVE: 37
- DRAFT_POSITIVE: 2
- ENACTED_VERSION_MISMATCH: 3
- METADATA_DISCREPANCY: 3
- MISSING: 1
- PENDING_FULL_REVIEW: 43
- WRONG_DOCUMENT: 3

No rows have been promoted to VERIFIED. The original protocol requires a specific authoritative identity reference and complete review; cover matches and local hash equality are useful but not sufficient for that gate. The earlier draft negative classifications also remain provisional. Do not use the draft positives divided by 100 as prevalence. The existing report should remain HOLD and withhold formal Wilson intervals.

## Requirement status

(a) Reproducibility: original pilot sources were committed; clean-clone run/test logs and redistribution permission still need confirmation. (b) Prevalence: candidate draw fixed and triaged, 17 originals audited; 43 full reviews plus other clause candidates, missing/mismatched files and authoritative identity/frame verification remain. (c) Category C provision confirmed in original texts, but strict category A, D or E not yet confirmed. (d) Solver reflection drafted; student must personally revise and explain FOOD-02. (e) Thesis paragraph drafted; exact October 28 deliverables need confirmation.

No new scraping, recruitment, sample substitution, or expansion was undertaken. Recommend supervisor review of the provenance findings and agreement on how to proceed with the identity-verified frame before further work.

## Apply

Replace `results/sprint2/sample_review.csv` and `results/sprint2/screening_triage.csv` with these files; add `results/sprint2/original_pdf_audit.csv` and `results/sprint2/ORIGINAL_REVIEW_CLOSEOUT.md`. Keep `sample_design.json` unchanged. Run `python -m src.sprint2 report` from repository root. It should still withhold the formal estimate; that is expected. Preserve the prior screening summary as historical or label it superseded.
