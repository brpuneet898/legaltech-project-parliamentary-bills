import unittest
from src.sprint2 import wilson, draw, select_frame, summarize, REVIEW, SAMPLE_FIELDS

class Sprint2Tests(unittest.TestCase):
    def test_wilson_zero(self):
        lo,hi=wilson(0,100); self.assertAlmostEqual(lo,0); self.assertAlmostEqual(hi,0.0369935,places=6)
    def test_wilson_ten(self):
        lo,hi=wilson(10,100); self.assertAlmostEqual(lo,0.055229,places=5); self.assertAlmostEqual(hi,0.174366,places=5)
    def test_draw_reproducible_unique(self):
        a=list(range(200)); self.assertEqual(draw(a,20261213,100),draw(a,20261213,100)); self.assertEqual(len(set(draw(a,20261213,100))),100)
    def test_frame_does_not_include_missing_download(self):
        a=[dict(record_id='b',pdf_file='b.pdf',download_status='downloaded'),dict(record_id='a',pdf_file='',download_status='pending')]
        f,k=select_frame(a); self.assertEqual([r['record_id'] for r in f],['b']); self.assertEqual(k,'downloaded_metadata_candidate_frame')
    def row(self, label='YES'):
        r={k:'x' for k in SAMPLE_FIELDS};r.update(identity_status='VERIFIED',version='INTRODUCED',full_operative_review='YES',any_remedy=label,appeal_against_silence=label); return r
    def test_missing_is_not_negative(self):
        r=self.row(); r['identity_status']='MISMATCH'; a=summarize([self.row(),self.row('NO'),r],'any_remedy'); self.assertEqual((a['positive'],a['negative'],a['unresolved']),(1,1,1)); self.assertIsNone(a['draw_wilson_95']); self.assertEqual(a['draw_missingness_bounds'],[1/3,2/3])
    def test_positive_without_clause_unresolved(self):
        r=self.row(); r['clause']=''; self.assertEqual(summarize([r],'any_remedy')['unresolved'],1)
    def test_act_excluded(self):
        r=self.row(); r['version']='ACT'; self.assertEqual(summarize([r],'any_remedy')['unresolved'],1)
    def test_complete_draw(self):
        a=summarize([self.row(),self.row('NO')],'any_remedy'); self.assertEqual(a['draw_proportion'],0.5); self.assertIsNotNone(a['draw_wilson_95'])
    def test_appeal_subset(self):
        r=self.row(); r['any_remedy']='NO'; self.assertEqual(summarize([r],'appeal_against_silence')['unresolved'],1)
if __name__=='__main__': unittest.main()
