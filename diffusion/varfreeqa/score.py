"""Score already decoded semantic labels. No parsing, inference or pixel scoring."""
import json,sys,hashlib
from collections import Counter
from pathlib import Path
from check import HERE,CANON,read,check,encode

GOLD=read('held.json')
ALLOWED=read('acceptable.json')
assert json.loads(encode(check(GOLD,read('calibration.json'),ALLOWED)))==read('freeze.json')
LABELS={name:prompt for prompt,(_,name) in CANON.items()}
LABELS.update({p:p for p in CANON})
def validate(raw):
    if not isinstance(raw,list) or len(raw)!=len(GOLD):raise ValueError('Provide 200 held predictions as an array')
    required={'text','subjects','verb','place','abstain'}
    def tag(v):return isinstance(v,str) and bool(v.strip())
    norm=[]
    for i,(g,r) in enumerate(zip(GOLD,raw)):
        if not isinstance(r,dict) or required-set(r):raise ValueError(f'Missing prediction fields at row {i}')
        if r['text']!=g['text']:raise ValueError(f'Raw text or order mismatch at row {i}')
        if not isinstance(r['subjects'],list) or not all(tag(k) for k in r['subjects']):raise ValueError(f'Invalid subjects at row {i}')
        if not all(r[k] is None or tag(r[k]) for k in ('verb','place')):raise ValueError(f'Invalid verb or place at row {i}')
        if type(r['abstain'])!=bool:raise ValueError(f'Invalid abstention at row {i}')
        norm.append(dict(subjects=[],verb=None,place=None,abstain=True) if r['abstain'] else
             dict(subjects=[LABELS.get(w,w) for w in r['subjects']],verb=r['verb'],place=r['place'],abstain=False))
    return norm

def mark(want,got,allow):
    if not want:return '-'
    if not got:return 'missing'
    if want==got:return 'exact'
    return 'approx' if got in allow else 'wrong'
def allmark(marks):
    wanted=[x for x in marks if x!='-']
    if not wanted:return '-'
    return next(m for m in ('wrong','missing','approx','exact') if m in wanted)
def rate(n,total):return n/total if total else None
def stats(values):
    c=Counter(x for x in values if x!='-')
    den=sum(c.values());ok=c['exact']+c['approx']
    return dict(n=den,exact=c['exact'],approx_only=c['approx'],exact_or_approx=ok,wrong=c['wrong'],missing=c['missing'],
                exact_rate=rate(c['exact'],den),relaxed_rate=rate(ok,den))
def assess(i,g,p):
    expected=g['subjects'];given=p['subjects']
    a=ALLOWED.get(str(i),{})
    def match(j,t):return mark(expected[j],t,a.get('subjects',{}).get(str(j),[]))
    subjects=[match(j,given[j] if j<len(given) else None) for j in range(len(expected))]
    # A single detected item cannot fill two equal reference slots.
    options=[[k for k,t in enumerate(given) if match(j,t) in ('exact','approx')] for j in range(len(expected))]
    anywhere=any(options);samebag=not (set(expected)-set(given)) and not (Counter(expected)-Counter(given))
    closebag=all(options) and (len(expected)<2 or len(set(options[0]+options[1]))>=2)
    unordered='-' if not expected else 'exact' if samebag else 'approx' if closebag else 'missing' if len(given)<len(expected) else 'wrong'
    s1,s2=(subjects+['-','-'])[:2]
    v,w=[mark(g[f],p[f],a.get(f,[])) for f in ('verb','place')]
    main=allmark(subjects+[v,w])
    any_exact=bool(set(expected).intersection(given)) or 'exact' in (v,w)
    useful='exact' if any_exact else 'approx' if anywhere or 'approx' in (v,w) else 'missing' if p['abstain'] else 'wrong'
    extras=(len(given)>len(expected) or any(not g[f] and p[f] for f in ('verb','place')))
    return dict(first=s1,second=s2,subjects_ordered=allmark(subjects),subjects_unordered=unordered,verb=v,place=w,
       all_requested=main,whole_frame='wrong' if extras else main,any_useful=useful,extras=extras,abstain=p['abstain'])

def score(raw):
    preds=validate(raw)
    pos={i:assess(i,g,preds[i]) for i,g in enumerate(GOLD) if not g['negative']}
    neg=[i for i,g in enumerate(GOLD) if g['negative']]
    def aggregate(entries):
        rows=list(entries)
        result={key:stats(t[key] for t in rows) for key in
          ('first','second','subjects_ordered','subjects_unordered','verb','place','all_requested','whole_frame','any_useful')}
        result['subject_slots']=stats(t[k] for t in rows for k in ['first','second'])
        result['positive_n']=len(rows)
        for key in ['extras','abstain']:result[key]=sum(t[key] for t in rows)
        result['partial_only']=sum(t['any_useful'] in ('exact','approx') and t['all_requested'] not in ('exact','approx') for t in rows)
        return result
    pairs=read('freeze.json')['pairedRows']
    changes={f:sum(preds[i][f]!=preds[j][f] for i,j in pairs) for f in ['subjects','verb','place','abstain']}
    pairlog=[]
    for i,j in pairs:
        key='all_requested'
        pairlog.append(dict(rows=[i,j],changed=[f for f in changes if preds[i][f]!=preds[j][f]],scores=[pos[i][key],pos[j][key]]))
    pairscores=dict(n=len(pairs),changed_fields=changes,semantic_changes=sum(bool(p['changed']) for p in pairlog),
        both_abstain=sum(preds[i]['abstain'] and preds[j]['abstain'] for i,j in pairs),pairs=pairlog)
    for tier,accepted in [('exact',{'exact'}),('relaxed',{'exact','approx'})]:
        counts=Counter(('both' if a in accepted and b in accepted else 'first_only' if a in accepted else 'second_only' if b in accepted else 'neither') for a,b in (p['scores'] for p in pairlog))
        pairscores[tier]={k:counts[k] for k in ['both','first_only','second_only','neither']}
    false=[i for i in neg if not preds[i]['abstain']]
    control=dict(n=len(neg),abstain=len(neg)-len(false),false_positive=len(false),false_positive_rate=rate(len(false),len(neg)),false_positive_rows=false,
       nonempty_rows=[i for i in false if any(preds[i][k] for k in ['subjects','verb','place'])])
    kinds=sorted({g['type'] for g in GOLD if not g['negative']})
    for k,v in pos.items():v['index']=k
    by_type={kind:aggregate(v for i,v in pos.items() if GOLD[i]['type']==kind) for kind in kinds}
    return dict(suite=read('freeze.json')['sha256']['held.json'],overall=aggregate(pos.values()),pairs=pairscores,negative=control,
       masked_nonempty_rows=[i for i,r in enumerate(raw) if r['abstain'] and any(r[k] for k in ['subjects','verb','place'])],
       by_type=by_type,positive_rows=list(pos.values()))

if __name__=='__main__':
    if len(sys.argv)!=3:raise SystemExit('Usage: python score.py predictions.json results.json')
    src,dst=map(Path,sys.argv[1:])
    if src.resolve()==dst.resolve():raise ValueError('Input and result paths must differ')
    blob=src.read_bytes()
    result=score(json.loads(blob.decode('utf-8-sig')))
    result['input_sha256']=hashlib.sha256(blob).hexdigest()
    result['scorer_sha256']=hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n',b'\n')).hexdigest()
    dst.parent.mkdir(parents=True,exist_ok=True)
    dst.write_bytes(encode(result))
    print(json.dumps({'overall':result['overall'],'pairs':{k:v for k,v in result['pairs'].items() if k!='pairs'},'negative':result['negative']},indent=1))
