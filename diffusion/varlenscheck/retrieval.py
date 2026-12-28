"""TRAIN-only similarity screen with reflected views, bounded reranking and matched controls."""
from audit import *
def moments(x,b):
    # Reverse triangle inequality bounds pixel RMSE by matching local means and centered norms.
    h,w,c=x.shape[-3:]
    tile=x.reshape(*x.shape[:-3],h//b,b,w//b,b,c)
    mu=tile.mean((-4,-2),dtype='f8')
    sq=(tile.astype('f4')**2).mean((-4,-2),dtype='f8')
    return np.concatenate((mu,np.sqrt((sq-mu*mu).clip(min=0))),-1).astype('f4')
def features(x):
    return moments(x,16),normalized(pool(x,8)@L)
def match(a,rows,args):
    _,images=sources(args)
    s=len(rows)
    values=[];geometry=[];exact={}
    for start in range(0,s,32):
        selected=rows[start:start+32]
        rgb=np.stack([source(r,images)for r in selected])
        for j,r in enumerate(selected):
            assert r['slot']==start+j and sha(rgb[j])==r['hash']
            exact[r['hash']]=r['slot']
            exact[sha(np.ascontiguousarray(rgb[j,:,::-1]))]=s+r['slot']
        vectors,structure=features(rgb)
        values.append(vectors);geometry.append(structure)
    v=np.concatenate(values);g=np.concatenate(geometry).reshape(s,16,24)
    fv=np.concatenate([v,v[:,:,::-1]]).reshape(2*s,-1)
    fg=np.concatenate([g,g[:,:,::-1]]).reshape(2*s,-1)
    return fv,fg,images,exact
def sourceframe(r,images,mirror):
    q=images[r['collection']][r['index']]
    return q[:,::-1]if mirror else q
def controls(classes,rows,images):
    labels=[];rgbs=[]
    for cl,label in enumerate(classes):
        chosen=sorted([r for r in rows if r['category']==label],key=lambda r:r['hash'])[:4]
        assert len(chosen)==4
        for j,item in enumerate(chosen):
            frame=source(item,images)
            desc=dict(category=label,reference=item['slot'],classId=cl,exclude=item['group'])
            labels.append(dict(desc,kind='leaveGroupOut'));rgbs.append(frame)
            if j==0:
                labels.append(dict(desc,kind='positiveExact',exclude=None));rgbs.append(frame)
                labels.append(dict(desc,kind='positiveMirror',exclude=None));rgbs.append(frame[:,::-1])
                x=np.rint(pool(frame,4)).astype('u1').repeat(4,0).repeat(4,1)
                labels.append(dict(desc,kind='positiveBlurMirror',exclude=None));rgbs.append(x[:,::-1])
    return labels,rgbs
def closest(args):
    t=time.monotonic();spec=read(args.out/'audit.json')
    catalog=records(args.out/'train.jsonl');n=len(catalog)
    frames=np.load(args.out/'frames.npy',mmap_mode='r')
    assert sha(frames)==read(args.out/'generation.json')['pixels']
    info=records(args.out/'frames.jsonl')
    fv,fg,images,exact=match(spec,catalog,args)
    classes=spec['profile']
    expected,control=controls(classes,catalog,images)
    queries=[dict(slot=r['slot'],kind=r['kind'],category=r['category'],classId=r['classId'])for r in info]+expected
    allgroups=np.array([r['group']for r in catalog]*2)
    print('TRAIN',n,'queries',len(queries),'descriptors ready',round(time.monotonic()-t,2),flush=True)
    def query(i):return frames[i]if i<len(frames)else control[i-len(frames)]
    def entry(id):return dict(slot=int(id%n),flip=bool(id>=n),category=catalog[id%n]['category'])
    def ref(id):return sourceframe(catalog[id%n],images,id>=n)
    # Both orientations of every TRAIN frame participate in the 12x8 mean/standard deviation
    # and 24x16 normalized luma screens. Only the leading candidates use full-size RGB.
    keep=24;fine=6;guard=.25
    assert len(fv)==len(fg)==2*n
    norms=np.einsum('ij,ij->i',fv,fv)
    for start in range(0,len(queries),64):
        bunch=queries[start:start+64]
        q=np.stack([query(start+i)for i in range(len(bunch))])
        color,lum=features(q)
        z=color.reshape(len(q),-1)
        dist=(np.einsum('ij,ij->i',z,z)[:,None]+norms[None,:]-2*(z@fv.T))/(12*8*3)
        angular=lum@fg.T
        for j,m in enumerate(bunch):
            banned=m.get('exclude')
            if banned:
                mask=allgroups==banned
                dist[j,mask]=np.inf;angular[j,mask]=-np.inf
            nearest=int(angular[j].argmax())
            layout=dict(**entry(nearest),ncc=float(np.clip(angular[j,nearest],-1,1)))
            # Compute exact RGB distances for up to six finalists and the luma match.
            rank=np.argpartition(dist[j],keep)[:keep+1]
            rank=rank[np.argsort(dist[j,rank])]
            lim1=float(np.sqrt(max(0,float(dist[j,rank[keep]]))))
            idx=rank[:keep]
            probe=np.stack([ref(u)for u in idx])
            # 4x4 moments are more informative than 16x16 moments.
            m1=moments(q[j],4);m2=moments(probe,4)
            lower=np.sqrt(np.square(m2-m1).mean((1,2,3),dtype='f8')*2)
            order=np.argsort(lower)
            selected=list(idx[order[:fine]])
            lim2=float(lower[order[fine]])
            if nearest not in selected:selected.append(nearest)
            final=np.stack([ref(u)for u in selected]).astype('i4')
            scores=np.sqrt(np.square(final-q[j]).mean((1,2,3),dtype='f8'))
            first=int(scores.argmin())
            found=selected[first];best=float(scores[first])
            layout['rmse']=float(scores[selected.index(nearest)])
            floor=max(0,min(lim1,lim2)-guard)
            ex=sha(np.ascontiguousarray(q[j]))
            identical=ex in exact and (not banned or allgroups[exact[ex]]!=banned)
            if identical:assert best==0
            m.update(layout=layout,color=dict(**entry(found),rmse=best),exact=identical,lower=min(best,floor),
                 certified=bool(floor>=best or identical),hash=ex,compared=len(selected))
            if m['kind']in ['positiveExact','positiveMirror']:
                assert identical and best==0
        if start%256==0:print('matched',start+len(q),round(time.monotonic()-t,1),flush=True)
    lines(args.out/'neighbors.jsonl',queries)
    def group(v):
        out=dict(queries=len(v),directRMSE=stats([r['color']['rmse']for r in v]),
            lowerBound=stats([r['lower']for r in v]),lumaNCC=stats([r['layout']['ncc']for r in v]),
            sameCategory=sum(r['color']['category']==r['category']for r in v),
            nccSameCategory=sum(r['layout']['category']==r['category']for r in v),
            certified=sum(r['certified']for r in v),exact=sum(r['exact']for r in v),distinctFrames=len(set(r['hash']for r in v)),
            differentWinners=len(set(r['color']['slot']for r in v)),mirrorWinners=sum(r['color']['flip']for r in v),
            fullRGBComparisons=sum(r['compared']for r in v))
        out['thresholds']={str(c):dict(matches=sum(r['color']['rmse']<=c for r in v),
             possibleAdditional=sum(r['lower']<=c<r['color']['rmse']for r in v))for c in [1,5,8,12,16,20]}
        if v[0]['kind'].startswith('positive'):
            out['recovered']=sum(r['reference']==r['color']['slot']for r in v)
        return out
    report=dict(coverage='TRAIN images and reflections. Coarse moments rank 24 candidates. Fine 4x4 moment bounds rerank six candidates, plus the strongest whole-image 24x16 luma correlation. Only these receive full-resolution RGB checks.',
         bound='Per-tile and per-channel mean and population standard deviation differences lower-bound squared pixel error. Subtract a conservative 0.25 channel unit float guard at both exclusion thresholds. Exact RGB hash lookup includes flips.',
         photos=n,time=time.monotonic()-t,sets={},classes={},records=digest(args.out/'neighbors.jsonl'))
    for kind in ['grid','natural','leaveGroupOut','positiveExact','positiveMirror','positiveBlurMirror']:
        s=report['sets'][kind]=group([r for r in queries if r['kind']==kind])
        print(kind,s['queries'],s['exact'],'exact,',s['certified'],'certified, median RGB',round(s['directRMSE']['median'],2),'max luma',round(s['lumaNCC']['max'],4),flush=True)
    report['sets']['all']=group(queries[:len(frames)])
    for c in classes:report['classes'][c]=group([r for r in queries[:len(frames)]if r['category']==c])
    put(args.out/'neighbors.json',report)
if __name__=='__main__':closest(cli())
