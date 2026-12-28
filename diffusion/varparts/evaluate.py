"""Read validation rows only after verifying all frozen training and prediction hashes."""
from forecast import ROOT,OUT,hash_file,query
from pathlib import Path
import os,sys,json
import numpy as np
from PIL import Image

def score(a,b,m):
    known=a<16;pred=b<16
    exact=a==b
    def frac(mask):return float(exact[mask].mean())
    return dict(n=len(a),ink=frac(known),maskIoU=float((known&pred).sum()/(known|pred).sum()),
        character=frac(m==1),tool=frac(m==2),all=float(exact.mean()),missed=float((known&~pred).sum()/known.sum()),
        excess=float((~known&pred).sum()/known.sum()))

def retained(a,b,c,m,thresholds):
    tests={}
    for t in thresholds:
        use=(c>=t)
        def metrics(mask):
            covered=use&mask
            return dict(coverage=float(covered.sum()/max(1,mask.sum())),
                        precision=float(np.mean(a[covered]==b[covered])) if covered.any() else None)
        tests[str(t)]={'ink':metrics(a<16),'background':metrics(a==16),'tool':metrics(m==2),
            'predictedInk':metrics(b<16),'character':metrics(m==1)}
    return tests

def main():
    lock=json.loads((OUT/'lock.json').read_bytes())
    for k,digest in lock['hashes'].items():assert hash_file(ROOT/k)==digest,k
    saved={query(row):i for i,row in enumerate(json.loads((OUT/'inputs.json').read_bytes()))}
    assert len(saved)==lock['examples']
    load=lambda k:np.load(OUT/(k+'.npy'),mmap_mode='r',allow_pickle=False)
    idx,base,pct=map(load,['pred','fixed','confidence'])
    sys.path.insert(0,str(ROOT.parent))
    import wondercast as w
    d=w.load()
    rows=[r for r in d.rows if r['split']=='test_action' and r['facing']=='left' and r['gesture']<7]
    assert len(rows)==448
    seq=[saved[query(r)] for r in rows]
    ref=d.idx[[r['id'] for r in rows]]
    masks=d.masks[[r['id'] for r in rows]]
    pred,fixed,confidence=idx[seq],base[seq],pct[seq]
    folder=ROOT/'report'
    folder.mkdir(exist_ok=True)
    neural=folder/'neural.json'
    if not neural.exists():
        path=ROOT.parent/'latent/detail/vardata/verbs/transfer.json'
        neural.write_bytes(path.read_bytes())
    baseline=json.loads(neural.read_bytes())
    pairs={};sheets=[];panels=[];showcase=[];preview=[]
    pal=np.vstack([w.PALETTE,[247,226,187]]).astype('u1')
    for pair in dict.fromkeys((r['actor'],r['action']) for r in rows):
        key='/'.join(pair)
        ii=[i for i,r in enumerate(rows) if (r['actor'],r['action'])==pair]
        assert len(ii)==56
        n=baseline[key]
        e=score(ref[ii],pred[ii],masks[ii]);g=score(ref[ii],fixed[ii],masks[ii])
        kept=retained(ref[ii],pred[ii],confidence[ii],masks[ii],[.95])
        pairs[key]=dict(selector=e,fixed=g,reference=n,retained=kept)
        print(key,'neural, fixed, fitted, IoU, gear, character',*(round(q,4) for q in (n['ink'],g['ink'],e['ink'],e['maskIoU'],e['tool'],e['character'])))
        samples=[ii[i] for i in (0,14,39)]
        sheets.append(np.hstack([z for i in samples for z in [ref[i],pred[i]]]))
        showcase.append(np.hstack([pred[i] for i in samples]))
        first=ii[0]
        preview.append(dict(pair=key,row_ids=[rows[i]['id'] for i in samples]))
        disagreement=np.where(pred[first]!=ref[first],5,16)
        confidence_map=np.where((confidence[first]<.95)&(pred[first]<16),7,16)
        panels.append(np.hstack([ref[first],fixed[first],pred[first],disagreement,confidence_map]))
    def save(name,sheet):
        Image.fromarray(pal[np.vstack(sheet)]).save(folder/(name+'.png'))
    save('transfer',sheets);save('probes',panels);save('generated',showcase)
    summary=dict(selector=score(ref,pred,masks),fixed=score(ref,fixed,masks),
        meanByGroup={m:{k:float(np.mean([v[m][k] for v in pairs.values()])) for k in ['ink','maskIoU','tool','character']} for m in ('reference','fixed','selector')},
        controls=dict(held=len(rows),sourceDigest=lock['sourceIdx'],predictions=lock['hashes']['predictions/pred.npy'],
            referenceDigest=hash_file(neural),thresholds=lock['coverageThresholds']),
        retained=retained(ref,pred,confidence,masks,lock['coverageThresholds']),groups=pairs,panels=preview)
    (folder/'metrics.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf8')
    print('Macro',summary['meanByGroup'])
    print('Aggregate',summary['selector'])
    print('Retained ink',[(k,round(v['ink']['coverage'],4),v['ink']['precision']) for k,v in summary['retained'].items()])
if __name__=='__main__':main()
