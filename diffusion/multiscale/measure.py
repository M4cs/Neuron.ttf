"""Evaluate 8/16 steps on the same saved validation images and noise.

"Flat" denotes the interior of a stable region: exact class consensus
in at least 21 of 24 held-out shifts at the center and the four nearest
neighbors; every site must also have the same modal symbol. "Isolated"
requires the center to be wrong and at least three of the adjacent sites
to be correct. This is a proxy for speckle, not a human preference model.
"""
import os,sys,json,time
import numpy as np
from pathlib import Path
if 'NEURON_MODEL' not in os.environ:os.environ['NEURON_MODEL']=str(Path(sys.argv[1]))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'engine'))
from reference import *
def adjacent(v):
    return [np.roll(v,i,k) for k in (1,2) for i in (-1,1)]
def edge(v):
    return v&~np.logical_and.reduce(adjacent(v))
def consensus(y):
    hist=np.stack([(y==i).sum(1,dtype=np.uint8) for i in range(16)])
    return hist.argmax(0).astype(np.uint8),hist.max(0)>=21
def draw(cond,table,plan,seed,tape):
    r=initial(seed,tape)
    x=np.broadcast_to(r*16//10000,cond.shape)
    for t,mask in enumerate(plan['masks']):
        r=perm(10000,554231+761*t)[r]
        y=np.pad(x.reshape(-1,H,W),((0,0),(1,1),(1,1)))
        ctx=x.astype(np.int16)
        for i,z in enumerate((y[:,1:-1,:-2],y[:,1:-1,2:],y[:,:-2,1:-1],y[:,2:,1:-1])):
            ctx+=(((z.reshape(x.shape)&mask)>0).astype(np.int16)<<(4+i))
        value=(r*m['bins']//10000).astype(np.uint8)
        x=(table[t,cond,ctx]<=value[None,:,None]).sum(2,dtype=np.uint8)
    return x.reshape(-1,H,W)
def draw_device(cond,table,plan,seed,tape):
    """Equivalent integer sampling on CUDA for large ablation batches."""
    import torch
    dev='cuda'
    g=lambda a:torch.from_numpy(a).to(dev)
    cond=g(cond.astype(np.int32))
    table=g(table)
    r=g(initial(seed,tape))
    x=(r*16//10000).byte().expand(cond.shape)
    for t,mask in enumerate(plan['masks']):
        r=g(perm(10000,554231+761*t))[r]
        y=torch.nn.functional.pad(x.reshape(-1,H,W),(1,1,1,1))
        ctx=x.int()
        for i,z in enumerate((y[:,1:-1,:-2],y[:,1:-1,2:],y[:,:-2,1:-1],y[:,2:,1:-1])):
            ctx+=(((z.reshape(x.shape)&mask)>0).int()<<(4+i))
        value=(r*m['bins']//10000).byte()
        x=(table[t,cond,ctx]<=value[None,:,None]).sum(2,dtype=torch.uint8)
    return x.reshape(-1,H,W).cpu().numpy()

def truth(ref,ids,scene):
    objects=np.load(ref/'object-data.npy',mmap_mode='r')
    scenery=np.load(ref/'scene-data.npy',mmap_mode='r')
    selected=objects[ids,-24:]
    samples=np.where(selected>0,selected+7,scenery[scene,-24:])
    modal,stable=consensus(samples)
    flat=stable.copy()
    for k in adjacent(np.where(stable,modal,255)):flat&=k==modal
    flat[:,0,:]=False;flat[:,-1,:]=False;flat[:,:,0]=False;flat[:,:,-1]=False
    return samples,modal,flat,stable
def measure(suite,ref,ids,scenes,seeds):
    data,gt,flat,stable=truth(ref,ids,scenes)
    foreground=gt>=8
    outline=edge(foreground)
    detail=stable&~flat
    detail[:,0,:]=False;detail[:,-1,:]=False;detail[:,:,0]=False;detail[:,:,-1]=False
    cond=np.stack([code(int(i),int(j)) for i,j in zip(ids,scenes)])
    def ratio(num,den):return float(num)/max(float(den),1)
    def metrics(x,anchor):
        error=x!=gt
        bad=flat&error
        isolated=bad&(np.sum(adjacent(error),axis=0)<=1)
        shape=x>=8
        border=edge(shape)
        return dict(opaqueIoU=ratio((shape&foreground).sum(),(shape|foreground).sum()),
            boundaryF1=ratio(2*(border&outline).sum(),border.sum()+outline.sum()),
            stableError=ratio((stable&error).sum(),stable.sum()),flatError=ratio(bad.sum(),flat.sum()),
            isolated=ratio(isolated.sum(),flat.sum()),isolatedPerImage=isolated.sum()/len(ids),
            objectSpeckles=ratio((isolated&foreground).sum(),(flat&foreground).sum()),
            sceneSpeckles=ratio((isolated&~foreground).sum(),(flat&~foreground).sum()),
            detailAccuracy=ratio((~error&detail).sum(),detail.sum()),
            modalAccuracy=np.mean(~error),variety=np.mean(x!=anchor))
    report={}
    plan=json.loads((suite/'plans.json').read_bytes())
    for name,temps in plan['temperatures'].items():
        tab=np.fromfile(suite/(name+'.u8'),np.uint8).reshape(plan['steps'],m['conditions'],m['stencils'],15)
        a=[]
        for i,seed in enumerate(seeds):
            if '--cuda' in sys.argv:
                z=draw_device(cond,tab,plan,seed,tape)
                if i==0:assert np.array_equal(z[:2],draw(cond[:2],tab,plan,seed,tape))
            else:z=draw(cond,tab,plan,seed,tape)
            if i==0:anchor=z
            a.append(metrics(z,anchor))
        r={k:round(float(np.mean([d[k] for d in a[(1 if k=='variety' else 0):]])),8) for k in a[0]}
        print(name,*(k+'='+str(round(r[k],6)) for k in ['isolatedPerImage','flatError','boundaryF1','detailAccuracy','variety']),flush=True)
        report[name]=r
    return report
if __name__=='__main__':
    suite=Path(sys.argv[2])
    ref=root
    num=int(sys.argv[3]) if len(sys.argv)>3 else 96
    rng=np.random.default_rng(41237)
    ids=np.sort(rng.choice(np.arange(1,1100),num,replace=False))
    backgrounds=(np.arange(num)*17)%48+1
    seeds=[5218,2461,9203]
    sets={'studio':(ids,np.zeros_like(ids)),'landscape':(np.zeros(48,dtype=int),np.arange(1,49)),'mixed':(ids,backgrounds)}
    report={'seeds':seeds,'ids':ids.tolist(),'settingIds':backgrounds.tolist(),'subjects':num,'steps':json.loads((suite/'plans.json').read_bytes())['steps']}
    for name,case in sets.items():
        print('Computing',name,flush=True)
        report[name]=measure(suite,ref,*case,seeds)
        (suite/'metrics.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print('Done',suite,flush=True)
