"""Visual readout independent of the font compiler, plans and generator."""
from source import *
import torch
from torch import nn
from torch.nn import functional as F
torch.set_num_threads(1)
torch.set_num_interop_threads(1)
torch.manual_seed(18191)
torch.use_deterministic_algorithms(True)
class Detector(nn.Module):
    def __init__(self):
        super().__init__()
        self.net=nn.Sequential(
          nn.Conv2d(16,14,3,padding=1),nn.SiLU(),
          nn.Conv2d(14,18,3,padding=2,dilation=2),nn.SiLU(),
          nn.Conv2d(18,22,3,padding=3,dilation=3),nn.SiLU(),
          nn.Conv2d(22,18,3,padding=1),nn.SiLU(),
          nn.Conv2d(18,6,1))
    def forward(self,x):
        return self.net(F.one_hot(x.long(),16).float().permute(0,3,1,2))
def fit_detector(images,parts,contact,steps=750):
    x,y,c=[torch.from_numpy(v) for v in [images,parts,contact]]
    net=Detector()
    opt=torch.optim.AdamW(net.parameters(),lr=.0045)
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,steps,eta_min=.00035)
    history=[]
    weights=torch.tensor([.4,3.,4.,1.5,1.5])
    for i in range(steps):
        j=torch.randint(0,len(x),(10,))
        z=net(x[j])
        seg=F.cross_entropy(z[:,:5],y[j].long(),weight=weights)
        hit=F.binary_cross_entropy_with_logits(z[:,5],c[j].float(),pos_weight=torch.tensor(66.))
        loss=seg+hit*1.75
        opt.zero_grad(set_to_none=True);loss.backward();opt.step();sched.step()
        if i==0 or (i+1)%125==0:
            row=dict(step=i+1,crossEntropy=float(seg.item()),heatLoss=float(hit.item()))
            history.append(row);print(row,flush=True)
    return net,history
def features(images,role):
    # Fixed visual windows. Neither case receives an anchor or requested design.
    x=images[:,0:64,48:144] if role=='robot' else images[:,64:128,:]
    n,h,w=x.shape
    rgb=vc.PALETTE[x].astype(np.float32)/255.
    lum=rgb@np.array([.24,.62,.14],np.float32)
    gx=np.pad((x[:,:,1:]!=x[:,:,:-1]).astype(np.float32),((0,0),(0,0),(0,1)))
    gy=np.pad((x[:,1:]!=x[:,:-1]).astype(np.float32),((0,0),(0,1),(0,0)))
    masks=[(lum<.18).astype(np.float32),(lum>.68).astype(np.float32),lum,gx,gy]
    z=np.stack(masks,-1).reshape(n,h//4,4,w//4,4,len(masks)).mean((2,4))
    return z.reshape(n,-1)
def fit_recognition(x,y,role):
    u=features(x,role)
    avg=u.mean(0);u-=avg
    v=np.eye(4)[y]-.25
    a=u@u.T
    weights=u.T@np.linalg.solve(a+np.eye(len(u))*(.05*np.diag(a).mean()),v)
    return avg,weights.astype(np.float32)
def train():
    rows,groups=frozen()
    x,y,images,parts,hit=training(rows,groups)
    print('Images',x.shape,'labeled patches',images.shape,flush=True)
    params={}
    for n,role in enumerate(['robot','bike']):
        params[role+'_mean'],params[role+'_w']=fit_recognition(x,y[:,n],role)
    net,history=fit_detector(images,parts,hit)
    params.update({'detector_'+k:v.cpu().numpy() for k,v in net.state_dict().items()})
    np.savez_compressed(FIT/'weights.npz',**params)
    save(FIT/'train.json',dict(split=fingerprint(FIT/'split.json'),weights=fingerprint(FIT/'weights.npz'),
        seed=18191,torch=torch.__version__,device='cpu',threads=torch.get_num_threads(),
        steps=750,detectorParams=sum(int(p.numel()) for p in net.parameters()),
        sourceImages=len(x)//2,recognitionSamples=len(x),patches=len(images),history=history))
    print('Sealed CPU detector and class heads',flush=True)

class Probe:
    def __init__(self):
        report=get(FIT/'train.json')
        assert report['weights']==fingerprint(FIT/'weights.npz') and report['split']==fingerprint(FIT/'split.json')
        with np.load(FIT/'weights.npz') as f:self.weights={k:f[k] for k in f.files}
        self.net=Detector()
        self.net.load_state_dict({k:torch.from_numpy(self.weights['detector_'+k]) for k in self.net.state_dict()})
        self.net.eval()
    @torch.no_grad()
    def infer(self,images):
        # This boundary accepts only the finished indexed image.
        assert images.ndim==3 and images.shape[1:]==(128,192) and images.max()<16
        classes={}
        for role in ('robot','bike'):
            x=features(images,role)
            classes[role]=(x-self.weights[role+'_mean'])@self.weights[role+'_w']
        segments=[];heat=[]
        for start in range(0,len(images),8):
            z=self.net(torch.from_numpy(images[start:start+8]))
            segments.append(z[:,:5].argmax(1).byte().numpy())
            heat.append(z[:,5].sigmoid().numpy())
        return dict(**classes,parts=np.concatenate(segments),heat=np.concatenate(heat))

if __name__=='__main__':train()
