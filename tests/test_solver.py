import copy, unittest
from src.solver import solve,windows,intersect,merge,contains
from src.validation import read_json,check_manifest,validate
class SolverTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest=check_manifest(read_json('data/pilot_manifest.json'))
        cls.cases={c['case_id']:c for p in ('pilot_cases','synthetic_cases') for c in read_json('annotations/'+p+'.json')}
    def case(self,id): return copy.deepcopy(self.cases[id])
    def test_all_cases_schema_sources(self):
        for c in self.cases.values():
            with self.subTest(case=c['case_id']):validate(c,self.manifest)
    def test_all_draft_expectations(self):
        for c in self.cases.values():
            with self.subTest(case=c['case_id']):self.assertEqual(solve(c)['label'],c['expected'])
    def test_deadline_not_appeal(self):
        r=solve(self.case('SYN-B'));self.assertEqual(r['decision_deadline']['bounds'],[30,30]);self.assertEqual(r['label'],'NO_EXPRESS_REMEDY')
    def test_boundary_and_limitation(self):
        c=self.case('SYN-A')
        for t,label in [(30,'NOT_AVAILABLE'),(31,'AVAILABLE'),(60,'AVAILABLE'),(61,'NOT_AVAILABLE')]:
            c['query_day']=t;r=solve(c);self.assertEqual(r['label'],label);self.assertEqual(r['last_date']['possible_end_bounds'],[60,60])
    def test_ack_unbounded(self):
        r=solve(self.case('SYN-D'));self.assertEqual(r['earliest_possible'],31);self.assertIsNone(r['earliest_guaranteed']);self.assertTrue(r['decision_deadline']['trigger_may_never_occur'])
    def test_absent_order(self):
        r=solve(self.case('SYN-C'));self.assertEqual(r['possible_windows'],[]);self.assertIsNone(r['earliest_possible'])
    def test_extension(self):
        c=self.case('SYN-E');self.assertEqual(solve(c)['earliest_guaranteed'],46);c['facts']['extended']=None;self.assertEqual(solve(c)['label'],'INDETERMINATE')
    def test_disjoint(self):
        r=solve(self.case('SYN-H'));self.assertEqual(r['possible_windows'],[(31,40),(46,55)]);self.assertEqual(r['guaranteed_windows'],[])
    def test_material_dependency(self):
        r=solve(self.case('SYN-F'));self.assertIsNone(r['possible_windows']);self.assertIsNone(r['earliest_possible'])
    def test_bad_time_convention(self):
        c=self.case('SYN-A');c['time_convention']['computable']=False;r=solve(c);self.assertEqual(r['label'],'INDETERMINATE');self.assertIsNone(r['decision_deadline']['bounds'])
    def test_conflicting_priority_abstains(self):
        c=self.case('SYN-A');c['rules'].append(dict(c['rules'][0],id='conflict',effect='block'));self.assertEqual(solve(c)['label'],'INDETERMINATE')
    def test_food_60_61_90_91(self):
        for id,threshold in [('FOOD-02',61),('FOOD-03',91)]:
            c=self.case(id);c['query_day']=threshold-1;self.assertEqual(solve(c)['label'],'NOT_AVAILABLE');c['query_day']=threshold;self.assertEqual(solve(c)['label'],'AVAILABLE')
        self.assertEqual(solve(self.case('FOOD-04'))['label'],'NO_EXPRESS_REMEDY')
    def test_corrupt_evidence_rejected(self):
        c=self.case('FOOD-02');c['evidence'][0]['start']+=1
        with self.assertRaises(ValueError):validate(c,self.manifest)
    def test_quarantine_rejected(self):
        c=self.case('FOOD-02');c['bill_id']=next(k for k,v in self.manifest.items() if v['disposition']=='quarantine')
        with self.assertRaises(ValueError):validate(c,self.manifest)
    def test_interval_against_exhaustive(self):
        for lo in range(3):
            for hi in range(lo,5):
                for start in range(4):
                    for end in range(start,6):
                        for optional in (False,True):
                            sets=[set(range(a+start,a+end+1)) for a in range(lo,hi+1)]+([set()] if optional else [])
                            p,g=windows(dict(state='range',lo=lo,hi=hi,optional=optional),start,end)
                            self.assertEqual({t for t in range(15) if contains(p,t)},set.union(*sets))
                            self.assertEqual({t for t in range(15) if contains(g,t)},set.intersection(*sets))
    def test_no_labels_used_by_solver(self):
        c=self.case('SYN-A');x=solve(c);c['expected']='NOT_AVAILABLE';self.assertEqual(x,solve(c))
if __name__=='__main__':unittest.main()
