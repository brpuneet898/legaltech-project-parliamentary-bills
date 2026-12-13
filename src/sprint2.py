"""Offline provenance + fixed-sample feasibility audit. No network calls."""
import argparse, csv, hashlib, json, math, random, re, shutil
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results' / 'sprint2'
SEED = 20261213
N = 100
MOVES = {
 'BILL_0042DD5784585865': ('data/introduced_bills/2000_167_The National Parks Bill, 2000.pdf', 'introduced_other_bill_pending_identity_review'),
 'BILL_0049F7B1CC637C31': ('data/other_versions/2010_18_Employees State Insurance Amendment Act, 2010.pdf', 'enacted_act_out_of_scope'),
}

def sha(p):
    h = hashlib.sha256()
    with open(p,'rb') as f:
        for block in iter(lambda: f.read(1024*1024), b''): h.update(block)
    return h.hexdigest()

def read_csv(p):
    with Path(p).open(encoding='utf-8-sig', newline='') as f: return list(csv.DictReader(f))

def write_csv(p, rows, fields=None):
    p=Path(p); p.parent.mkdir(parents=True,exist_ok=True)
    if fields is None: fields=list(rows[0])
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)

def write_json(p, x):
    p=Path(p); p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')

def require(ok,msg):
    if not ok: raise ValueError(msg)

def wilson(k,n):
    require(0<=k<=n and n>0,'invalid binomial counts')
    z=1.959963984540054; p=k/n; d=1+z*z/n
    c=(p+z*z/(2*n))/d; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return max(0,c-h),min(1,c+h)

def metadata_audit(rows):
    filenames=[r['pdf_file'].strip() for r in rows if r['pdf_file'].strip()]
    keys=Counter((r['introduced_house'],r['bill_number'],r['date_of_introduction']) for r in rows if r['pdf_file'].strip())
    return {'official_count_user_reported':4733,'raw_metadata_rows':len(rows),'unique_record_ids':len({r['record_id'] for r in rows}), 'nonempty_pdf_filenames':len(filenames),'unique_nonempty_pdf_filenames':len(set(filenames)), 'missing_pdf_filename':len(rows)-len(filenames),'download_status':dict(Counter(r['download_status'] for r in rows)), 'ambiguous_house_number_date_groups_among_pdf_records':sum(v>1 for v in keys.values()),'official_minus_pdf_filename_records':4733-len(filenames),'identity_verified_population_size':None}

def migrate():
    """Move bytes without rewriting historical row identity or solver eligibility."""
    p=ROOT/'data/pilot_manifest.json'; rows=json.loads(p.read_text(encoding='utf-8'))
    cp=ROOT/'pilot_bill_manifest.csv'; cr=read_csv(cp)
    require(len(rows)==5 and len(cr)==5,'unexpected pilot manifest size')
    require({r['record_id'] for r in rows}=={r['record_id'] for r in cr},'manifest ID mismatch')
    # Preflight every input before changing anything. Retain historical disposition.
    for r in rows:
        old=ROOT/r['local_path']; new=ROOT/MOVES.get(r['record_id'],(r['local_path'],''))[0]
        require(old.exists() or new.exists(),f'missing pilot: {old}')
        for path in {old,new}:
            if path.exists(): require(sha(path)==r['sha256'],f'hash mismatch: {path}')
        require(old==new or not (old.exists() and new.exists()),f'duplicate paths: {old}, {new}')
    for r in rows:
        if r['record_id'] not in MOVES: continue
        dest,status=MOVES[r['record_id']]; old=ROOT/r['local_path']; new=ROOT/dest
        require(r['disposition']=='quarantine','historical provenance disposition changed')
        if old!=new and old.exists():
            new.parent.mkdir(parents=True,exist_ok=True); shutil.move(str(old),str(new))
        r['local_path']=dest
        for c in cr:
            if c['record_id']==r['record_id']: c['local_path']=dest
    write_json(p,rows); write_csv(cp,cr)
    q=ROOT/'data/quarantine'
    if q.exists() and not any(q.iterdir()): q.rmdir()
    audit_pilot()

def audit_pilot():
    import fitz
    from src.validation import check_manifest
    rows=json.loads((ROOT/'data/pilot_manifest.json').read_text(encoding='utf-8'))
    check_manifest(rows)
    out=[]
    for r in rows:
        with fitz.open(ROOT/r['local_path']) as doc:
            chars=[len(p.get_text().strip()) for p in doc]
        status=MOVES.get(r['record_id'],('', 'identity_match_provisional'))[1]
        out.append({'record_id':r['record_id'],'metadata_title':r['short_title'],'observed_title':r['actual_title'],'version':r['observed_version'],'historical_disposition':r['disposition'],'current_review_status':status,'sha256':r['sha256'],'local_path':r['local_path'],'pages':len(chars),'text_bearing_pages':sum(c>20 for c in chars),'solver_eligible':status=='identity_match_provisional','prevalence_eligible_as_original_record':False,'note':'Original convenience pilot; never automatically included in SRS. Visual review required for scan-only documents.'})
    write_csv(OUT/'pilot_document_audit.csv',out)
    print('All 5 physical documents audited; 3 original provisional matches, 2 historical misattributions (40%).')
    print('National Parks: pending actual-identity review; ESI Act: out of introduced scope. No invented solver cases.')
    return out

REVIEW=['identity_status','observed_title','observed_number_year','observed_house','version','identity_reference','reviewer','review_date','full_operative_review','operative_pages','any_remedy','appeal_against_silence','categories','clause','pdf_page','evidence','reason']
SAMPLE_FIELDS=['sample_order','record_id','bill_number','short_title','date_of_introduction','introduced_house','pdf_file','original_file_name','source_url','local_pdf','sha256','extract_status']+REVIEW
PATTERN=re.compile(r'fail(?:s|ed|ure|ing)?\s+to|no\s+(?:decision|order|response|reply)|not\s+(?:received|receive|disposed|decided|communicated|respond)|within\s+.{0,65}\b(?:days?|months?|hours?)\b|deemed|appeal|escalat|acknowledg|inacti|non[- ]?redress|extension|extended\s+period',re.I)

def pdf_index(roots, wanted):
    idx=defaultdict(list)
    for folder in roots:
        folder=Path(folder).expanduser().resolve()
        require(folder.is_dir(),f'PDF root does not exist: {folder}')
        for p in folder.rglob('*.pdf'):
            if p.name.casefold() in wanted: idx[p.name.casefold()].append(p.resolve())
    return idx

def locate(row,idx):
    # Exact filenames only; never fuzzy-match to a different bill.
    paths=sorted(set(idx.get(row['pdf_file'].casefold(),[]))) if row['pdf_file'] else []
    if not paths: return None,'MISSING'
    hashes={sha(p) for p in paths}
    if len(hashes)!=1: return None,'AMBIGUOUS_FILENAME'
    return paths[0],'FOUND'

def extract(p, out):
    import fitz
    out.parent.mkdir(parents=True,exist_ok=True)
    with fitz.open(p) as d: pages=[x.get_text() for x in d]
    require(bool(pages),'empty PDF')
    out.write_text('\n\n'.join(f'=== PDF PAGE {i} ===\n{s}' for i,s in enumerate(pages,1)),encoding='utf-8')
    hits=[]
    for i,s in enumerate(pages,1):
        s=' '.join(s.split())
        for m in PATTERN.finditer(s): hits.append(f'Page {i}: {s[max(0,m.start()-120):m.end()+180]}')
    out.with_suffix('.hits.txt').write_text('\n\n'.join(hits),encoding='utf-8')
    # Keyword hits are navigation only; never classification; blank pages require visual review.
    return 'VISUAL_REVIEW_REQUIRED' if any(len(s.strip())<40 for s in pages) else 'TEXT_EXTRACTED'

def select_frame(rows, verified_frame=None):
    """If supplied, a separately audited complete frame of metadata IDs. Otherwise use candidate IDs
    with nonempty downloaded filenames as an operational proxy, not a verified population."""
    by={r['record_id']:r for r in rows}; require(len(by)==len(rows),'duplicate record ID')
    if verified_frame:
        f=read_csv(verified_frame); ids=[r['record_id'] for r in f]
        require(len(ids)==len(set(ids)) and set(ids)<=set(by),'invalid verified frame IDs')
        require(all(r.get('identity_status')=='VERIFIED' and r.get('version')=='INTRODUCED' and r.get('identity_reference','').strip() and r.get('canonical_bill_id','').strip() for r in f),'frame missing identity evidence')
        require(len({r['canonical_bill_id'] for r in f})==len(f),'duplicate canonical bill ID')
        return [by[i] for i in sorted(ids)],'user_supplied_identity_verified_frame'
    return [by[i] for i in sorted(by) if by[i]['pdf_file'].strip() and by[i]['download_status']=='downloaded'],'downloaded_metadata_candidate_frame'

def draw(frame,seed,n):
    require(len(frame)>=n,'frame smaller than draw'); return random.Random(seed).sample(frame,n)

def prepare(args):
    metadata=Path(args.metadata).resolve(); rows=read_csv(metadata)
    stats=metadata_audit(rows); write_json(OUT/'corpus_counts.json',stats)
    frame,kind=select_frame(rows,args.verified_frame)
    picked=draw(frame,SEED,N)
    design={'seed':SEED,'n':N,'metadata_sha256':sha(metadata),'frame_type':kind,'frame_n':len(frame),'frame_sha256':hashlib.sha256('\n'.join(r['record_id'] for r in frame).encode()).hexdigest(),'verified_frame_sha256':sha(args.verified_frame) if args.verified_frame else None,'sample_ids':[r['record_id'] for r in picked],'method':'Python random.Random(seed).sample(sorted record IDs,100), without replacement; no substitutions','python_version':__import__('sys').version.split()[0]}
    dp=OUT/'sample_design.json'; sp=OUT/'sample_review.csv'
    if dp.exists(): require(json.loads(dp.read_text(encoding='utf-8'))==design,'frozen draw differs; retain old results and use a separate git branch for any predeclared frame correction')
    else: write_json(dp,design)
    # Preserve all human annotations and sample membership when rerunning prepare.
    prev={r['record_id']:r for r in read_csv(sp)} if sp.exists() else {}
    require(not prev or set(prev)==set(design['sample_ids']),'review sheet IDs differ from frozen draw')
    roots=[ROOT/'data']+[Path(p) for p in args.pdf_root]
    idx=pdf_index(roots,{r['pdf_file'].casefold() for r in picked if r['pdf_file']})
    out=[]
    for i,r in enumerate(picked,1):
        row={k:r.get(k,'') for k in SAMPLE_FIELDS}; row.update(sample_order=i,local_pdf='',sha256='',extract_status='MISSING')
        path,status=locate(r,idx)
        if path:
            row['sha256']=sha(path)
            try: row['local_pdf']=str(path.relative_to(ROOT))
            except ValueError: row['local_pdf']=str(path)
            try: status=extract(path,OUT/'review_packets'/f'{i:03}_{r["record_id"]}.txt')
            except Exception as e: status='EXTRACTION_ERROR: '+type(e).__name__
        row['extract_status']=status
        if r['record_id'] in prev:
            old=prev[r['record_id']]
            require(not old['sha256'] or old['sha256']==row['sha256'],'previously reviewed bytes changed: '+r['record_id'])
            row.update({k:old.get(k,'') for k in REVIEW})
        out.append(row)
    write_csv(sp,out,SAMPLE_FIELDS)
    print(json.dumps(stats,indent=2)); print('Frame:',kind,len(frame),'seed',SEED,'sample',N); print('Extraction:',dict(Counter(r['extract_status'] for r in out)))
    print('Review sample_review.csv manually using sprint2/SCREENING_PROTOCOL.md. No labels assigned automatically.')

def classification(row, endpoint):
    if row['identity_status']!='VERIFIED' or row['version']!='INTRODUCED': return None
    required=['observed_title','observed_number_year','observed_house','identity_reference','reviewer','review_date','sha256','local_pdf','operative_pages','reason']
    if any(not row.get(k,'').strip() for k in required) or row['full_operative_review']!='YES': return None
    if row.get(endpoint) not in ('YES','NO'): return None
    if row.get('appeal_against_silence')=='YES' and row.get('any_remedy')!='YES': return None
    if row[endpoint]=='YES' and any(not row.get(k,'').strip() for k in ('clause','pdf_page','evidence')): return None
    return row[endpoint]=='YES'

def summarize(rows,endpoint):
    labels=[classification(r,endpoint) for r in rows]; k=sum(x is True for x in labels); n=sum(x is not None for x in labels); u=len(rows)-n
    return {'positive':k,'negative':n-k,'unresolved':u,'screened':n,'drawn':len(rows),'complete_case_proportion':k/n if n else None,'complete_case_wilson_95':wilson(k,n) if n else None,'draw_proportion':k/len(rows) if u==0 and rows else None,'draw_wilson_95':wilson(k,len(rows)) if u==0 and rows else None,'draw_missingness_bounds':[k/len(rows),(k+u)/len(rows)] if rows else None}

def report(args):
    design=json.loads((OUT/'sample_design.json').read_text(encoding='utf-8')); rows=read_csv(OUT/'sample_review.csv')
    require([r['record_id'] for r in rows]==design['sample_ids'],'sample IDs/order altered')
    # Recheck the evidence bytes for every row claimed verified.
    hashes={}
    for row in rows:
        if row['identity_status']=='VERIFIED':
            p=Path(row['local_pdf']); p=p if p.is_absolute() else ROOT/p
            require(p.is_file() and sha(p)==row['sha256'],'verified source missing/changed: '+row['record_id'])
            key=(row['observed_house'].strip().casefold(),row['observed_number_year'].strip().casefold(),row['observed_title'].strip().casefold())
            require(key not in hashes and row['sha256'] not in hashes.values(),'duplicate verified identity/bytes in draw; resolve frame before inference')
            hashes[key]=row['sha256']
    endpoints={e:summarize(rows,e) for e in ('any_remedy','appeal_against_silence')}
    full=all(x['unresolved']==0 for x in endpoints.values()); verified_frame=design['frame_type']=='user_supplied_identity_verified_frame'
    data={'design':design,'identity_status_counts':dict(Counter(r['identity_status'] or 'UNREVIEWED' for r in rows)), 'endpoints':endpoints,'decision':'READY_FOR_SUPERVISOR_REVIEW' if full and verified_frame else 'HOLD — incomplete screening or unverified population frame','no_automatic_go_threshold':True}
    write_json(OUT/'prevalence_results.json',data)
    def fmt(p): return 'not estimable' if p is None else f'{100*p:.2f}%'
    def ci(p): return 'not estimable' if p is None else f'{fmt(p[0])}–{fmt(p[1])}'
    lines=['# Sprint 2 — prevalence feasibility result','',f"Frame: {design['frame_type']} (N={design['frame_n']}); fixed seed {design['seed']}; draw n={len(rows)}.", '', '| Endpoint | Positive | Negative | Unresolved | Complete-case estimate (Wilson 95%) | Full draw estimate (Wilson 95%) | Missingness bounds |','|---|---:|---:|---:|---|---|---|']
    for e,x in endpoints.items(): lines.append(f"| {e} | {x['positive']} | {x['negative']} | {x['unresolved']} | {fmt(x['complete_case_proportion'])} ({ci(x['complete_case_wilson_95'])}) | {fmt(x['draw_proportion'])} ({ci(x['draw_wilson_95'])}) | {ci(x['draw_missingness_bounds'])} |")
    lines += ['', 'Complete-case results are descriptive only when unresolved rows remain; the missingness bounds are not confidence intervals. A downloaded metadata draw does not establish population representativeness or unique bill identity. Do not silently replace failed documents or call a keyword hit a positive. Wilson intervals are binomial approximations (sampling fraction small if frame is near 4,733).', '',f"**Decision: {data['decision']}**. No GO/NO-GO cutoff was agreed; supervisor decides after reviewing the primary endpoint and the appeal-only subset. No expansion or expert recruitment."]
    (OUT/'prevalence_report.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print('\n'.join(lines))

def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='cmd',required=True)
    sub.add_parser('migrate-pilot'); sub.add_parser('audit-pilot')
    a=sub.add_parser('prepare'); a.add_argument('--metadata',default=str(ROOT/'bills-metadata.csv')); a.add_argument('--pdf-root',action='append',default=[]); a.add_argument('--verified-frame',help='CSV of separately identity-verified unique introduced bill IDs; see protocol')
    sub.add_parser('report'); args=p.parse_args()
    {'migrate-pilot':lambda _:migrate(),'audit-pilot':lambda _:audit_pilot(),'prepare':prepare,'report':report}[args.cmd](args)
if __name__=='__main__':main()
