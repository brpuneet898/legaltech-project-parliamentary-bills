# Feasibility sprint 2 — runbook (repo root)

Extract ZIP directly into existing repository root. All files are additions; the migration modifies two existing manifest files and moves two PDFs. Do not overwrite full metadata, existing solver or cases. Python 3.11+; use existing requirements.txt (`jsonschema==4.26.0`, `PyMuPDF==1.26.7`). Repo should remain private unless rights cleared. No network calls in scripts (pip and git commands are separate).

```bash
python -m pip install -r requirements.txt
python -m src.sprint2 migrate-pilot
python run_all.py
python -m unittest discover -s tests -v
python -m src.sprint2 prepare --pdf-root "PATH_TO_YOUR_EXISTING_FULL_PDF_FOLDER"
```

If an existing audited complete frame is available, use `--verified-frame path/to/verified_frame.csv` on the **first** prepare instead, see SCREENING_PROTOCOL.md. Default is a candidate-frame audit; no claim of representative official population. The repo itself has only five PDFs; using only it will leave virtually all sample files missing. Multiple `--pdf-root` flags are supported. No downloads. Review `results/sprint2/sample_review.csv` with actual PDFs and fill fields per protocol. Keep the frozen sample and identity audit. Open the review CSV in a CSV-aware editor; save UTF-8 CSV, not XLSX. Then run:

```bash
python -m src.sprint2 report
```

Share `results/sprint2/corpus_counts.json`, `pilot_document_audit.csv`, `sample_design.json`, `sample_review.csv`, `prevalence_results.json`, `prevalence_report.md`, and original `results/test_log.txt`. Review rights before committing any sampled PDFs, text packets or evidence excerpts; do not commit absolute local paths if avoidable. The default raw extract packets are generated under `results/sprint2/review_packets/` and are not needed in a public repo. Keep source references and hashes for reproducibility. Review `git status` and `git diff` before staging. Do not commit `.venv` or raw packets. If permitted, keep sampled documents in a private repo and use relative source paths; otherwise an authorized hash-verified source-fetch plan remains required for full sample reproducibility. 

After staging allowed changes and committing/pushing to main, verify the **actual pushed commit** in a separate clean clone (not the working directory):

```bash
git clone https://github.com/brpuneet898/legaltech-project-parliamentary-bills.git legis-clean-check
cd legis-clean-check
python -m venv .venv
# activate venv, or use its Python executable
python -m pip install -r requirements.txt
python run_all.py
python -m unittest discover -s tests -v
python -m src.sprint2 audit-pilot
```

Use actual clean-clone stdout and exit codes, not historical test log. The original runner will still print two `quarantined` records because the logical historical disposition intentionally remains. That does not mean the files remain in quarantine. No GO decision until complete prevalence and supervisor review. No expert recruitment or larger experiments.
"C:\Users\brpun\Downloads\bills-20261213T131224Z-1-001\bills"