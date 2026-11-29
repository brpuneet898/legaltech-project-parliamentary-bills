"""Re-extract locally supplied PDFs with the pinned extractor; detect page drift."""
import fitz
from src.validation import ROOT,read_json,check_manifest,require

def verify():
    m=check_manifest(read_json('data/pilot_manifest.json'))
    for row in m.values():
        with fitz.open(ROOT/row['local_path']) as doc:
            require(len(doc)==row['pdf_pages'],'page count drift')
            for p, path in zip(doc,row['page_files']):
                require(p.get_text()==(ROOT/path).read_text(encoding='utf-8'),'extraction drift: '+path)
    print('Verified page extraction for',len(m),'PDFs; PyMuPDF',fitz.VersionBind)
if __name__=='__main__':verify()
