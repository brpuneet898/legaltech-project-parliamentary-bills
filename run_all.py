#!/usr/bin/env python3
"""Run the fixed feasibility sample. Never accesses the corpus or an API."""
import csv,json,subprocess,sys
from collections import Counter
from pathlib import Path
from src.solver import solve
from src.verify_extraction import verify
from src.validation import ROOT,read_json,check_manifest,validate,require

def main():
    results=ROOT/'results';results.mkdir(exist_ok=True)
    verify()
    manifest=check_manifest(read_json('data/pilot_manifest.json'))
    all_cases=[]; seen=set(); output={}
    for group,filename in [('real','pilot_cases.json'),('synthetic','synthetic_cases.json')]:
        cases=read_json('annotations/'+filename); out=[]
        for c in cases:
            require(c['kind']==group,'wrong cohort'); require(c['case_id'] not in seen,'duplicate case');seen.add(c['case_id']);validate(c,manifest)
            # Expected labels are withheld from solver input.
            prediction=solve({k:v for k,v in c.items() if k not in ('expected','apparent_interpretation','counterinterpretation','resolution','annotation_status')})
            prediction.update(expected=c['expected'],matches_draft_expectation=prediction['label']==c['expected']);out.append(prediction);all_cases.append((c,prediction))
        output[group]=out
        (results/('pilot_results.json' if group=='real' else 'synthetic_results.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    with (results/'case_results.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f);w.writerow(['cohort','case_id','bill_id','remedy_type','day','label','draft_expected','match','decision_deadline_model','earliest_possible_model','earliest_guaranteed_model','last_date_model','reason'])
        for c,r in all_cases:w.writerow([c['kind'],c['case_id'],c['bill_id'],c['remedy_type'],c['query_day'],r['label'],c['expected'],r['matches_draft_expectation'],json.dumps(r['decision_deadline']['bounds']),r['earliest_possible'],r['earliest_guaranteed'],json.dumps(r['last_date']),r['reason']])
    tests=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=ROOT,capture_output=True,text=True)
    (results/'test_log.txt').write_text(tests.stdout+tests.stderr,encoding='utf-8')
    print('SOURCE AUDIT:',len(manifest),'records;',sum(m['disposition']=='quarantine' for m in manifest.values()),'quarantined')
    for group,rr in output.items():
        print(group.upper(),len(rr),'cases',dict(Counter(x['label'] for x in rr)),sum(x['matches_draft_expectation'] for x in rr),'match draft expectations')
        for x in rr: print(f"  {x['case_id']:10} {x['label']:20} possible={x['earliest_possible']} guaranteed={x['earliest_guaranteed']}")
    print(tests.stdout+tests.stderr)
    require(tests.returncode==0,'unit tests failed');require(all(r['matches_draft_expectation'] for _,r in all_cases),'draft expectation mismatch')
    print('REVISE — feasibility only; no scaling authorization. Results written to results/.')
if __name__=='__main__':main()
