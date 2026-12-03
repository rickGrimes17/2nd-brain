#!/usr/bin/env python3
"""Prospective A/B/C/D comparison. Human labels must be collected independently."""
import argparse, hashlib, json, pathlib, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1])); import brain

def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def prepare(cases_path,out):
    cases=json.loads(cases_path.read_text()); out.mkdir(parents=True,exist_ok=False)
    if not cases or any(set(c)-{'id','task','domain','group'} for c in cases): raise ValueError('public cases only; no labels allowed')
    ids=[c['id'] for c in cases]
    if len(ids)!=len(set(ids)) or any(not i.isalnum() for i in ids): raise ValueError('unique alphanumeric ids required')
    for c in cases:
        for arm in 'ABCD': (out/f'{c["id"]}_{arm}.txt').write_text(brain.reviewer(c['task'],c['domain'],arm),encoding='utf8')
    manifest={'cases':ids,'groups':{c['id']:c['group'] for c in cases},'case_sha256':digest(cases_path),'seed_sha256':digest(brain.DATA/'evidence.jsonl'),'profile_sha256':digest(brain.DATA/'profile.json'),'prompt_sha256':{p.name:digest(p) for p in out.glob('*.txt')}}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2))
def score(run,labels,ratings):
    m=json.loads((run/'manifest.json').read_text()); gold=json.loads(labels.read_text()); manual=json.loads(ratings.read_text())
    if set(gold)!=set(m['cases']): raise ValueError('gold labels must cover every case')
    for fn,h in m['prompt_sha256'].items():
        if digest(run/fn)!=h: raise ValueError('prompt modified '+fn)
    report={}
    for arm in 'ABCD':
        n=match=rejects=false_approve=pred_match=pred_known=hits=total=0; misses=0
        for cid in m['cases']:
            f=run/f'{cid}_{arm}.json'; r=brain.validate_review(json.loads(f.read_text())); g=gold[cid]; key=f'{cid}_{arm}'; v=manual[key]
            if g['verdict'] not in ('approve','rework','escalate'): raise ValueError('invalid gold verdict')
            if len(g['defect_ids'])!=len(set(g['defect_ids'])): raise ValueError('duplicate defect IDs')
            if len(v['matched_defect_ids'])!=len(set(v['matched_defect_ids'])) or not set(v['matched_defect_ids'])<=set(g['defect_ids']): raise ValueError('invalid matched ids')
            n+=1; match+=r['verdict']==g['verdict']; pred_known+=r['predicted_user_verdict']!='unknown'; pred_match+=r['predicted_user_verdict']==g['verdict']; rejects+=g['verdict']!='approve'; false_approve+=g['verdict']!='approve' and r['verdict']=='approve'; hits+=len(v['matched_defect_ids']); total+=len(g['defect_ids']); misses+=r['verdict']=='escalate'
        report[arm]={'n':n,'verdict_agreement':match/n,'personal_prediction_agreement':pred_match/n,'personal_prediction_coverage':pred_known/n,'false_approvals':false_approve,'nonapprove_gold_count':rejects,'defect_recall':hits/total if total else None,'escalation_rate':misses/n}
    return report
if __name__=='__main__':
    p=argparse.ArgumentParser(); s=p.add_subparsers(dest='cmd',required=True); a=s.add_parser('prepare'); a.add_argument('cases',type=pathlib.Path); a.add_argument('out',type=pathlib.Path); a=s.add_parser('score'); a.add_argument('run',type=pathlib.Path); a.add_argument('labels',type=pathlib.Path); a.add_argument('ratings',type=pathlib.Path); a=p.parse_args()
    if a.cmd=='prepare': prepare(a.cases,a.out)
    else: print(json.dumps(score(a.run,a.labels,a.ratings),indent=2))
