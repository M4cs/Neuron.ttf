"""Post-freeze GPU-only sampling and matched train/held denoising checks.
No optimization or gradients. The held tensor is only materialized after the frozen hash is confirmed.
"""
import sys,time,os,math
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import varpetals as p
from metrics import BASE,C,frozen,ref,sha,read,dump,np
from proof import board,render
import torch

N=64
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
    labels=np.tile(np.repeat(np.arange(5),N),len(GUIDE))
    seeds=np.tile(SEEDS,len(GUIDE)*5)
    guide=np.repeat(GUIDE,N*5)
    data=[]
    for i in range(0,len(seeds),32):
        sl=slice(i,i+32)
        assert np.all(guide[sl]==guide[i])
        pix=p.draw(model,labels[sl],seeds[sl],steps=K,cfg=float(guide[i]))
        data.append(pix)
        if i==0:
            again=p.draw(model,labels[sl],seeds[sl],steps=K,cfg=float(guide[i]))
            assert np.array_equal(pix,again)
        if (i+32)%(N*5)==0:print('Samples',i+32,flush=True)
    arr=np.concatenate(data)
    emit('samples',pix=arr,labels=labels,seeds=seeds,guidance=guide,steps=K)
    uncond=p.draw(model,[5]*len(SEEDS),SEEDS,steps=K,cfg=1.)
    emit('unconditional',pix=uncond,seeds=SEEDS,steps=K)
    assert len(np.unique(labels))==5
    for j,v in enumerate(GUIDE):
        row=arr.reshape(len(GUIDE),5,N,64,96,3)[j,:,:6]
        render(board('free-'+str(j),'Petals / final samples / CFG '+str(v),
              'PRIVATE / OFFLINE PYTORCH / FIRST SIX PRESELECTED NEW SEEDS / 96 X 64 / 40 DDIM STEPS',
              [str(i) for i in SEEDS[:6]],C,row))
    def snapshot(k,x,clean):
        if k in (40,34,26,18,10,1):
            sequence.append((clean.permute(0,2,3,1)*127.5+127.5).round().byte().cpu().numpy())
            tags.append('T '+str(k)+'/40')
    sequence=[];tags=[]
    p.draw(model,C,[int(SEEDS[0])]*5,steps=K,cfg=1.7,callback=snapshot)
    render(board('trajectory','Petals / denoising over time',
            'PRIVATE / OFFLINE PYTORCH / CLEAN RGB ESTIMATES / SEED '+str(SEEDS[0])+' / CFG 1.7 / T IS THE CURRENT NOISE STEP',
            tags,C,np.stack(sequence,axis=1)))
    return dict(samples=sha(arr),distinct=len({sha(a) for a in arr}),count=len(arr),unconditional=sha(uncond),
               replayFirstBatch=True,timesteps=K,seeds=SEEDS.tolist(),guidance=GUIDE)

@torch.no_grad()
def loss_check(model):
    """Every held image with one class-matched, sampled-without-replacement training peer."""
    rows,y,x=ref('train')
    held,hy,hx=ref('test')
    ids=np.empty(len(held),dtype='i')
    rng=np.random.default_rng(318099)
    for i in range(5):
        q=np.flatnonzero(hy==i)
        ids[q]=rng.choice(np.flatnonzero(y==i),len(q),replace=False)
    assert np.array_equal(y[ids],hy) and len(np.unique(ids))==len(held)==527
    train_ids=np.asarray([rows[j]['index'] for j in ids])
    held_ids=np.asarray([r['index'] for r in held])
    mse=np.zeros((2,len(hy),len(TIMES),3),dtype='f')
    # The same input perturbations and comparison labels for both sets and all noise levels.
    for j in range(0,len(ids),24):
        sl=slice(j,j+24)
        num=len(hy[sl])
        eps=p.initial_noise(515000+np.arange(j,j+num),'cuda')
        labels=torch.as_tensor(hy[sl],device='cuda')
        wrong=(labels+1+(torch.arange(j,j+num,device='cuda')%4))%5
        cond=torch.cat([labels,wrong,torch.full_like(labels,5)])
        for m,images in enumerate([x[ids[sl]],hx[sl]]):
            clean=torch.as_tensor(images,device='cuda').permute(0,3,1,2)/127.5-1
            for ti,t in enumerate(TIMES):
                a=math.cos(math.pi*.5*t);s=math.sin(math.pi*.5*t)
                noisy=a*clean+s*eps
                target=a*eps-s*clean
                v,_,_=p.estimate(model,noisy.repeat(3,1,1,1),t,cond)
                v=v.view(3,num,3,64,96)
                mse[m,sl,ti]=((v-target[None])**2).mean((2,3,4)).transpose(0,1).cpu().numpy()
    assert np.isfinite(mse).all()
    emit('denoise',mse=mse,train=train_ids,test=held_ids,labels=hy,t=TIMES,conditioning=['correct','wrong','null'])
    owners=np.unique([r['owner'] for r in held])
    owner=np.searchsorted(owners,[r['owner'] for r in held])
    def average(a):return float(np.mean(a,dtype=np.float64))
    def interval(values):
        # Cluster resampling of held photographers with their matched train peers.
        rg=np.random.default_rng(318101)
        total=np.bincount(owner,weights=values)
        n=np.bincount(owner)
        boot=rg.integers(0,len(owners),size=(2000,len(owners)))
        lo,hi=np.quantile(total[boot].sum(1)/n[boot].sum(1),[.025,.975])
        return dict(mean=average(values),lo=float(lo),hi=float(hi))
    def result(a):
        tr=a[0,:,0];te=a[1,:,0]
        return dict(train=average(tr),held=average(te),gap=interval(te-tr),ratio=average(te)/average(tr),
                    wrongMinusCorrect=interval(a[1,:,1]-te),unconditionalMinusCorrect=interval(a[1,:,2]-te))
    return dict(rows=len(held),heldAuthors=len(owners),times=TIMES,target='velocity MSE',
                aggregate=result(mse.mean(2)),perTime={str(t):result(mse[:,:,k]) for k,t in enumerate(TIMES)},
                classMSE={c:dict(train=average(mse[0,hy==i,:,0]),held=average(mse[1,hy==i,:,0])) for i,c in enumerate(C)})
def main():
    t0=time.monotonic()
    state=frozen()
    torch.set_num_threads(1)
    torch.cuda.set_per_process_memory_fraction((9.1*1024**3)/torch.cuda.get_device_properties(0).total_memory)
    torch.backends.cudnn.allow_tf32=True;torch.backends.cuda.matmul.allow_tf32=True
    model=p.load()
    print('Frozen',state['step'],state['teacher'],flush=True)
    outputs=generate(model)
    checks=loss_check(model)
    assert frozen()==state
    record=dict(frozen=state,generated=outputs,denoising=checks,elapsed=time.monotonic()-t0,
                peakReservedMB=torch.cuda.max_memory_reserved()/2**20)
    dump(BASE/'postfit.json',record)
    print('Final',outputs['count'],checks['aggregate'],record['elapsed'],record['peakReservedMB'])
if __name__=='__main__':main()
