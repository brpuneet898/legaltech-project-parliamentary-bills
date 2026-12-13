"""Repair the original sampled record 35 from the already-held PDF.
Run from repo root; no downloads, no substitutions, no automatic legal labels.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil

RECORD = "BILL_5B9D519CA519F22B"
EXPECTED_SHA = "76d9b3c0c16bd73adb56a4f0875ea423177db10b39d4a0016ebb613fb5e33222"

def read_csv(p):
    with p.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        return reader.fieldnames, list(reader)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recovery", type=Path, default=Path("results/sprint2/local_source_recovery.csv"))
    args = parser.parse_args()
    root = Path.cwd()
    folder = root / "results/sprint2"
    sheet = folder / "sample_review.csv"
    fields, rows = read_csv(sheet)
    design = json.loads((folder / "sample_design.json").read_text(encoding="utf-8"))
    if [r["record_id"] for r in rows] != design["sample_ids"]:
        raise SystemExit("Frozen sample IDs/order mismatch; no changes made.")
    _, candidates = read_csv(args.recovery)
    matches = [r for r in candidates if r["record_id"] == RECORD
               and r["candidate_sha256"] == EXPECTED_SHA
               and r["same_as_known_wrong_hash"].strip().lower() == "false"]
    if len(matches) != 1:
        raise SystemExit("Expected unique recovery candidate not found; no changes made.")
    candidate = matches[0]
    path = Path(candidate["candidate_path"])
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != EXPECTED_SHA:
        raise SystemExit("Recovered PDF missing or hash differs; no changes made.")
    row, = [r for r in rows if r["record_id"] == RECORD]
    if row["sample_order"] != "35" or row["bill_number"] != "L" or row["introduced_house"] != "Rajya Sabha":
        raise SystemExit("Sample metadata differs; no changes made.")
    if row["identity_status"] != "MISSING":
        if row["sha256"] == EXPECTED_SHA:
            print("Recovery already applied; no existing annotations overwritten.")
            return
        raise SystemExit("Record is no longer marked missing; inspect manually.")
    from src.sprint2 import extract
    packet = folder / "review_packets" / f"035_{RECORD}.txt"
    extraction = extract(path, packet)
    old = dict(row)
    row.update(local_pdf=str(path.resolve()), sha256=EXPECTED_SHA,
               extract_status=extraction, identity_status="UNRESOLVED",
               observed_title="Employees’ Provident Funds and Miscellaneous Provisions (Amendment) Bill, 2012 (provisional cover match)",
               observed_number_year="L of 2012", observed_house="Rajya Sabha",
               version="INTRODUCED", identity_reference="Local recovery CSV, PDF cover page 1; official reference pending",
               full_operative_review="NO", operative_pages="", any_remedy="UNKNOWN",
               appeal_against_silence="UNKNOWN", categories="", clause="", pdf_page="", evidence="",
               reason="Previously missing PDF recovered at alternate local path. Cover matches number, year, house and date. Full title, authoritative identity and operative review pending.")
    backup = folder / "sample_review.before_local_recovery.csv"
    if not backup.exists():
        shutil.copy2(sheet, backup)
    temp = sheet.with_suffix(".tmp")
    with temp.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    temp.replace(sheet)
    (folder / "local_recovery_applied.json").write_text(json.dumps({
        "record_id": RECORD, "old_path": old["local_pdf"], "old_hash": old["sha256"],
        "new_path": row["local_pdf"], "new_hash": EXPECTED_SHA,
        "sample_order": 35, "identity_status": "UNRESOLVED", "extract_status": extraction,
        "note": "Same original sampled ID; no substitution or automatic legal classification."
    }, indent=2) + "\n", encoding="utf-8")
    print("Sample 35 restored; extraction:", extraction)
    print("Identity remains UNRESOLVED and remedy UNKNOWN pending review.")
    print("Packet:", packet)

if __name__ == "__main__":
    main()
