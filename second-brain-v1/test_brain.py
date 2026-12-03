import unittest, brain, tempfile, pathlib, json, sys
sys.path.insert(0,str(brain.ROOT/'benchmark')); import run
class TestBrain(unittest.TestCase):
    def test_seed(self):
        rows=brain.read('evidence'); self.assertEqual(len(rows),28); self.assertEqual(len({r['id'] for r in rows}),28); self.assertEqual(sum(bool(r['user_quote']) for r in rows),15); self.assertTrue(all(r['status']=='training_only' for r in rows))
    def test_retrieve(self):
        rows=brain.retrieve('stiff character acting and unnatural movement animation','video'); self.assertTrue(rows); self.assertLessEqual(len(rows),4); self.assertTrue(any(r['id'] in ('E06','H02','H08') for r in rows))
    def test_arms(self):
        t='stiff character animation'; self.assertNotIn('E06',brain.reviewer(t,'video','A')); self.assertIn('PERSONAL PROFILE',brain.reviewer(t,'video','B')); self.assertIn('HISTORICAL EVIDENCE',brain.reviewer(t,'video','C')); self.assertIn('intent, execution and evaluation',brain.reviewer(t,'video','D'))
    def test_challenger_blind(self): self.assertNotIn('PERSONAL PROFILE',brain.challenger('test'))
    def test_governor(self):
        empty={'blocking_risk':False,'objections':[]}; material={'blocking_risk':False,'objections':[{'material':True}]}; self.assertEqual(brain.governor(empty),'finish_review'); self.assertEqual(brain.governor(material),'reconcile_once'); self.assertEqual(brain.governor(material,1),'test_or_escalate'); self.assertEqual(brain.governor(empty,risk='unknown'),'escalate'); self.assertEqual(brain.governor({'blocking_risk':True,'objections':[]}),'escalate')
    def test_invalid_review(self):
        with self.assertRaises(ValueError): brain.validate_review({'verdict':'approve'})
    def test_invalid_critique(self):
        with self.assertRaises(ValueError): brain.validate_critique({'blocking_risk':'false','objections':[]})
    def test_no_memory_in_explorer(self): self.assertNotIn('code-generated',brain.explorer('make a documentary'))
    def test_benchmark(self):
        with tempfile.TemporaryDirectory() as td:
            p=pathlib.Path(td); cases=p/'cases.json'; cases.write_text(json.dumps([{'id':'T1','task':'example','domain':'video','group':'test'}])); out=p/'run'; run.prepare(cases,out); self.assertEqual(len(list(out.glob('*.txt'))),4)
            r={'verdict':'approve','predicted_user_verdict':'approve','material_defects':[],'recommendation':'publish','rationale':'fixture','uncertainty':[],'evidence_ids':[]}
            for arm in 'ABCD': (out/f'T1_{arm}.json').write_text(json.dumps(r))
            gold=p/'gold.json'; gold.write_text(json.dumps({'T1':{'verdict':'rework','defect_ids':['d1']}})); ratings=p/'ratings.json'; ratings.write_text(json.dumps({f'T1_{a}':{'matched_defect_ids':[]} for a in 'ABCD'})); result=run.score(out,gold,ratings); self.assertEqual(result['A']['false_approvals'],1); self.assertEqual(result['A']['defect_recall'],0); self.assertEqual(result['A']['verdict_agreement'],0)
            (out/'T1_A.txt').write_text('tampered'); self.assertRaises(ValueError,run.score,out,gold,ratings)
if __name__=='__main__': unittest.main(verbosity=2)
