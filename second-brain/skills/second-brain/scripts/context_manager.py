"""Optional local bounded retrieval/checkpoint helpers. No model calls or network.
Mechanical guards only; lexical relevance and file integrity do not validate judgment.
"""
import argparse
import hashlib
import json
import re
import tempfile
import os
from pathlib import Path

REF = Path(__file__).resolve().parent.parent / 'references'
INDEX = json.loads((REF / 'core/active-index.json').read_text())
LIMIT = INDEX['budgets_utf8_bytes']['experience_packet']
STOP = set('the a an and or to of for in on is it this that with be are as from by was how what i we you'.split())

def encoded(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')

def sha(path):
    with Path(path).open('rb') as f:
        h = hashlib.sha256()
        for block in iter(lambda: f.read(65536), b''):
            h.update(block)
    return h.hexdigest()

def words(x):
    return set(re.findall(r'[a-z0-9]+', str(x).lower())) - STOP

def rows(paths):
    for path in paths:
        with Path(path).open(encoding='utf-8') as f:
            for n, line in enumerate(f, 1):
                if not line.strip():
                    continue
                obj = json.loads(line)
                if not isinstance(obj, dict):
                    raise ValueError(f'Invalid record {path}:{n}')
                ident = obj.get('id') or obj.get('event_id')
                if not ident:
                    raise ValueError(f'Missing ID {path}:{n}')
                yield str(ident), obj

def eligible(obj):
    return (obj.get('status') not in {'held_out','hidden_test','synthetic','test_only'}
            and obj.get('kind') not in {'benchmark_label','synthetic'}
            and obj.get('partition') not in {'test','validation','held_out'})

def retrieve(paths, query, domain, required=(), k=6, budget=LIMIT, groups=None, cross_domain=None):
    """Scan local archives, return bounded exact records with mandatory qualifiers.
    Scanning cost grows with archive size; model context does not. Fail closed on
    required-record conflicts/overflow, never truncate an evidence record.
    """
    if k < 1 or budget < 100:
        raise ValueError('Invalid budget or k')
    groups = INDEX['qualifier_groups'] if groups is None else groups
    cross_domain = set(INDEX['cross_domain_seed'] if cross_domain is None else cross_domain)
    q = words(query)
    explicit = set(required)
    def expand(ids):
        result = set(ids)
        changed = True
        while changed:
            old = len(result)
            for group in groups:
                if result.intersection(group): result.update(group)
            for ident in tuple(result): result.update(links.get(ident, []))
            changed = len(result) != old
        return result
    # Store per-record qualifier pointers outside the model packet. No growing active index.
    top = []
    seen = {}
    links = {}
    for ident, obj in rows(paths):
        if not eligible(obj): continue
        refs = obj.get("qualifier_ids", [])
        if not isinstance(refs, list) or not all(isinstance(v, str) and v for v in refs):
            raise ValueError(f"Invalid qualifier_ids on {ident}")
        if refs: links[ident] = refs
    mandatory = expand(explicit)
    for ident, obj in rows(paths):
        digest = hashlib.sha256(encoded(obj)).digest()
        if ident in seen:
            if seen[ident] != digest:
                raise ValueError(f'Conflicting record ID: {ident}')
            continue
        seen[ident] = digest
        # Exclude benchmark labels and synthetic examples regardless of relevance.
        if not eligible(obj):
            continue
        same = domain in str(obj.get('domain','')).split()
        shared = obj.get('scope') == 'cross_domain_validated' or ident in cross_domain or obj.get('domain') == 'generic'
        if not (same or shared or ident in mandatory):
            continue
        score = len(q & words(' '.join(str(obj.get(f,'')) for f in ('title','scenario','candidate_principle','limitations','direct_quote','observed_fact','interpretation','tags','summary'))))
        if score or ident in mandatory:
            top.append((score + (3 if same else 0), ident))
            top.sort(key=lambda x:(-x[0],x[1]))
            del top[k:]
    ranked = [ident for _,ident in top]
    selected_ids = expand(mandatory.union(ranked))
    # Resolve exact rows; no summaries of summaries.
    selected = {}
    for ident, obj in rows(paths):
        if ident in selected_ids and eligible(obj):
            selected[ident] = obj
    missing = mandatory - selected.keys()
    if missing: raise ValueError(f'Missing required evidence: {sorted(missing)}')
    output = [selected[i] for i in sorted(mandatory)]
    if len(encoded(output)) > budget: raise ValueError('Required evidence exceeds budget; split/review, do not truncate')
    used = set(mandatory)
    skipped = []
    for ident in ranked:
        if ident in used: continue
        linked = expand({ident}) - used
        if linked - selected.keys():
            skipped.append(ident); continue
        candidate = output + [selected[i] for i in sorted(linked)]
        if len(encoded(candidate)) <= budget:
            output = candidate; used.update(linked)
        else: skipped.append(ident)
    return {'records':output,'record_ids':sorted(used),'payload_bytes':len(encoded(output)), 'budget_bytes':budget,'skipped_ranked_ids':skipped,'scanned_unique':len(seen)}

def checkpoint(path, state, artifacts):
    required = {'run_id','release_id','domain','objective','next_action','constraints','unresolved','evidence_ids'}
    if not required <= state.keys(): raise ValueError('Missing checkpoint fields: '+str(sorted(required-state.keys())))
    body = {'state':state,'artifacts':{str(Path(p).resolve()):sha(p) for p in artifacts}}
    if len(encoded(body)) > INDEX['budgets_utf8_bytes']['checkpoint_metadata']:
        raise ValueError('Checkpoint metadata exceeds budget; externalize detailed artifacts')
    envelope = {'body':body,'digest':hashlib.sha256(encoded(body)).hexdigest()}
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd,'wb') as f:
            f.write(encoded(envelope)); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
    return envelope

def resume(path, release_id):
    x=json.loads(Path(path).read_text()); body=x['body']
    if hashlib.sha256(encoded(body)).hexdigest()!=x['digest']: raise ValueError('Checkpoint integrity mismatch')
    if body['state']['release_id']!=release_id: raise ValueError('Release changed: reconcile before resume')
    for p,h in body['artifacts'].items():
        if not Path(p).is_file() or sha(p)!=h: raise ValueError(f'Artifact missing or changed: {p}')
    return body

def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='cmd',required=True)
    r=sub.add_parser('retrieve'); r.add_argument('--domain',required=True); r.add_argument('--query',required=True); r.add_argument('--source',action='append',default=[]); r.add_argument('--required',action='append',default=[]); r.add_argument('--budget',type=int,default=LIMIT); r.add_argument('--k',type=int,default=6)
    c=sub.add_parser('checkpoint'); c.add_argument('--output',required=True); c.add_argument('--state',required=True); c.add_argument('--artifact',action='append',default=[])
    u=sub.add_parser('resume'); u.add_argument('--checkpoint',required=True); u.add_argument('--release',required=True)
    a=p.parse_args()
    if a.cmd=='checkpoint':
        print(encoded(checkpoint(a.output,json.loads(Path(a.state).read_text()),a.artifact)).decode('utf-8')); return
    if a.cmd=='resume':
        print(encoded(resume(a.checkpoint,a.release)).decode('utf-8')); return
    paths=[REF/'v1/data/evidence.jsonl',REF/'core/experience-ledger.jsonl']
    registry=json.loads((REF/'core/domain-registry.json').read_text())
    spec=next((d for d in registry['domains'] if d['id']==a.domain),None)
    if spec:
        paths.append(REF/'domains'/a.domain/'experiences.jsonl')
    paths.extend(map(Path,a.source))
    required=list(a.required)+(spec.get('required_evidence',[]) if spec else [])
    result=retrieve(paths,a.query,a.domain,required,a.k,a.budget)
    print(encoded(result).decode("utf-8"))
if __name__=='__main__':main()
