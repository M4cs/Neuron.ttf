"""Additional diagnostics on already sealed forecasts, without refitting."""
from evaluate import ROOT,OUT,hash_file,query,json,sys,np,Image
from dataclasses import replace
from collections import defaultdict

def diagnose():
    lock=json.loads((OUT/'lock.json').read_bytes())
    for k,h in lock['hashes'].items():assert hash_file(ROOT/k)==h
    inputs=[query(q) for q in json.loads((OUT/'inputs.json').read_bytes())]
    mapping={q:i for i,q in enumerate(inputs)}
    pred=np.load(OUT/'pred.npy',mmap_mode='r',allow_pickle=False)
    confidence=np.load(OUT/'confidence.npy',mmap_mode='r',allow_pickle=False)
    sys.path.insert(0,str(ROOT.parent))
    import wondercast as w
    d=w.load()
    rows=[r for r in d.rows if r['split']=='test_action' and r['facing']=='left' and r['gesture']<7]
    assert len(rows)==448
    parts=defaultdict(lambda:defaultdict(lambda:np.zeros(4,dtype=np.int64)))
    changed=[];leaks=[];examples=[]
    statuses=[]
    for r in rows:
        i=r['id'];q=query(r);j=mapping[q]
        truth,p,seg=d.idx[i],pred[j],d.parts[i]
        error=p!=truth
        use=confidence[j]>=.95
        tag=r['actor']+'/'+r['action']
        for name,key in w.PARTS.items():
            if not key:continue
            present=seg==key
            if not present.any():continue
            v=np.asarray([present.sum(),(present&error).sum(),(present&use).sum(),(present&use&error).sum()])
            parts[tag][name]+=v;parts['all'][name]+=v
        pos=truth<16
        global_features={'ink':float((~error&pos).sum()/pos.sum()),'pixelCount':int(pos.sum())}
        statuses.append(dict(row=i,**global_features))
        if r['action']=='painting':
            other=replace(q,canvas='wizard' if q.canvas=='landscape' else 'landscape')
            alt=pred[mapping[other]]
            diff=(alt!=p)
            locations=(seg==w.PARTS['canvas'])|(seg==w.PARTS['paint'])
            changed.append(int(diff.sum()));leaks.append(int((diff&~locations).sum()))
    pairs={}
    for key,summary in parts.items():
        results={}
        for name,(n,e,k,worst) in sorted(summary.items(),key=lambda kv:-kv[1][1]):
            results[name]=dict(n=int(n),errors=int(e),accuracy=float(1-e/n),
                kept=float(k/n),keptAccuracy=float(1-worst/k) if k else None)
        pairs[key]=results
    worst=sorted(statuses,key=lambda v:v['ink'])[:8]
    sheet=[]
    for status in worst:
        row=d.rows[status['row']]
        i=mapping[query(row)]
        sheet.append(np.hstack((d.idx[row['id']],pred[i],np.where(d.idx[row['id']]==pred[i],16,5))))
    palette=np.vstack([w.PALETTE,[247,226,187]]).astype('u1')
    Image.fromarray(palette[np.vstack(sheet)]).save(ROOT/'report/worst.png')
    audit=dict(parts=pairs,worst=worst,matchedChanges=dict(n=len(changed),min=min(changed),max=max(changed),
        mean=float(np.mean(changed)),offCanvasChanges=sum(leaks),offCanvasCases=sum(v>0 for v in leaks)))
    (ROOT/'report/local.json').write_text(json.dumps(audit,indent=2)+'\n',encoding='utf-8')
    print('Matched counterfactual',audit['matchedChanges'])
    print('Worst',worst[:2])
    for key,values in pairs.items():
        print(key,[(k,r['errors'],round(r['accuracy'],3)) for k,r in tuple(values.items())[:4]])
if __name__=='__main__':diagnose()
