"""Measure how much information is preserved when the numerical teacher must use fixed output labels."""
from ctxquads import QUAD
from ctxsignal import *
from ctxroute import nearest

def teacher(code,pal):
    torch.set_num_threads(1);torch.set_num_interop_threads(1)
    base=np.load(CTX/'linear.npz')['cross'].astype('f4')[:61]
    colors=torch.from_numpy(pal[code].reshape(K,12).astype('f4')-100)
    weight=torch.from_numpy(base[1:])
    bias=torch.from_numpy(base[0]*28+100)
    net=nn.Sequential(nn.Linear(63,96),nn.SiLU(),nn.Linear(96,64),nn.SiLU(),nn.Linear(64,48))
    assert filehash(CTX/'signal.pt')==read(CTX/'signal.json')['checkpoint']
    net.load_state_dict(torch.load(CTX/'signal.pt',weights_only=True,map_location='cpu'));net.eval()
    @torch.no_grad()
    def apply(x):
        rgb=colors[torch.from_numpy(x[:,:5].astype('i4')).long()]
        baseline=rgb.flatten(1)@weight+bias
        mu=rgb[:,0].reshape(-1,4,3).mean(1)
        shift=rgb-mu.repeat(1,4)[:,None]
        f=torch.cat([mu/80,shift.flatten(1)/40],1)
        return (baseline+net(f)*16).clamp(0,255).numpy()
    return apply
def score():
    z,code,pal,mask,y=train()
    apply=teacher(code,pal)
    qp=np.load(CTX/'qdict.npz')['table']
    d=pal[np.load(CTX/'centers.npy')].reshape(K,48).astype('f4')
    q=pal[qp].reshape(K,12)
    qq=cKDTree(q)
    positions=0;quaderror=0;raw=0;px=[];truth=[]
    for j,(a,b)in enumerate(batch(z,mask,y,False)):
        x=a[j%8::8];target=b[j%8::8]
        pred=apply(x)
        idx=qq.query(pred[:,QUAD].reshape(-1,12))[1]
        err=np.square(q[idx].astype('i4')-target[:,QUAD].reshape(-1,12))
        positions+=len(pred);quaderror+=int(err.sum(dtype='i8'))
        raw+=float(np.square(pred-target).sum(dtype='f8'))
        px.append(pred);truth.append(target)
    n=positions*48
    assert abs(raw/n-read(CTX/'signal.json')['probeRaw'])<.001
    print('Teacher 2x2',quaderror/n,flush=True)
    x=np.concatenate(px)
    p,cert=nearest(x,d)
    tileerror=float(np.square(d[p]-np.concatenate(truth)).sum(dtype='f8'))/n
    result=dict(probe=positions,raw=raw/n,quadrants=quaderror/n,tiles=tileerror,tilesCertified=cert,
        quadrantTable=sha(qp),tileTable=filehash(CTX/'centers.npy'))
    put(CTX/'signal-vq.json',result)
    print(result,flush=True)
if __name__=='__main__': score()
