"""Freeze image-level calibration from TRAIN groups, leave Solis pixels aside."""
from patchmatch import *
from scipy.ndimage import zoom
POS=('copy32','mirror32','color32','soft32','larger48','resized32','blend32')
def indices(rows):
    groups=sorted({r['group']for r in rows},key=lambda g:sha(('patches/v1/'+g).encode()))
    by={g:min([r for r in rows if r['group']==g],key=lambda d:d['aligned'])['fit']for g in groups}
    assert len(by)==145
    tune=groups[:32];ev=groups[32:]
    donors={cat:[by[g]for g in ev if rows[by[g]]['category']==cat]for cat in CLASSES}
    assert all(len(a)>=26 for a in donors.values())
    return [by[g]for g in tune],[by[g]for g in ev],donors
def patchtest(x,src,kind,info,palette,tree):
    n=48 if kind=='larger48'else 32
    sn=info['sample']if kind=='resized32'else n
    flip=(kind in ['mirror32','soft32','larger48'])or(kind not in ['copy32']and info['flip'])
    source=src[:,::-1]if flip else src
    coord=lambda a,v:int(np.floor(a*(v+1)))
    sy,sx,ty,tx=info['position']
    sy,sx=coord(sy,64-sn),coord(sx,96-sn)
    ty,tx=coord(ty,64-n),coord(tx,96-n)
    crop=box(source,sy,sx,sn).astype('f4')
    q=x.copy()
    rgb=box(q,ty,tx,n)
    if kind=='color32':
        crop=crop*np.array([1.14,.82,.93])+np.array([-6,23,13])
    if kind=='soft32':
        crop=gaussian_filter(crop,(.78,.78,0))
        noise=np.random.default_rng(info['noise']).normal(0,2.5,crop.shape)
        crop=palette[tree.query((crop*.92+11+noise).reshape(-1,3),workers=1)[1]].reshape(32,32,3)
    if kind=='resized32':
        crop=zoom(crop,(32/sn,32/sn,1),order=1,prefilter=False)
    if kind=='blend32':crop=.65*crop+.35*rgb
    rgb[:]=np.rint(crop).clip(0,255).astype('u1')
    return q,dict(flip=flip,sx=sx,sy=sy,x=tx,y=ty,sample=sn,size=n)
def controls(data,rows):
    tune,ev,donors=indices(rows)
    _,_,palette=loadcode()
    tree=cKDTree(palette)
    rng=np.random.default_rng(702814)
    for fold,ids in [('tune',tune),('eval',ev)]:
        for i in ids:
            yield data[i],dict(fold=fold,kind='excluded',category=rows[i]['category'],base=i,exclude=rows[i]['group'])
    for cat in CLASSES:
        group=donors[cat]
        for k,donor in enumerate(group[:24]):
            base=group[(k+24)%len(group)]
            assert rows[base]['group']!=rows[donor]['group']
            item=dict(fold='eval',category=cat,base=base,donor=donor,exclude=rows[base]['group'])
            info=dict(position=rng.random(4).tolist(),sample=28 if k%2 else 36,flip=bool((k//2)%2),noise=int(rng.integers(2**28)))
            for kind in POS:
                q,position=patchtest(data[base],data[donor],kind,info,palette,tree)
                yield q,dict(item,kind=kind,truth=position)
            if k<8:
                flat=np.rint(gaussian_filter(data[donor].astype('f4'),(5,5,0))).astype('u1')
                yield flat,dict(fold='eval',category=cat,base=donor,exclude=rows[donor]['group'],kind='bland')
def recovered(r,thr):
    m=r['rich'];p=r['truth']
    if not m or m['score']<thr or m['fit']!=r['donor']or m['flip']!=p['flip']:return False
    # At least 75% of the claimed query square should belong to the insert.
    ox=max(0,min(m['x']+32,p['x']+p['size'])-max(m['x'],p['x']))
    oy=max(0,min(m['y']+32,p['y']+p['size'])-max(m['y'],p['y']))
    within=ox*oy>=.75*32*32
    scale=p['sample']/p['size']
    dx=abs(m['sx']+15.5-(p['sx']+(m['x']-p['x']+15.5)*scale))
    dy=abs(m['sy']+15.5-(p['sy']+(m['y']-p['y']+15.5)*scale))
    return bool(within and max(dx,dy)<=2)
def groupstat(sub,thr,review):
    s=summarize(sub)
    for key in ['rich','any']:
        s[key+'Flags']=sum(bool(r[key]and r[key]['score']>=thr)for r in sub)
        s[key+'Review']=sum(bool(r[key]and r[key]['score']>=review)for r in sub)
    if 'truth'in sub[0]:
        s['recovered']=sum(recovered(r,thr)for r in sub)
        s['reviewRecovered']=sum(recovered(r,review)for r in sub)
    return s
def run():
    dest=PATCH/'calibration.json'
    if dest.exists():raise FileExistsError(dest)
    start=time.monotonic();data,rows=dataset()
    m=Retriever(data,rows)
    out=[]
    for i,(q,r)in enumerate(controls(data,rows)):
        result=m.search(q,r['exclude'])
        r.update(result,query=i,hash=sha(q))
        for k in ['rich','any']:
            if r[k]:assert rows[r[k]['fit']]['group']!=r['exclude']
        out.append(r)
        if (i+1)%80==0:print('control',i+1,round(time.monotonic()-start,1),'s',flush=True)
    assert len(out)==145+48*len(POS)+16
    tune=[r for r in out if r['fold']=='tune']
    neg=[r['rich']['score']for r in tune if r['rich']]
    threshold=max(.82,max(neg)+.025);review=max(.72,float(np.percentile(neg,95)))
    assert threshold<1 and len(neg)>=24
    results=dict(tune=groupstat(tune,threshold,review))
    for kind in ['excluded',*POS,'bland']:
        sub=[r for r in out if r['fold']=='eval'and r['kind']==kind]
        results[kind]=groupstat(sub,threshold,review)
        z=results[kind]
        print(kind,z['n'],'flag',z['richFlags'],'review',z['richReview'],'recovered',z.get('recovered'),z['rich'],flush=True)
    save(PATCH/'controls.jsonl',out)
    report=dict(pool=int(m.n),sourceAnchors=len(m.idx),queries=len(out),lookups=m.lookups,threshold=threshold,review=review,results=results,
        fitting='Thirty-two TRAIN source groups excluded from retrieval within their own queries. Primary max(0.82, largest group-excluded tune score + 0.025). Review max(0.72, 95th tune percentile).',
        controls=digest(PATCH/'controls.jsonl'),scripts={k:digest(HERE/k)for k in ['patchbase.py','patchmatch.py','patchcal.py']},seconds=time.monotonic()-start)
    put(dest,report)
    print('Threshold',threshold,'review',review,'elapsed',report['seconds'],flush=True)
if __name__=='__main__':run()
