"""Exhaustive object substitutions within each frozen actor, verb and seed block."""
from itertools import combinations
import numpy as np
from score import *
def fixed(k,z):
    r=z['route']
    if not r:return None
    if k=='ultra':
        return tuple(r[key] for key in ('seed','scene','light','layout','framing'))+(r['objects'][0],tuple(r['objects'][2:]),tuple(r['colors']))
    stamp=r.get('stamp')
    return tuple(r['rows'])+(r['subject'],r['action'],r.get('relation'),r.get('secondaryTone'),stamp[0] if stamp else None)
def analyze(folder):
    out=(HERE/folder).resolve()
    assert out.parent==HERE
    checks,rows,pix=load(out)
    assert not checks['focus']
    allRows=[];report={}
    for k in ENGINES:
        for seed in suite['seeds']:
            for actor in suite['actors']:
                for verb in suite['actions']:
                    entries=[q for q in matrix() if q['actor']==actor and q['verb']==verb]
                    for a,b in combinations(entries,2):
                        ka=(a['text'],seed,k);kb=(b['text'],seed,k)
                        x,y=pix[ka],pix[kb]
                        q,w=rows[ka],rows[kb]
                        p1=role(k,q,a);p2=role(k,w,b)
                        changed=change(x,y)
                        local=fixed(k,q) is not None and fixed(k,q)==fixed(k,w)
                        both=bool(p1['triple'] and p2['triple'])
                        size='' if x is None or y is None else round(changed/(x.shape[0]*x.shape[1]),8)
                        allRows.append(dict(engine=k,seed=seed,actor=actor,verb=verb,left=a['object'],right=b['object'],
                             changedCells=changed,fraction=size,bounds=bbox(x,y),fixed=int(local),bothMatch=int(both),fixedAndChanged=int(local and changed>0),
                             verified=int(local and changed>0 and both)))
        sub=[r for r in allRows if r['engine']==k]
        def summarize(rs):
            supported=[r for r in rs if r['changedCells']>=0]
            same=[r for r in supported if r['fixed']]
            passed=[r for r in same if r['verified']]
            return dict(total=len(rs),available=len(supported),changed=sum(r['changedCells']>0 for r in supported),
                fixed=len(same),fixedAndChanged=sum(r['fixedAndChanged'] for r in same),bothMatch=sum(r['bothMatch'] for r in supported),
                verified=len(passed),verifiedMedianChangedFraction=round(float(np.median([r['fraction'] for r in passed])),6) if passed else None)
        report[k]={'all':summarize(sub),**{v:summarize([r for r in sub if r['verb']==v]) for v in suite['actions']}}
        print(k,report[k]['all'],report[k]['eating'])
    save(out/'pairs.json',report)
    table(out/'pairs.csv',allRows)
if __name__=='__main__':analyze(sys.argv[1] if len(sys.argv)>1 else 'trial-varstudent')
