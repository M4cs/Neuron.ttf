"""Independent reflected-border sensitivity pass for the training augmentation family."""
from petscore import *

def plus(data,rows,queries,probes):
    vectors=geomdesc(data);n=len(rows)
    group=np.array([r['group']for r in rows]*2)
    mask=np.array([r['usable']for r in rows]*2)
    def ref(i):return data[i%n,:,::-1]if i>=n else data[i]
    for q,item in zip(queries,probes):
        sim=views(q)@vectors.T;index=sim.argmax(0);scores=sim.max(0)
        allowed=group!=item.get('exclude','')
        rank=np.argsort(-scores,kind='stable')
        candidates=np.r_[rank[allowed[rank]&mask[rank]][:6],rank[allowed[rank]&~mask[rank]][:2]]
        src=np.stack([ref(k)for k in candidates])
        m=align(src,q,BANK[index[candidates]])
        xy=m@grid(1)
        cost=np.linalg.svd(m[:,:,:2],compute_uv=False)
        support=((abs(xy[:,0])<=CX)&(abs(xy[:,1])<=CY)).mean(1)
        good=(support>=.55)&(np.linalg.det(m[:,:,:2])*support>=.50)&(cost[:,0]/cost[:,1]<=1.35)&(cost[:,1]>=.6)&(cost[:,0]<=1.45)
        fixed=np.stack([resample(x.astype('f4'),u)[0].reshape(64,96,3)for x,u in zip(src,xy)])
        new=measure(fixed,q,np.repeat(BANK[:1],len(m),axis=0))
        for j,(r,x)in enumerate(zip(new,fixed)):
            if .58<r['score']<.985:
                new[j]=local_correction(x,q,r)
        for j,c in enumerate(candidates):
            if not good[j]:continue
            r=new[j]
            trial=dict(score=r['score'],slot=int(c%n),flip=bool(c>=n),rmse=r['colorRMSE'],support=float(support[j]),matrix=m[j].tolist())
            v='usable'if mask[c]else'other'
            if trial['score']>item.get(v,dict(score=-2))['score']:item[v]=trial
        best=max([item.get(k,dict(score=-2))for k in ['usable','other']],key=lambda u:u['score'])
        item.update(best)
        item['hash']=sha(q)
        if 'reference'in item and best['score']>-2:item['matchedGroup']=rows[best['slot']]['group']==rows[item['reference']]['group']
    return probes

def statsplus(r,thr,review):
    y=[x['score']for x in r]
    valid=[x for x in y if x>-2]
    return dict(n=len(r),registered=len(valid),scores=dist(valid),flags=sum(x>=thr for x in valid),review=sum(x>=review for x in valid),recovered=sum(x.get('matchedGroup',False)and x['score']>=thr for x in r))

def runplus(run,tag=None):
    root,cal,data,rows=loadcal(run)
    d=root/label(tag)if tag else root
    dst=d/'reflected.json'
    if dst.exists():raise FileExistsError(dst)
    begin=time.monotonic()
    thr=cal['threshold'];review=max(.67,cal['tuneNegative']['max']+.03)
    if tag:
        primary=read(d/'summary.json')
        y=np.load(ROOT/primary['source'],allow_pickle=False)
        assert sha(y)==primary['pixels']
        x=y.reshape(-1,64,96,3)
        meta=[dict(query=j,kind='generated',category=CLASSES[int(j>=len(x)//2)])for j in range(len(x))]
        reference=items(d/'neighbors.jsonl')
    else:
        old=items(root/'probes.jsonl')
        exclude={rows[r['reference']]['group']for r in old}
        seen=set(exclude);q=[];meta=[]
        for j,row in enumerate(rows):
            if not row['usable']or row['group']in seen:continue
            seen.add(row['group'])
            for kind in ['fresh','softened','excluded']:
                a=augment(data[j],j+{'fresh':131220,'softened':287011,'excluded':911847}[kind])
                if kind=='softened':a=np.rint(gaussian_filter(a.astype('f4'),(.85,.85,0))).clip(0,255).astype('u1')
                x=dict(query=len(q),kind=kind,category=row['category'],reference=j)
                if kind=='excluded':x['exclude']=row['group']
                q.append(a);meta.append(x)
        x=np.stack(q)
        assert not {rows[r['reference']]['group']for r in meta}&exclude
    out=plus(data,rows,x,meta)
    if tag:assert all(u['hash']==v['hash']for u,v in zip(out,reference))
    for r in out:
        if r.get('exclude')and r['score']>-2:assert not r['matchedGroup']
    save(d/'reflected.jsonl',out)
    result=dict(method=digest(HERE/'petplus.py'),primary=digest(root/'calibration.json'),records=digest(d/'reflected.jsonl'),threshold=thr,review=review,
        measured={k:statsplus([r for r in out if r['kind']==k],thr,review)for k in sorted({r['kind']for r in out})},
        time=time.monotonic()-begin)
    put(dst,result)
    print(tag or 'controls',result['measured'],round(result['time'],1),'s',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('run',type=label);p.add_argument('tags',type=label,nargs='*')
    args=p.parse_args()
    for tag in args.tags or [None]:runplus(args.run,tag)
