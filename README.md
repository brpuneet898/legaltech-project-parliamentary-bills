# LegisComprehend — four-day feasibility package

**Clause-Grounded Temporal Reasoning for Statutory Remedies: Administrative Silence in Indian Parliamentary Bills**

Research prototype only; introduced proposals, not binding law or individual legal advice. **Recommendation: REVISE before scaling.** Start with `feasibility_note.md`. The package is a fixed five-record sprint, not a corpus pipeline. It uses no LLM/API, does not download new bills and does not make legal validation claims.

## Install and reproduce

Extract this ZIP into your existing repository root (or a fresh folder). The archive has root-level files, no nested project wrapper. The two existing charter files are included unchanged (their Git blob hashes match the inspected repository). **Do not replace your full bills-metadata.csv**; the archive includes only `data/pilot_metadata.csv` for the five records. No GitHub changes have been pushed. Use Python 3.11+ (tested with Python 3.13 and pinned packages).

```powershell
# Windows PowerShell, from repo root
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run_all.py
```

```bash
# Linux/macOS
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python run_all.py
```

If your environment already has the pinned dependencies, just `python run_all.py`. Output is in `results/` (JSON with rule trace and time bounds; CSV summaries; unit-test log). Failures produce nonzero exit status. Runs are deterministic. `python -m unittest discover -s tests -v` runs tests separately. `python -m src.verify_extraction` re-extracts all five local PDFs and checks the page text against bundled extracts; no OCR is run on scan-only quarantined files.

## File map

- `project_proposal.md`, `mathematical_formulation.md`: existing research charter and broader mathematical proposal, unchanged; not all theory is implemented. `implementation_scope.md` describes the actual subset.
- `pilot_bill_manifest.csv`, `data/pilot_manifest.json`, `data/pilot_metadata.csv`: five-record identity/provenance audit, with actual header, official reference type, hash, version and disposition. `data/introduced_bills/` holds three identity-matching PDFs; `data/quarantine/` holds two mismatches, never solver inputs. `data/pages/` contains verbatim extracted page text from the supplied files (empty for scans).
- `annotations/bill_annotations.json`: all five records, including the reason each quarantined file cannot be annotated as intended. `pilot_cases.json`: ten bill-grounded hypothetical questions; `synthetic_cases.json`: eight invented fixtures. `annotation_guidelines.md`: codebook; `independent_review_template.csv`: blank review form, not completed expert evidence.
- `schema/case.schema.json`: JSON Schema 2020-12. `src/solver.py`, `src/validation.py`, `src/verify_extraction.py`, `tests/test_solver.py`, `run_all.py`: executable baseline, integrity checks, tests and runner.
- `feasibility_note.md`, `validation_plan.md`, `results/error_analysis.md`: professor-facing report, proposed future protocol and explicit limitations; `results/` also includes actual execution outputs.

## Important distinctions

`AVAILABLE` means the encoded target trigger or permission is necessary under the stated hypothetical model, not that an appeal can legally be filed today. Food Safety cases are automatic escalation and supervisory review, not statutory appeals. The day grid is conditional; no calendar-date conclusions or actual implementation claims. `NO_EXPRESS_REMEDY` is limited to the reviewed introduced text and specified target; it does not exclude other legal remedies. `INDETERMINATE` may reflect material unavailable rules or possible-but-not-necessary availability. No automatic API annotation has been built; later machine annotations must be reviewed independently before becoming evaluation references.

## Data handling

Keep the bundle private and use for supervisor review only until permissions and source provenance are confirmed. Do not commit original PDFs, extracted full text or quarantined files to a public repository without permission. `.gitignore` protects these files on new adds (does not untrack previously committed files). Keep a private local copy to reproduce tests. The two mismatches must be reacquired from authoritative introduced-text sources and re-reviewed, not silently relabelled. LegalBench-India is separate; no import, join or release is authorized. The metadata CSV is not proof of unique introduced bills. No scaling or expert recruitment was initiated.
