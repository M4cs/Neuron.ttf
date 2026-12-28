"""Frozen paired actor readout. Zero fitting and no changes to any model."""
from audit import contracts,HOME,BANK,COLORS,sha,read,rows,line,save,np,channels
from collections import defaultdict,Counter
import argparse,time
DEFAULTS={'ground':('mountains','sunset'),'sky':('pine lake','daylight'),'table':('harbor','dawn'),'water':('sea cliffs','daylight')}
LOCK='54eaa271bcb347f30e4a229d709b7b6e38d2d47536c44a3c82139a28f884ebce'
LAB=np.r_[channels(COLORS),np.zeros((1,3))].astype(np.float32)
SQUARE=((LAB[:,None]-LAB[None,:])**2).sum(2)
DIST=np.sqrt(SQUARE)
def norm(x):return np.sum(x,axis=(1,2),dtype=np.float64)
def div(a,b):return a/np.maximum(1.,b)
def lift(x,k):return x if k==1 else x.repeat(k,axis=1).repeat(k,axis=2)
def reduce(x,k):
    shape=(len(x),64,k,96,k)+x.shape[3:]
    return x.reshape(shape).sum((2,4)).reshape(len(x),-1).astype(np.float32)
def dilate(mask,r):
    n,h,w=mask.shape
    z=mask
    for _ in range(r):
        x=z.copy();x[:,1:]|=z[:,:-1];x[:,:-1]|=z[:,1:]
        z=x.copy();z[:,:,1:]|=x[:,:,:-1];z[:,:,:-1]|=x[:,:,1:]
    return z
def border(a):
    inside=a.copy();inside[:,0]=False;inside[:,-1]=False;inside[:,:,0]=False;inside[:,:,-1]=False
    inside[:,1:]&=a[:,:-1];inside[:,:-1]&=a[:,1:];inside[:,:,1:]&=a[:,:,:-1];inside[:,:,:-1]&=a[:,:,1:]
    return a&~inside
def compare(target,pred,blank,k):
    alpha=target!=16
    visible=alpha&(target!=blank);observed=pred!=blank
    visible_h=alpha&(DIST[target,blank]>=.10);observed_h=DIST[pred,blank]>=.10
    hits=norm(visible&observed);v=norm(visible);d=norm(observed);a=norm(alpha)
    ev=border(visible);ed=border(observed)
    edgeP=div(norm(ed&dilate(ev,k)),norm(ed));edgeR=div(norm(ev&dilate(ed,k)),norm(ev))
    edgeF=2*edgeP*edgeR/np.maximum(1e-8,edgeP+edgeR)
    e=np.where(alpha,target,blank)
    baseline=norm(SQUARE[e,blank]);err=norm(SQUARE[e,pred])
    denom=np.maximum(1e-8,baseline)
    energy=1.-err/denom
    iou=div(hits,v+d-hits)
    return dict(ink=div(norm((target==pred)&alpha),a),inkOKLab=div(norm(DIST[target,pred]*alpha),a),
        visibleInk=div(norm((target==pred)&visible),v),exactImage=(e==pred).mean((1,2)),blankInk=div(a-v,a),
        visibility=div(v,a),IoU=iou,contrastIoU=div(norm(visible_h&observed_h),norm(visible_h|observed_h)),
        spillOutside=div(norm(observed&~alpha),norm(~alpha)),
        outsideEnergy=norm(SQUARE[blank,pred]*(~alpha))/denom,
        precision=div(hits,d),recall=div(hits,v),edgeF1=edgeF,recovery=energy,
        positive=energy>0,eligible=(a>0)&(baseline>0),present=(energy>0)&(iou>=.5))
def prepare(items,small):
    v=(small!=16).astype(np.float32).reshape(len(items),-1)
    x=LAB[small].reshape(len(items),-1)
    sq=(x*x).sum(1)
    masks,rev=np.unique(np.packbits(v.astype('u1'),axis=1),axis=0,return_inverse=True)
    mat=np.unpackbits(masks,axis=1).astype(np.float32)
    return v,x,sq,mat,rev
def bankmatch(pre,pred,blank,k,true,wrong):
    # ||P-B||²-||P-[F if occupied else B]||², summed over the full canvas.
    m,x,sq,mat,rev=pre
    n=len(pred);u=np.arange(n)
    p=LAB[pred]; b=LAB[blank]
    score=reduce(SQUARE[pred,blank]-np.square(p).sum(3),k)@m.T+(2*reduce(p,k))@x.T-sq[None]*(k*k)
    ref=score[u,true].copy()
    rank=1+(score>ref[:,None]).sum(1)
    winner=score.argmax(1)
    top1=winner==true
    decoy=score[u,wrong].copy()
    score[u,true]=-np.inf
    runner=score.argmax(1); gap=ref-score[u,runner]
    if k==2:
        # Numeric verification against direct per-pixel energy for every row.
        assert np.max(np.abs(ref/(k*k)))<6144
    observed=reduce((pred!=blank).astype(np.float32),k)
    common=observed@mat.T
    iou=common/np.maximum(1.,observed.sum(1)[:,None]+(k*k)*mat.sum(1)[None,:]-common)
    best=iou.max(1); supp=iou[u,rev[true]]
    return dict(top1=top1,top5=rank<=5,rank=rank,margin=gap/(6144*k*k),winner=winner,other=runner,
          rotatedTop1=winner==wrong,properMargin=(ref-decoy)/(6144*k*k),
          shapeTop1=iou.argmax(1)==rev[true],shapeTie=supp>=best,shapeMargin=supp-best)
def blankcheck(pre,blank,k):
    m,x,sq,mat,rev=pre
    b=LAB[blank]
    score=reduce(-np.square(b).sum(3),k)@m.T+(2*reduce(b,k))@x.T-sq[None]*(k*k)
    return score.argmax(1)
def summary(batch):
    fields=[k for k,v in batch[0].items() if isinstance(v,(float,int,bool)) and k not in ('id','winner','other','blankWinner','rotatedID')]
    result={k:float(np.mean([q[k] for q in batch])) for k in fields}
    for key in ['ink','recovery','IoU','edgeF1','contrastIoU','margin']:
        result[key+'P05']=float(np.quantile([q[key] for q in batch],.05))
    result.update(n=len(batch),retrieved=sum(q['top1'] for q in batch),readable=sum(q['present'] for q in batch))
    return result
def grade(entries,a,b,panel,pred,blank,k,batchsize=64):
    n=len(entries)
    mask=(a!=16)
    pre=prepare(entries,a)
    records=[]
    groups=defaultdict(list)
    for j,q in enumerate(panel):groups[q['setting'],q['light']].append(j)
    rotate=np.empty(n,np.int64)
    for group in groups.values():rotate[group]=np.roll(group,-1)
    # Distinct exact blank scenes yield duplicate scores. Cache by bytes.
    unique={};mapping=[];codes=[]
    for j,img in enumerate(blank):
        key=img.tobytes()
        if key not in unique:unique[key]=len(unique);codes.append(j)
        mapping.append(unique[key])
    blabel=np.concatenate([blankcheck(pre,blank[codes[j:j+batchsize]],k) for j in range(0,len(codes),batchsize)])[mapping]
    for idx in range(0,n,batchsize):
        ids=np.arange(idx,min(n,idx+batchsize));wrong=rotate[ids]
        target=lift(a[ids],k);recon=lift(b[ids],k);base=blank[ids];guess=pred[ids]
        r=compare(target,guess,base,k)
        r.update(bankmatch(pre,guess,base,k,ids,wrong))
        r.update(blankWinner=blabel[ids],blankTop1=blabel[ids]==ids,rotatedID=wrong)
        de=compare(lift(a[wrong],k),guess,base,k)
        r.update(rotatedRecovery=de['recovery'],rotatedPresent=de['present'],rotatedIoU=de['IoU'])
        rr=compare(target,np.where(recon!=16,recon,base),base,k)
        r.update(motifInk=rr['ink'],motifRecovery=rr['recovery'],motifIoU=rr['IoU'])
        assert r['eligible'].all()
        for j,i in enumerate(ids):
            meta=entries[i]
            row={key:v[j].item() for key,v in r.items()};row.update(id=int(i),prompt=meta['prompt'],split=meta['split'],
                 placement=meta['placement'],category=meta['category'],origin='Fluent' if meta['sourceId']<=1099 else 'Studio')
            records.append(row)
        if idx==0 or idx+batchsize>=n:print('progress',k,len(records),n,'empty',len(unique),flush=True)
    result=dict(total=summary(records),blankScenes=len(unique),distinctScenes=len(np.unique(np.ascontiguousarray(pred).reshape(n,-1).view('V'+str(k*k*6144)).reshape(n))),
            lexicalFailures=[dict(id=t['id'],prompt=t['prompt'],winner=entries[t['winner']]['prompt'],rank=t['rank']) for t in records if not t['top1']],
            worstRecovery=[z['prompt'] for z in sorted(records,key=lambda x:x['recovery'])[:20]])
    for group in ['split','origin','category','placement']:
        result[group]={v:summary([q for q in records if q[group]==v]) for v in sorted({q[group] for q in records})}
    return result,records
def sanity():
    entries,a,b,c,p=contracts()
    select=list(range(0,len(entries),20))
    t=[entries[i] for i in select]; native=a[select]
    rng=np.random.default_rng(6)
    for k in (1,2):
        fg=lift(native,k);bg=rng.integers(0,16,fg.shape,dtype=np.uint8)
        panel=[dict(setting='city',light='sunset') for i in select]
        pred=np.where(fg==16,bg,fg)
        result,_=grade(t,native,b[select],panel,pred,bg,k)
        for label in ['ink','visibleInk','IoU','contrastIoU','precision','recall','edgeF1','recovery','present','top1','shapeTie']:
            if label=='shapeTie': continue
            assert result['total'][label]==1.,(label,result['total'][label])
        result,_=grade(t,native,b[select],panel,bg,bg,k)
        for label in ['visibleInk','IoU','contrastIoU','precision','recall','edgeF1','recovery','present']:
            assert result['total'][label]==0.,(label,result['total'][label])
        xx=rng.integers(0,16,fg.shape,dtype=np.uint8)
        pre=prepare(t,native);r=bankmatch(pre,xx,bg,k,np.arange(len(t)),np.roll(np.arange(len(t)),-1))
        scores=np.array([norm(SQUARE[xx,bg])-norm(SQUARE[xx,np.where(f==16,bg,f)]) for f in fg]).T
        expected=scores.argmax(1);u=np.arange(len(t))
        margin=scores[u,u].copy();scores[u,u]=-np.inf
        margin=(margin-scores.max(1))/(6144*k*k)
        assert np.array_equal(expected,r['winner'])
        assert np.allclose(margin,r['margin'],atol=2e-5)
    print('Passed positive, blank and brute-force nearest-noun controls')
def evaluate(name,suffix='noun-panel'):
    assert sha(HOME/'PROTOCOL.md')==LOCK
    source=BANK.parent/name/suffix
    dest=HOME/'results'/name/suffix
    dest.mkdir(exist_ok=True,parents=True)
    entries,a,b,c,p=contracts()
    n=len(entries);panel=rows(source/'rows.jsonl')
    assert len(panel)==n
    for v,w in zip(entries,panel):
        assert v['id']==w['id'] and v['prompt']==w['prompt'],(v,w)
        assert (w['setting'],w['light'])==DEFAULTS[v['placement']],(v,w)
    logs=dict(procedure=LOCK,bank=sha(HOME/'out/manifest.json'),sample=sha(source/'rows.jsonl'),model=name,tapes=dict(Counter(v['tape'] for v in panel)),observations={})
    start=time.perf_counter()
    for k,x,y in [(2,'scenes.u8','empty.u8'),(1,'small.u8','small-empty.u8')]:
        if not (source/y).exists():
            print('pending',y)
            continue
        get=lambda f:np.memmap(source/f,mode='r',dtype='u1',shape=(n,k*64,k*96))
        pred=get(x);blank=get(y)
        assert pred.max()<16 and blank.max()<16
        assert pred.nbytes==(source/x).stat().st_size and blank.nbytes==(source/y).stat().st_size
        result,records=grade(entries,a,b,panel,pred,blank,k)
        save(dest/f'summary-{96*k}.json',result)
        f=dest/f'scores-{96*k}.jsonl';f.write_bytes(b''.join(line(q) for q in records))
        logs['observations'][str(k*96)]=dict(scores=sha(f),summary=sha(dest/f'summary-{96*k}.json'),
             prediction=sha(source/x),blank=sha(source/y))
        print(k*96,round(time.perf_counter()-start,2),{q:round(result['total'][q],5) for q in ['ink','IoU','edgeF1','recovery','top1','top5','shapeTop1','present','rotatedPresent','blankTop1','spillOutside']},flush=True)
    save(dest/'checks.json',logs)
if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('name',nargs='?',default='lextrial')
    arg.add_argument('--check',action='store_true')
    cfg=arg.parse_args()
    if cfg.check:sanity()
    else:evaluate(cfg.name)
