"""Post-freeze checks. No optimization. Requires a verified frozen teacher hash."""
import time,os,math
from pathlib import Path
from metrics import BASE,C,PETALS,classes,frozen,ref,sha,read,dump,np
from proof import board,render,display
import model as p
import torch

N=32
SEEDS=np.arange(318100,318100+N,dtype=np.int64)
GUIDE=(1.,1.7,2.5)
K=40
TIMES=(.1,.3,.5,.7,.9)
def emit(name,**kwargs):
    f=BASE/(name+'.tmp')
    with f.open('wb') as stream:np.savez(stream,**kwargs)
    os.replace(f,BASE/(name+'.npz'))

@torch.no_grad()
def generate(model):
    n=len(model.classes)
    names=list(map(display,model.classes))
    labels=np.tile(np.repeat(np.arange(n),N),len(GUIDE))
    seeds=np.tile(SEEDS,len(GUIDE)*n)
    guide=np.repeat(GUIDE,N*n)
    data=[]
    for i in range(0,len(seeds),32):
        sl=slice(i,i+32)
        assert np.all(guide[sl]==guide[i])
        pix=p.draw(model,labels[sl],seeds[sl],steps=K,cfg=float(guide[i]))
        data.append(pix)
        if i==0:
            again=p.draw(model,labels[sl],seeds[sl],steps=K,cfg=float(guide[i]))
            assert np.array_equal(pix,again)
        if (i+32)%(N*n)==0:print('Samples',i+32,flush=True)
    arr=np.concatenate(data)
    emit('samples',pix=arr,labels=labels,seeds=seeds,guidance=guide,steps=K,classes=model.classes)
    uncond=p.draw(model,[model.null]*len(SEEDS),SEEDS,steps=K,cfg=1.)
    emit('unconditional',pix=uncond,seeds=SEEDS,steps=K)
    assert len(np.unique(labels))==n
    for j,v in enumerate(GUIDE):
        row=arr.reshape(len(GUIDE),n,N,64,96,3)[j,:,:6]
        for i in range(0,n,7):
            render(board('free-'+str(j)+'-'+str(1+i//7),'Vista / final samples / CFG '+str(v),
              'PRIVATE / OFFLINE PYTORCH / FIRST SIX PRESELECTED NEW SEEDS / 96 X 64 / 40 DDIM STEPS',
              [str(int(s)) for s in SEEDS[:6]],names[i:i+7],row[i:i+7]))
    def snapshot(k,x,clean):
        if k in (40,34,26,18,10,1):
            sequence.append((clean.permute(0,2,3,1)*127.5+127.5).round().byte().contiguous().cpu().numpy())
            tags.append('T '+str(k)+'/40')
    sequence=[];tags=[]
    p.draw(model,model.classes,[int(SEEDS[0])]*n,steps=K,cfg=1.7,callback=snapshot)
    for i in range(0,n,7):
        render(board('trajectory-'+str(1+i//7),'Vista / denoising over time',
            'PRIVATE / OFFLINE PYTORCH / CLEAN RGB ESTIMATES / SEED '+str(SEEDS[0])+' / CFG 1.7 / T IS THE CURRENT NOISE STEP',
            tags,names[i:i+7],np.stack(sequence,axis=1)[i:i+7]))
    return dict(samples=sha(arr),distinct=len({sha(a) for a in arr}),count=len(arr),unconditional=sha(uncond),
               replayFirstBatch=True,timesteps=K,seeds=SEEDS.tolist(),guidance=GUIDE)
def mean(x):return float(np.mean(x,dtype=np.float64))
def interval(values,groups):
    """Resample groups including all their held images and the associated train peers."""
    _,owner=np.unique(groups,return_inverse=True)
    n=np.bincount(owner)
    if len(n)<2:return dict(mean=mean(values),lo=None,hi=None,groups=len(n))
    rg=np.random.default_rng(318101)
    total=np.bincount(owner,weights=values)
    boot=rg.integers(0,len(n),size=(2000,len(n)))
    lo,hi=np.quantile(total[boot].sum(1)/n[boot].sum(1),[.025,.975])
    return dict(mean=mean(values),lo=float(lo),hi=float(hi),groups=len(n))
def result(a,groups):
    tr=a[0,:,0];te=a[1,:,0]
    return dict(train=mean(tr),held=mean(te),gap=interval(te-tr,groups),ratio=mean(te)/mean(tr),
                wrongMinusCorrect=interval(a[1,:,1]-te,groups),unconditionalMinusCorrect=interval(a[1,:,2]-te,groups))
@torch.no_grad()
def loss_check(model):
    """One matched-noise training peer per held photo. No test selection or training."""
    rows,y,x=ref('train')
    held,hy,hx=ref('test')
    names=model.classes
    ids=np.empty(len(held),dtype='i')
    rng=np.random.default_rng(318099)
    for i in range(len(names)):
        q=np.flatnonzero(hy==i)
        ids[q]=rng.choice(np.flatnonzero(y==i),len(q),replace=len(q)>(y==i).sum())
    assert np.array_equal(y[ids],hy)
    old=np.flatnonzero(hy<5)
    assert np.array_equal(old,np.arange(527))
    train_ids=np.asarray([rows[j]['index'] for j in ids])
    held_ids=np.asarray([r['index'] for r in held])
    mse=np.zeros((2,len(hy),len(TIMES),3),dtype='f')
    previous=p.load(PETALS/'teacher.pt')
    before=np.zeros((2,len(old),len(TIMES),3),dtype='f')
    for group,first,last in [(0,0,len(old)),(1,len(old),len(held))]:
        offset=5*group
        count=5 if not group else len(names)-5
        for j in range(first,last,24):
            sl=slice(j,min(j+24,last))
            num=len(hy[sl])
            eps=p.initial_noise(515000+np.arange(j,j+num),'cuda')
            labels=torch.as_tensor(hy[sl],device='cuda')
            wrong=(labels-offset+1+(torch.arange(j,j+num,device='cuda')%max(1,count-1)))%count+offset
            if count==1:wrong=torch.zeros_like(labels)
            assert torch.all(labels!=wrong)
            for m,images in enumerate([x[ids[sl]],hx[sl]]):
                clean=torch.as_tensor(images,device='cuda').permute(0,3,1,2)/127.5-1
                for ti,t in enumerate(TIMES):
                    a=math.cos(math.pi*.5*t);s=math.sin(math.pi*.5*t)
                    noisy=a*clean+s*eps
                    target=a*eps-s*clean
                    for net,out in ([(model,mse)] if group else [(model,mse),(previous,before)]):
                        cond=torch.cat([labels,wrong,torch.full_like(labels,net.null)])
                        v,_,_=p.estimate(net,noisy.repeat(3,1,1,1),t,cond)
                        v=v.view(3,num,3,64,96)
                        out[m,sl,ti]=((v-target[None])**2).mean((2,3,4)).transpose(0,1).cpu().numpy()
    assert np.isfinite(mse).all() and np.isfinite(before).all()
    emit('denoise',mse=mse,petals=before,train=train_ids,test=held_ids,labels=hy,t=TIMES,conditioning=['correct','wrong','null'])
    owner=np.array([r['cluster'] for r in held])
    def package(a,owner):
        return dict(rows=len(owner),groups=len(np.unique(owner)),aggregate=result(a.mean(2),owner),
                    perTime={str(t):result(a[:,:,k],owner) for k,t in enumerate(TIMES)})
    hold=(mse[1,old,:,0]-before[1,:,:,0]).mean(1)
    return dict(held=len(held),trainPeers=len(np.unique(ids)),times=TIMES,target='velocity MSE',
            all=package(mse,owner),flowers=package(mse[:,old],owner[old]),petals=package(before,owner[old]),
            heldFlowerDifference=interval(hold,owner[old]),commons=package(mse[:,hy>=5],owner[hy>=5]),
            classes={c:result(mse[:,hy==i].mean(2),owner[hy==i]) for i,c in enumerate(names) if (hy==i).any()})
def main():
    t0=time.monotonic()
    state=frozen()
    if (BASE/'postfit.json').exists():raise RuntimeError('Postfit data already recorded')
    assert sha((PETALS/'teacher.pt').read_bytes())==p.PARENT_SHA256
    torch.set_num_threads(1)
    torch.cuda.set_per_process_memory_fraction((8.8*1024**3)/torch.cuda.get_device_properties(0).total_memory)
    torch.backends.cudnn.allow_tf32=True;torch.backends.cuda.matmul.allow_tf32=True
    model=p.load()
    assert model.classes==classes()
    print('Frozen',state['step'],state['teacher'],flush=True)
    outputs=generate(model)
    checks=loss_check(model)
    assert frozen()==state
    record=dict(frozen=state,generated=outputs,denoising=checks,elapsed=time.monotonic()-t0,
                peakReservedMB=torch.cuda.max_memory_reserved()/2**20)
    dump(BASE/'postfit.json',record)
    print('Final',outputs['count'],checks['commons']['aggregate'],checks['heldFlowerDifference'],record['elapsed'],record['peakReservedMB'])
if __name__=='__main__':main()
