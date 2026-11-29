import hashlib,json
from pathlib import Path
from jsonschema import Draft202012Validator
ROOT=Path(__file__).resolve().parents[1]
def read_json(path): return json.loads((ROOT/path).read_text(encoding='utf-8'))
def sha(b): return hashlib.sha256(b).hexdigest()
def require(ok,msg):
    if not ok: raise ValueError(msg)
def check_manifest(manifest):
    ids=set(); hashes=set()
    for m in manifest:
        require(m['record_id'] not in ids,'duplicate record ID'); ids.add(m['record_id'])
        require(m['sha256'] not in hashes,'duplicate PDF'); hashes.add(m['sha256'])
        require(sha((ROOT/m['local_path']).read_bytes())==m['sha256'],'PDF hash mismatch: '+m['record_id'])
        require(len(m['page_files'])==m['pdf_pages'],'page count mismatch')
        if m['disposition']=='identity_match_provisional': require(m['observed_version']=='introduced','non-introduced bill')
    return {m['record_id']:m for m in manifest}
def validate(case,manifest):
    Draft202012Validator(read_json('schema/case.schema.json')).validate(case)
    ev=case['events']; facts=case['facts']; evidence={e['id']:e for e in case['evidence']}
    require(len(evidence)==len(case['evidence']),'duplicate evidence')
    if case['kind']=='real':
        m=manifest[case['bill_id']]; require(m['disposition']=='identity_match_provisional','quarantined PDF used')
        for e in evidence.values():
            require(e['pdf_page'] in case['coverage']['operative_pages'],'evidence outside reviewed operative text')
            require(e['source_path']==m['page_files'][e['pdf_page']-1],'wrong page source')
            s=' '.join((ROOT/e['source_path']).read_text(encoding='utf-8').split())
            require(sha(s.encode())==e['source_sha256'],'page hash mismatch')
            require(0<=e['start']<e['end']<=len(s) and s[e['start']:e['end']]==e['quote'],'evidence offset mismatch')
    else:
        require(case['bill_id'] is None and all(e['source_path'] is None for e in evidence.values()),'synthetic source mislabelled')
    for event in ev.values():
        if event['state']=='absent': require(event['lo'] is None and event['hi'] is None and event['optional'],'invalid absent event')
        else: require(event['lo'] is not None and (event['hi'] is None or event['hi']>=event['lo']),'invalid event range')
    ids=set()
    for r in case['rules']:
        require(r['id'] not in ids,'duplicate rule'); ids.add(r['id'])
        require(r['event'] in ev,'missing anchor'); require(set(r['guard'])<=set(facts),'missing guard variable')
        require(r['end_offset'] is None or r['end_offset']>=r['start_offset'],'invalid window')
        require(bool(r['evidence_ids']) and set(r['evidence_ids'])<=set(evidence),'missing rule evidence')
    d=case['decision_deadline']
    if d:
        require(d['event'] in ev,'missing deadline anchor'); require(bool(d['evidence_ids']) and set(d['evidence_ids'])<=set(evidence),'missing deadline evidence')
    require(len([v for v in facts.values() if v is None])<=12,'too many unknown guards for this prototype')
