"""Package flagged original local PDFs for review, preserving sampled IDs; no downloads."""
import argparse,csv,hashlib,zipfile,io
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--review',default='results/sprint2/sample_review.csv')
p.add_argument('--output',default='sprint2-originals-review.zip')
p.add_argument('--all',action='store_true',help='Include every available original instead of the priority subset.')
a=p.parse_args()
with open(a.review,encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
priority={12,17,20,51,76}
selected=[r for r in rows if a.all or r['extract_status']=='VISUAL_REVIEW_REQUIRED' or int(r['sample_order']) in priority]
log=[]
with zipfile.ZipFile(a.output,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for r in selected:
        file=Path(r['local_pdf']); status='MISSING'
        if r['local_pdf'] and file.is_file():
            sha=hashlib.sha256(file.read_bytes()).hexdigest()
            if sha==r['sha256']:
                z.write(file,f"pdfs/{int(r['sample_order']):03}_{r['record_id']}.pdf");status='HASH_MATCH'
            else:status='HASH_MISMATCH'
        log.append({'sample_order':r['sample_order'],'record_id':r['record_id'],'pdf_file':r['pdf_file'],'expected_sha256':r['sha256'],'status':status})
    s=io.StringIO(); w=csv.DictWriter(s,fieldnames=list(log[0]) if log else ['status']);w.writeheader();w.writerows(log);z.writestr('manifest.csv',s.getvalue())
print(f'{sum(x["status"]=="HASH_MATCH" for x in log)}/{len(log)} PDFs copied after hash check to {a.output}')
for r in log:
    if r['status']!='HASH_MATCH':print(r)
