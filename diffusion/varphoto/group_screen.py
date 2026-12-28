"""Evaluate grounded proposal quality against the entire aligned training pool.
This is a training selection stage, not an estimate of independent performance.
"""
from rank import *
import shutil
sys.path.insert(0,str(ROOT.parent/'varprism'))
import petscore as ps
def review(model,target,per=96,minimum=31.0,limit=.57):
    d=PH/'lumen'/model;out=PH/'lumen'/target
    assert out.parent==d.parent and d!=out
    out.mkdir(exist_ok=True)
    rec=read(d/'run.json');bank=read(d/'bank.json')
    assert set(bank['labels'])=={'cat','dog'}
    for name in ['TF-FLOWERS-CREDITS.txt','COMMONS-CREDITS.txt','LICENSE-Metadata.txt']:shutil.copyfile(d/name,out/name)
    root,cal,data,records=ps.loadcal('study-v1')
    q=Quality();selected={};summary={}
    panels=[];display=[];grids=[]
    for k in bank['labels']:
        path=d/(k+'.npz')
        assert sha(path.read_bytes())==bank['sha'][k]
        with np.load(path) as inp:
            props,_,pix=rank(rec,k,inp,q,count=per)
            checks=[dict(category=k,query=i,seed=r['seed']) for i,r in enumerate(props)]
            cache=out/(k+'-matches.json')
            if cache.is_file():
                hits=read(cache)
                assert [r['seed'] for r in hits]==[r['seed'] for r in props]
                assert all(r['hash']==sha(x) for r,x in zip(hits,pix))
                checks=hits
            else:
                ps.lookup(data,records,pix,checks)
                put(cache,checks)
            # Exclude obvious and borderline training resemblance. Prevent a
            # series from dominating due to repeated members of one subject.
            use=[];seen=set();ids=set()
            for i,r in enumerate(checks):
                slot=r['registered']['slot']
                group=records[slot]['group']
                if (r['registered']['score']>limit or r['rgb']['rmse']<minimum or
                    slot in ids or (group in seen and r['registered']['score']>.47)):continue
                if use:
                    a=inp['z'][props[i]['index']]
                    b=inp['z'][[props[j]['index'] for j in use]]
                    if (b@a).max()>.956:continue
                use.append(i)
                seen.add(group);ids.add(slot)
                if len(use)==32:break
            assert len(use)==32,(k,len(use))
            selected[k]=[props[j] for j in use]
            data0=inp['s'][[p['index'] for p in selected[k]]]
            summary[k]=dict(nExamined=per,kept=len(use),ranks=use,groups=len(seen),maxScore=max(checks[j]['registered']['score'] for j in use),
                minRMSE=min(checks[j]['rgb']['rmse'] for j in use),recognized=int((data0.argmax(1)==list(rec['words']).index(k)).sum()))
            print(k,summary[k],flush=True)
            for j in range(0,32,8):
                panels.append((k,j,pix[use[j:j+8]]))
                match=[];raw=[]
                for b in use[j:j+8]:
                    rr=checks[b]['registered'];before=data[rr['slot']]
                    match.append(before[:,::-1] if rr['flip'] else before)
                    u=checks[b]['rgb'];bb=data[u['slot']]
                    raw.append(bb[:,::-1] if u['flip'] else bb)
                display.extend([(k,j,pix[use[j:j+8]]),('structure',j,match),('rgb',j,raw)])
            grids.append(pix[use])
    np.save(out/'proposals.npy',np.stack(grids))
    contact(panels,out/'picks.png');contact(display,out/'inspect.png')
    put(out/'selection.json',dict(decisions=selected,reports=summary,source=rec['config']['model'],teacher=rec['hash'],steps=rec['config']['steps'],
        bank=bank,parent=model,selector=sha(Path(__file__).read_bytes()),n=32,per=per,minRMSE=minimum,maxRegistered=limit))
if __name__=='__main__':review(sys.argv[1],sys.argv[2])
