import json, tempfile, unittest
from pathlib import Path
from context_manager import retrieve, checkpoint, resume, REF, encoded, INDEX

SEED=REF/'v1/data/evidence.jsonl'

def write(path, rows):
    path.write_text(''.join(json.dumps(r)+'\n' for r in rows))

def rec(i, domain='scriptwriting', **kw):
    return dict({'id':i,'domain':domain,'title':'routine unrelated archive observation','status':'observed','source':'synthetic test fixture only'},**kw)

class MemoryTests(unittest.TestCase):
    def setUp(self): self.tmp=tempfile.TemporaryDirectory(); self.p=Path(self.tmp.name)
    def tearDown(self): self.tmp.cleanup()
    def test_static_budgets(self):
        sets={'core_instructions':[REF.parent/'SKILL.md',REF/'core/operating-contract.md',REF/'core/context.md',REF/'core/memory-policy.md'],'active_index_profile':[REF/'core/active-index.json',REF/'core/domain-registry.json',REF/'v1/data/profile.json'],'domain_policies':[REF/'domains/scriptwriting'/x for x in ('workflow.md','judgment.md','decisions.md')]}
        for key,files in sets.items(): self.assertLessEqual(sum(p.stat().st_size for p in files),INDEX['budgets_utf8_bytes'][key])
    def test_seed_and_qualifier(self):
        r=retrieve([SEED],'narration numbers script opening','scriptwriting',required=['E10','H07']);
        self.assertTrue({'E10','E11','H07'}<=set(r['record_ids'])); self.assertLessEqual(r['payload_bytes'],r['budget_bytes'])
    def test_qualifier_selected_by_rank(self):
        r=retrieve([SEED],'unreliable evidence evaluator validity false approvals','scriptwriting',k=1)
        self.assertEqual(set(r['record_ids']),{'E10','E11'})
    def test_growth(self):
        base=retrieve([SEED],'narration numbers opening script','scriptwriting',required=['H01','E10'])
        for n in (252,2772):
            f=self.p/'noise.jsonl';write(f,[rec(f'noise-{i:05}',domain='engineering' if i%2 else 'scriptwriting') for i in range(n)])
            r=retrieve([SEED,f],'narration numbers opening script','scriptwriting',required=['H01','E10'])
            self.assertEqual(r['record_ids'],base['record_ids']);self.assertEqual(r['payload_bytes'],base['payload_bytes']);self.assertEqual(r['scanned_unique'],n+28)
    def test_heldout_and_scope(self):
        f=self.p/'x.jsonl';write(f,[rec('hidden',status='held_out',title='script narration numbers'),rec('other',domain='marketing',title='script narration numbers'),rec('test',partition='test'),rec('synthetic',kind='synthetic'),rec('valid',title='script narration numbers')]);r=retrieve([f],'script narration numbers','scriptwriting');self.assertEqual(r['record_ids'],['valid'])
    def test_dedup_and_conflict(self):
        f=self.p/'x.jsonl';x=rec('a');write(f,[x,x]);self.assertEqual(retrieve([f],'routine','scriptwriting')['scanned_unique'],1);write(f,[x,rec('a',title='changed')]);self.assertRaisesRegex(ValueError,'Conflicting',retrieve,[f],'routine','scriptwriting')
    def test_required_missing_and_overflow(self):
        self.assertRaisesRegex(ValueError,'Missing required',retrieve,[SEED],'script','scriptwriting',required=['missing']);self.assertRaisesRegex(ValueError,'exceeds budget',retrieve,[SEED],'script','scriptwriting',required=['E10'],budget=100)
    def test_optional_overflow(self):
        f=self.p/'x.jsonl';write(f,[rec('a',title='script '+('x'*5000)),rec('b',title='script')]);r=retrieve([f],'script','scriptwriting',budget=400);self.assertEqual(r['record_ids'],['b']);self.assertEqual(r['skipped_ranked_ids'],['a'])
    def test_dynamic_qualifiers(self):
        f=self.p/'x.jsonl';write(f,[rec('a',title='script opening',qualifier_ids=['b']),rec('b',domain='marketing',title='important exception')]);r=retrieve([f],'script opening','scriptwriting',k=1);self.assertEqual(set(r['record_ids']),{'a','b'})
    def test_overlap_required_anchors(self):
        f=self.p/'x.jsonl';write(f,[rec(f'noise-{i:05}',title='narration numbers opening script') for i in range(272)]);r=retrieve([SEED,f],'narration numbers opening script','scriptwriting',required=['H01','H06','H07','E10']);self.assertTrue({'H01','H06','H07','E10','E11'}<=set(r['record_ids']));self.assertLessEqual(r['payload_bytes'],r['budget_bytes'])
    def test_checkpoint_exact_and_changed(self):
        a=self.p/'accepted.txt';a.write_bytes('A precise approved line.\nNo paraphrase.\n'.encode());s={'run_id':'1','release_id':'1.2','domain':'scriptwriting','objective':'edit','next_action':'section 2','constraints':['no unsupported figures'],'unresolved':['source rate'],'evidence_ids':['E10','E11']};p=self.p/'state.json';checkpoint(p,s,[a]);
        for i in range(5): self.assertEqual(resume(p,'1.2')['state'],s);checkpoint(p,s,[a])
        self.assertRaisesRegex(ValueError,'Release changed',resume,p,'1.3');a.write_text('A paraphrased line.');self.assertRaisesRegex(ValueError,'Artifact missing or changed',resume,p,'1.2')
    def test_checkpoint_tamper(self):
        s={'run_id':'1','release_id':'1.2','domain':'generic','objective':'x','next_action':'y','constraints':[],'unresolved':[],'evidence_ids':[]};p=self.p/'state.json';checkpoint(p,s,[]);x=json.loads(p.read_text());x['body']['state']['next_action']='changed';p.write_text(json.dumps(x));self.assertRaisesRegex(ValueError,'integrity',resume,p,'1.2')
    def test_checkpoint_budget(self):
        s={'run_id':'1','release_id':'1.2','domain':'generic','objective':'x'*10000,'next_action':'y','constraints':[],'unresolved':[],'evidence_ids':[]};self.assertRaisesRegex(ValueError,'exceeds budget',checkpoint,self.p/'state.json',s,[])
if __name__=='__main__': unittest.main(verbosity=2)
