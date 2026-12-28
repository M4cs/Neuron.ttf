"""Learn a bank of four-site categorical motifs, lifted to the 4 x 4 high decoder."""
from teacher import *
from collections import Counter
def patches(a):
    n,h,w=a.shape
    return a.reshape(n,h//2,2,w//2,2).transpose(0,1,3,2,4).reshape(-1,4)
def lift2(x):return x.repeat(2,axis=1).repeat(2,axis=2)
def features():
    # Explicit matte and small exact-ink terms complement perceptual similarity.
    rgb=np.concatenate([channels(COLORS),np.zeros((1,3))])
    return np.concatenate([rgb*2,np.eye(17)*.26,(np.arange(17)==16)[:,None]*5],axis=1).astype(np.float32)
def nearest(samples,centers):
    norm=np.square(centers).sum(1)
    return np.concatenate([(norm[None]-2*samples[j:j+2048]@centers.T).argmin(1) for j in range(0,len(samples),2048)])
def fit(data,train,K):
    keys,reverse=np.unique(data,axis=0,return_inverse=True)
    counts=np.bincount(reverse[np.repeat(train,1536)],minlength=len(keys))
    keep=counts>0
    x=features()[keys].reshape(len(keys),-1)
    support=x[keep];freq=counts[keep]
    assert len(support)>K
    # Weighted farthest-first, then Lloyd iterations. No test patch counts enter.
    distance=np.full(len(support),np.inf,dtype=np.float32)
    select=[int(np.argmax(freq))]
    while len(select)<K:
        distance=np.minimum(distance,np.square(support-support[select[-1]]).sum(1))
        select.append(int(np.argmax(freq**.68*distance)))
    centers=support[select].copy();log=[]
    for step in range(8):
        match=nearest(support,centers)
        err=np.square(support-centers[match]).sum(1)
        log.append(round(float(np.average(err,weights=freq)),7))
        den=np.bincount(match,weights=freq,minlength=K)
        for j in range(support.shape[1]):
            update=np.bincount(match,weights=support[:,j]*freq,minlength=K)
            centers[:,j]=np.where(den>0,update/np.maximum(1,den),centers[:,j])
        if step>0 and log[-1]==log[-2]:break
    choice=nearest(x,centers)
    return choice[reverse].astype('<u2').reshape(-1,32,48),dict(objective=log,train_patches=len(support),held_only=int((~keep).sum()))
def stats(draws,fg,approx,idx):
    n=int(idx.sum()); assert n
    a=fg[idx];b=approx[idx];seeds=draws[idx]
    occ=a<16;mask=b<16
    soft=seeds<16
    inter=(soft&occ[:,None]).sum((2,3));union=(soft|occ[:,None]).sum((2,3))
    return dict(n=n,area=float(occ.mean()),modeAgreement=float((a[:,None]==seeds).mean()),seedMaskIou=float((inter/np.maximum(union,1)).mean()),
              seedInkAgreement=float(((a[:,None]==seeds)&soft&occ[:,None]).sum()/(soft&occ[:,None]).sum()),
              exact=float((a==b).mean()),ink=float((a[occ]==b[occ]).mean()),
              iou=float((occ&mask).sum()/(occ|mask).sum()),empty=int((occ.sum((1,2))==0).sum()))
def position(ink):
    y,x=np.where(ink<16)
    assert len(x)
    lo,hi=x.min(),x.max()+1;top,bottom=y.min(),y.max()+1
    foot=y>=np.quantile(y,.97)
    return dict(box=[float(lo/96),float(top/64),float(hi/96),float(bottom/64)],anchor=[float((np.median(x[foot])+.5)/96),float(bottom/64)],
       baseline=float(bottom/64),center=[float((x.mean()+.5)/96),float((y.mean()+.5)/64)],area=float(len(y)/6144))
def build(src,dest,approved,K):
    dest.mkdir(exist_ok=True)
    source=read(src/'source.json');q=source['items'];info=read(src/'sample.json')
    assert sha(src/'states.u8')==info['states']
    mapping={v['sourceId']:i for i,v in enumerate(q)}
    chosen=np.array([mapping[o['sourceId']] for o in approved]);n=len(chosen)
    entries=[{**q[j],**v,'id':i} for i,(v,j) in enumerate(zip(approved,chosen))]
    train=np.array([v['split']=='train' for v in entries])
    raw=np.memmap(src/'states.u8',dtype='u1',mode='r',shape=(len(q),len(SEEDS),64,96))
    assignments,errors=palette()
    data=np.empty((n,len(SEEDS),64,96),np.uint8)
    for j,v in enumerate(entries):data[j]=assignments[v['sourceId']][raw[chosen[j]]]
    fg=np.empty((n,64,96),np.uint8)
    for j in range(n):
        hist=np.stack([(data[j]==k).sum(0) for k in range(17)])
        fg[j]=hist.argmax(0)
        entries[j].update(position(fg[j]))
        entries[j].update(prompt=entries[j]['spellings'][0])
    chips=patches(fg)
    codes,fitlog=fit(chips,train,K)
    hist=np.zeros((K,4,17),np.float64)
    selected=codes[train].ravel()
    for seed in range(len(SEEDS)):
        block=patches(data[train,seed])
        for p in range(4):
            hist[:,p]+=np.bincount(selected.astype(np.int64)*17+block[:,p],minlength=K*17).reshape(K,17)
    assert np.all(hist.sum(2)>0)
    prob=(hist/hist.sum(-1,keepdims=True)).astype('<f4').reshape(K,2,2,17)
    decoder=prob.argmax(-1).astype(np.uint8)
    transparency=np.flatnonzero((decoder==16).all((1,2)))
    assert len(transparency)==1
    k=int(transparency[0])
    if k!=0:
        decoder[[0,k]]=decoder[[k,0]];prob[[0,k]]=prob[[k,0]]
        codes=np.where(codes==k,0,np.where(codes==0,k,codes)).astype('<u2')
    approx=decoder[codes].transpose(0,1,3,2,4).reshape(n,64,96)
    results={key:stats(data,fg,approx,select) for key,select in [('train',train),('test_family',~train),('all',np.ones(n,bool))]}
    for i,q in enumerate(entries):
        q['reconstruction']=float((fg[i]==approx[i]).mean())
    all_arrays={'foreground.u8':fg,'foreground2x.u8':lift2(fg),'codes.u16':codes,
       'centers.u8':lift2(decoder),'probabilities.f32':lift2(prob)}
    files={}
    for name,a in all_arrays.items():
        a.tofile(dest/name);files[name]=dict(shape=list(a.shape),dtype=a.dtype.str,sha256=sha(dest/name))
    (dest/'rows.jsonl').write_bytes(b''.join(line(r) for r in entries))
    manifest=dict(n=n,K=K,seeds=SEEDS,source=sha(src/'source.json'),source_model=source['model'],codec=source['codec'],
       palette=COLORS.tolist(),transparent=16,matteCode=0,rows=sha(dest/'rows.jsonl'),files=files,
       training=fitlog,quality=results)
    save(dest/'manifest.json',manifest)
    print('saved',dest,n,K,fitlog,results,flush=True)
if __name__=='__main__':
    if '--all' in sys.argv:
        approved=rows(HOME/'approved.jsonl')
        build(HOME/'raw',HOME/'out',approved,1024)
    else:
        approved=[dict(sourceId=i,spellings=[word],placement='center') for i,word in zip(resolve(SELECT),SELECT)]
        build(HOME/'quick',HOME/'pilot',approved,512)
