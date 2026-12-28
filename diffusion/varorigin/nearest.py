"""Exhaustive whole-image retrieval over TRAIN and the exact teacher-response pool."""
from origin import *
from scipy.ndimage import gaussian_filter

def photos():
    src=HOME/'flowers'
    allrows=read(src/'rows.json')
    train=[r for r in allrows if r['split']=='train']
    assert len(train)==3125 and {r['owner']for r in train}.isdisjoint({r['owner']for r in allrows if r['split']!='train'})
    corpus=read(HOME/'camera'/'corpus.json')
    assert corpus['split']=='train' and corpus['ids']==[r['index'] for r in train]
    # Check the photographer split before indexing RGB. Hash only visible TRAIN rows.
    data=np.load(src/'pixels.npy',mmap_mode='r',allow_pickle=False)
    out=np.empty((len(train),64,96,3),dtype='f4')
    h=hashlib.sha256()
    for j,r in enumerate(train):
        assert allrows[r['index']]==r and r['split']=='train'
        x=data[r['index']]
        assert sha(x)==r['resized']
        h.update(x)
        out[j]=average(x,2)
    assert h.hexdigest()==corpus['source']
    return train,out
def teachers(path,meta):
    query=meta['teacher']
    assert not query['check']
    data=[];records=[]
    for j,atom in enumerate(query['seeds']):
        y=np.load(path/f'latent{j:03}.npy',allow_pickle=False)
        assert y.shape==(len(query['classes']),query['copies'],64,96,3) and y.dtype==np.uint8
        for i,label in enumerate(query['classes']):
            for k,rgb in enumerate(y[i]):
                records.append(dict(group=j,atom=atom,classId=i,category=label,draw=k,offset=214748364*3+atom+217*k,
                                    slot=len(records),teacherSHA=query['teacher'],sha=sha(rgb)))
        data.append(y)
    a=np.stack(data).reshape(-1,64,96,3)
    assert len(a)==query['queries']==len(records)
    return records,a
def merged(target):
    a=np.load(target/'grid.npy',mmap_mode='r')
    b=np.load(target/'natural.npy',mmap_mode='r')
    meta=rows(target/'grid.jsonl')+rows(target/'natural.jsonl')
    count=len(meta)
    out=np.empty((count,64,96,3),'f4')
    for start,batch in [(0,a.reshape(-1,128,192,3)),(len(meta)-len(b),b)]:
        for i in range(0,len(batch),64):
            part=batch[i:i+64]
            out[start+i:start+i+len(part)]=average(part,2)
    return meta,out
def structure(x):
    lum=average(x,4)@np.asarray([.299,.587,.114],'f4')
    lum=lum.reshape(len(lum),-1)
    lum-=lum.mean(1,keepdims=True)
    return lum/np.maximum(1.e-4,np.linalg.norm(lum,axis=1,keepdims=True))
def stats(v):
    x=np.asarray(v)
    return dict(min=float(x.min()),p10=float(np.quantile(x,.1)),median=float(np.median(x)),mean=float(x.mean()),p90=float(np.quantile(x,.9)),max=float(x.max()))
def rmse(a,b):return float(np.sqrt(np.mean(np.square(a.astype('f8')-b))))
def scan(bank,queries,book,qrows,name):
    # Exhaustive 96 × 64 area-averaged RGB lookup. Matrix distances find candidates.
    # Recompute winner distances in float64 to avoid cancellation at near-exact matches.
    shape=structure(bank);flipped=shape.reshape(-1,16,24)[:,:,::-1].reshape(len(bank),-1).copy()
    labels=np.asarray([r['category'] for r in book])
    x=bank.reshape(len(bank),-1)
    allq=queries.reshape(len(queries),-1)
    # Bound peak memory when the distillation reference set grows.
    dists=np.empty((len(allq),len(x)),'f4')
    for u in range(0,len(x),512):
        refs=x[u:u+512].astype('f4',copy=False)
        norms=np.einsum('ij,ij->i',refs,refs)
        dists[:,u:u+len(refs)]=norms[None,:]-2*(allq@refs.T)
    if name=='photo':owners=np.asarray([r['owner']for r in book])
    else:groups=np.asarray([r['group']for r in book])
    start=time.monotonic()
    for j in range(0,len(queries),64):
        q=queries[j:j+64]
        gray=structure(q)
        d=dists[j:j+len(q)]
        A=gray@shape.T;B=gray@flipped.T
        for p,item in enumerate(qrows[j:j+len(q)]):
            cls=labels==item['category'];D=d[p]
            # Matched controls exclude their source and, for actual photos, all work by the same owner.
            if name=='photo' and item['set']=='photoControl':
                exclude=owners==item['owner']
                D[exclude]=np.inf;A[p,exclude]=-np.inf;B[p,exclude]=-np.inf
            if name=='teacher' and item['set']=='teacherControl':
                D[item['teacherRef']]=np.inf
                A[p,item['teacherRef']]=-np.inf;B[p,item['teacherRef']]=-np.inf
            ix1=int(D.argmin());ix2=int(np.argmin(np.where(cls,D,np.inf)))
            high=np.maximum(A[p],B[p]);sid=int(high.argmax())
            entry=dict(slot=ix1,category=book[ix1]['category'],rmse=rmse(q[p],bank[ix1]),
                       sameClassSlot=ix2,sameClassRMSE=rmse(q[p],bank[ix2]),
                       nccSlot=sid,ncc=float(high[sid]),mirror=bool(B[p,sid]>A[p,sid]))
            if name=='photo':
                entry.update(index=book[ix1]['index'],credit=book[ix1]['credit'])
            else:
                entry.update(group=book[ix1]['group'],draw=book[ix1]['draw'])
                if 'group'in item:
                    outside=cls&(groups!=item['group'])
                    z=int(np.argmin(np.where(outside,D,np.inf)))
                    entry.update(otherGroupRMSE=rmse(q[p],bank[z]),otherGroupSlot=z,
                                 sameGroup=bool(cls[ix1] and groups[ix1]==item['group']))
            item[name]=entry
    print(name,len(bank),'references ×',len(qrows),'queries',round(time.monotonic()-start,2),'s',flush=True)
def summary(records):
    out={}
    for group in sorted({r['set'] for r in records}):
        items=[r for r in records if r['set']==group]
        stat=dict(records=len(items))
        for key in ['teacher','photo']:
            d={metric:stats([r[key][metric] for r in items])for metric in ['rmse','sameClassRMSE','ncc']}
            d.update(distinctWinners=len({r[key]['slot']for r in items}),sameClass=sum(r['category']==r[key]['category']for r in items))
            if 'sameGroup'in items[0][key]:
                d.update(sameGroup=sum(r[key]['sameGroup']for r in items),otherGroupRMSE=stats([r[key]['otherGroupRMSE']for r in items]))
            stat[key]=d
        if 'meanRMSE'in items[0]:
            stat.update(meanRMSE=stats([r['meanRMSE']for r in items]),closerToMean=sum(r['meanRMSE']<r['teacher']['rmse']for r in items))
        out[group]=stat
    return out
def main(args):
    target,model,teacher,info=dirs(args)
    meta,frames=merged(target)
    train,T=photos();book,B=teachers(teacher,info)
    Q=info['teacher'];step=Q['copies']
    labels=Q['classes']
    print('Train RGB',T.shape,'teacher',B.shape,'frames',frames.shape,flush=True)
    means=B.reshape(-1,step,64,96,3).mean(1,dtype='f4')
    n=len(rows(target/'grid.jsonl'))
    records=[dict(set='factorial' if i<n else 'natural',slot=r['slot'],label=r['prompt'],classId=r['classId'],category=labels[r['classId']],
                  group=r['group'],query=i,pixelHash=r['pixelHash'])for i,r in enumerate(meta)]
    controls=[]
    for i,row in enumerate(book):
        if row['draw'] not in np.linspace(0,step-1,4,dtype=int):continue
        records.append(dict(set='teacherControl',query=len(records),teacherRef=i,group=row['group'],category=row['category'],classId=row['classId']))
        controls.append(B[i])
    # Matched class and number of queries. Leave the owner out of photo-vs-photo retrieval.
    rng=np.random.default_rng(61871)
    for cl,label in enumerate(labels):
        candidates=[i for i,r in enumerate(train)if r['category']==label]
        for i in rng.choice(candidates,size=4*len(Q['seeds']),replace=False):
            records.append(dict(set='photoControl',query=len(records),trainRef=int(i),owner=train[i]['owner'],category=label,classId=cl))
            controls.append(T[i])
    probes=np.concatenate([frames,np.stack(controls)])
    assert len(records)==len(probes)
    for r in records:
        if 'group'not in r:continue
        mx=r['group']*len(labels)+r['classId']
        mean=means[mx]
        if r['set']=='teacherControl':mean=(mean*step-probes[r['query']])/(step-1)
        r['meanRMSE']=rmse(probes[r['query']],mean)
    scan(B,probes,book,records,'teacher')
    scan(T,probes,train,records,'photo')
    lines(target/'neighbors.jsonl',records)
    lines(target/'train-sources.jsonl',train);lines(target/'teacher-sources.jsonl',book)
    groups=summary(records)
    report=dict(promptClasses=labels,all=groups,byClass={c:summary([r for r in records if r['category']==c])for c in labels},
                corpus=dict(trainingPhotos=len(train),responses=len(book),teacherHash=sha(B),trainPixelHash=sha(T)),
                method='Mean RGB in 2x2 cells yields common 96x64. RMSE over all candidates, grayscale correlation on 24x16 with horizontal flip. Same-mode mean comparison uses leave-one-out for teacher controls. Photo controls exclude their entire owner. No test pixels.')
    save(target/'neighbors.json',report)
    for k,g in groups.items():
        print(k,g['records'],{c:tuple(round(g[c]['rmse'][q],3)for q in ['min','median','max']) for c in ['teacher','photo']},'mean',round(g['meanRMSE']['median'],2) if 'meanRMSE'in g else None,'closer',g.get('closerToMean'),'sameGroup',g['teacher'].get('sameGroup'),flush=True)
if __name__=='__main__':main(options(__doc__).parse_args())
