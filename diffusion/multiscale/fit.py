"""Fit the Max spatial conditioning layer from categorical training views.

Only the first 120 views are used here. Empty regions share an exact
representative during the solve. All other sector embeddings and the
shared 24 x 24 filters are learned together, including the scenery.
"""
from pathlib import Path
import argparse,json,os,sys,time
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import numpy as np
import torch
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D/'engine'))
from refine import refine
from grow import read,save

def targets(folder,device='cpu',train=120):
    m=read(folder,'spec')
    w,h,b=m['w'],m['h'],m['block']
    def extract(stem,levels,blend):
        x=np.load(folder/(stem+'-data.npy'),mmap_mode='r')
        assert x.shape[2:]==(h,w) and x.shape[1]>train
        levels=torch.tensor(levels,dtype=torch.float32,device=device)
        out=[]
        for i in range(0,len(x),32):
            data=torch.from_numpy(np.array(x[i:i+32,:train])).to(device)
            counts=torch.stack([(data==k).sum(1,dtype=torch.int32) for k in range(len(levels))],-1)
            mode=levels[counts.argmax(-1)]
            mean=(counts*levels).sum(-1)/train
            y=mode+blend*(mean-mode)
            # Tiny spill from neighboring views has no majority foreground.
            if stem=='object':y=torch.where((mode==0)&(y<1.5),0,y)
            out.append(y.reshape(-1,h//b,b,w//b,b).permute(0,1,3,2,4).reshape(-1,b*b).cpu().numpy())
        return np.concatenate(out) if out else np.empty((0,b*b),dtype=np.float32)
    obj=extract('object',[0,12,23,34,45,56,67,78,89],.0625)
    scene=extract('scene',[4,16,28,40,52,64,76,88],.15)
    return np.concatenate([obj,scene])

@torch.no_grad()
def optimize(y,width,cycles,polish):
    d=y.device
    k=y.size(1)
    # A single zero vector is sufficient for all the inactive sectors.
    # Include it a few times to keep the blank response close to zero.
    active=torch.nonzero(y.amax(1)>0).flatten()
    idx=torch.cat((active,torch.zeros(128,dtype=torch.long,device=d)))
    assert torch.count_nonzero(y[0])==0
    inverse=torch.full((len(y),),len(active),dtype=torch.long,device=d)
    inverse[active]=torch.arange(len(active),device=d)
    y=y[idx]
    print('Rows',len(active),'active of',len(inverse),'base width',width,flush=True)
    avg=y.mean(0); centered=y-avg
    # Whiten the centered targets with a K x K eigenproblem, avoiding
    # an N x N orthogonal matrix when N is large.
    eigen,V=torch.linalg.eigh((centered.T@centered).double())
    features=(centered@V.float())/eigen.clamp_min(.0001).float().pow(.25)
    rotate=torch.linalg.qr(torch.randn(width,k,device=d)).Q.T
    z=((features@rotate)>0).float().T.contiguous()
    del rotate,features,eigen,V
    start=time.perf_counter()
    def sweep(w,b):
        # Exact decrease in the squared error for each candidate bit.
        r=y-b-z.T@w
        n=w.square().sum(1)
        for j in torch.randperm(width).tolist():
            old=z[j]; dest=w[j]
            new=(r@dest+n[j]*old>.5*n[j]).float()
            r.addcmul_((old-new)[:,None],dest[None,:])
            old.copy_(new)
        return float(r.square().mean().sqrt())
    eye=torch.eye(width,device=d)
    history=[]
    for epoch in range(cycles+polish):
        mean=z.mean(1)
        x=z-mean[:,None]
        gram=x@x.T; cross=x@centered
        if epoch<cycles:
            w=torch.cholesky_solve(cross,torch.linalg.cholesky(gram+4*eye))
            if epoch>=cycles-7:w=w.round()
        else:
            diag=gram.diagonal().clamp_min(.1)
            for j in torch.randperm(width).tolist():
                w[j].add_(((cross[j]-gram[j]@w)/diag[j]).round())
        b=avg-mean@w
        if epoch>=cycles-7:b=b.round()
        err=sweep(w,b)
        history.append(round(err,7))
        print(epoch+1,'of',cycles+polish,'RMSE',round(err,5),'s',round(time.perf_counter()-start,2),flush=True)
    assert w.abs().max()<128 and b.abs().max()<32768
    out={'embedding':z.T[inverse].byte().cpu().numpy(),'kernel':w.char().cpu().numpy(),'bias':b.short().cpu().numpy()}
    return out,history

def run(a):
    torch.set_num_threads(a.threads)
    torch.manual_seed(a.seed)
    torch.backends.cuda.matmul.allow_tf32=False
    torch.use_deterministic_algorithms(True)
    folder=a.dir
    m=read(folder,'spec')
    assert a.width%8==0 and a.width>=m['block']**2
    y=targets(folder,a.device)
    print('Extracted samples',y.shape,flush=True)
    np.save(folder.parent/'targets.npy',y)
    init,history=optimize(torch.from_numpy(y).to(a.device),a.width,a.cycles,a.polish)
    np.savez_compressed(folder.parent/'initial.npz',**init)
    model,stats=refine(init,y,a.bits)
    embedding=model['embedding']
    m.update(features=embedding.shape[1],baseFeatures=a.width,origin=min(-17,stats['minActivation']-1))
    m.update(modulus=max(124,stats['maxActivation']-m['origin']+2))
    assert m['modulus']<=128,stats
    np.savez_compressed(folder/'projection.npz',**model)
    np.packbits(embedding,axis=1,bitorder='little').tofile(folder/'learned.bin')
    model['bias'].astype('<i2').tofile(folder/'bias.i16')
    model['kernel'].astype('int8').tofile(folder/'matrix.i8')
    save(folder,'spec',m)
    save(folder,'projection',{'baseUpdates':a.cycles,'polish':a.polish,'seed':a.seed,
        'torch':str(torch.__version__),'history':history,'residualFit':stats,'spatial':sum(t.size for t in model.values())})
    print('Final fit',m['features'],m['modulus'],stats,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dir',type=Path,default=D/'max/out')
    p.add_argument('--width',type=int,default=2560)
    p.add_argument('--cycles',type=int,default=22)
    p.add_argument('--polish',type=int,default=7)
    p.add_argument('--bits',type=int,choices=(2,3,4),default=3)
    p.add_argument('--seed',type=int,default=351040)
    p.add_argument('--threads',type=int,default=3)
    p.add_argument('--device',default='cuda' if torch.cuda.is_available() else 'cpu')
    run(p.parse_args())
