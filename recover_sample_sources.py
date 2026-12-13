#!/usr/bin/env python3
"""Local-only recovery shortlist for unresolved source identities in the frozen Sprint 2 draw.
Does not replace files, change labels, use OCR, scrape, or change sample membership.
Run at repository root; requires PyMuPDF (already in requirements.txt).
"""
import argparse, csv, hashlib, json, re, unicodedata
from collections import Counter
from pathlib import Path
import fitz

def norm(s):
    return ' '.join(re.findall(r'[a-z0-9]+', unicodedata.normalize('NFKC',s).casefold()))

def terms(s):
    s=re.split(r'\b(?:PVT MEMBER|GOVT)\b',s,flags=re.I)[0]
    stop=set('the a an of and for to in bill amendment act by shri smt mp'.split())
    return set(norm(s).split())-stop

def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()

def bill_number_match(s, number):
    number=re.escape(norm(number))
    return bool(number and re.search(r'\bbill\s+(?:no|number)\s+'+number+r'\b|\b'+number+r'\s+of\s+(?:19|20)\d{2}\b',s))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pdf-root',required=True,type=Path)
    p.add_argument('--review',type=Path,default=Path('results/sprint2/sample_review.csv'))
    p.add_argument('--output',type=Path,default=Path('results/sprint2/local_source_recovery.csv'))
    p.add_argument('--limit',type=int,default=10)
    a=p.parse_args()
    if not a.pdf_root.is_dir():p.error('PDF root does not exist')
    if a.limit<1:p.error('limit must be positive')
    with a.review.open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
    design=json.loads((a.review.parent/'sample_design.json').read_text(encoding='utf-8'))
    if [r['record_id'] for r in rows]!=design['sample_ids']:raise ValueError('Sample IDs/order do not match frozen design')
    targets=[r for r in rows if r['identity_status'] in ('MISMATCH','MISSING')]
    queries={r['record_id']:(terms(r['short_title']),r) for r in targets}
    candidates={k:[] for k in queries}; counts=Counter()
    for file in sorted(a.pdf_root.rglob('*')):
        if not file.is_file() or file.suffix.lower()!='.pdf':continue
        counts['pdfs_scanned']+=1
        try:
            with fitz.open(file) as d:
                pages=[(i+1,d[i].get_text()) for i in sorted(set(range(min(2,len(d))))|set(range(max(0,len(d)-2),len(d))))]
        except Exception:
            counts['unreadable_pdf']+=1; continue
        cover=' '.join(norm(t) for _,t in pages)
        if len(cover)<40:counts['little_or_no_cover_text']+=1
        filetext=norm(file.name); ft=set(filetext.split())
        for key,(tokens,r) in queries.items():
            if not tokens:continue
            # Title vocabulary overlap in short windows prevents whole-document false matches.
            best=(0,0,'',False)
            for page,t in pages:
                w=norm(t).split(); win=max(15,len(tokens)*3)
                for j in range(0,len(w),max(1,win//3)):
                    snippet=' '.join(w[j:j+win]); overlap=len(tokens&set(snippet.split()))/len(tokens)
                    if overlap>best[0]:best=(overlap,page,snippet,bill_number_match(norm(t),r['bill_number']))
            fscore=len(tokens&ft)/len(tokens)
            num=bill_number_match(cover,r['bill_number'])
            years=re.findall(r'\b(?:19|20)\d{2}\b',r['short_title'])
            year=bool(years and years[0] in cover.split())
            # Only shortlist. Filename alone is not identity evidence.
            if best[0]<.70 and fscore<.90:continue
            score=round(4*best[0]+2*fscore+int(num)+.5*int(year),4)
            candidates[key].append((score,str(file.resolve()),best[1],best[2],best[0],fscore,num,year))
        if counts['pdfs_scanned']%500==0: print('Scanned',counts['pdfs_scanned'],'local PDFs',flush=True)
    fields=['sample_order','record_id','expected_title','expected_number','expected_house','candidate_rank','candidate_path','candidate_sha256','same_as_known_wrong_hash','cover_page','cover_excerpt_normalized','cover_title_term_overlap','filename_term_overlap','bill_number_pattern_found','title_year_found','status']
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('w',encoding='utf-8-sig',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=fields);wr.writeheader()
        for r in targets:
            matches=sorted(candidates[r['record_id']],key=lambda x:(-x[0],x[1]))[:a.limit]
            if not matches:wr.writerow(dict(sample_order=r['sample_order'],record_id=r['record_id'],expected_title=r['short_title'],expected_number=r['bill_number'],expected_house=r['introduced_house'],status='NO_TEXT_CANDIDATE'));continue
            for rank,(_,path,page,snip,cs,fs,num,year) in enumerate(matches,1):
                h=digest(Path(path));wr.writerow(dict(sample_order=r['sample_order'],record_id=r['record_id'],expected_title=r['short_title'],expected_number=r['bill_number'],expected_house=r['introduced_house'],candidate_rank=rank,candidate_path=path,candidate_sha256=h,same_as_known_wrong_hash=bool(r['sha256'] and h==r['sha256']),cover_page=page,cover_excerpt_normalized=snip,cover_title_term_overlap=round(cs,3),filename_term_overlap=round(fs,3),bill_number_pattern_found=num,title_year_found=year,status='MANUAL_IDENTITY_REVIEW_REQUIRED'))
    print(json.dumps(dict(counts),indent=2));print('Target records:',len(targets));print('Shortlist:',a.output);print('No source or classification was modified. Scan-only covers can be missed; no match does not prove absence.')
if __name__=='__main__':main()
