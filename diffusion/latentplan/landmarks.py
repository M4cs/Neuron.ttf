"""Offline observer trained to locate eye and hands. Never consulted by a font or planner."""
from core import np,ROOT,FIT,load,load_npz,save,records,sha,check
import torch, argparse,time
from torch import nn
from torch.nn import functional as F
torch.set_num_threads(1)
KEYS=["eye","nearGrip","farGrip"]
def positions(rows):
    return np.array([[r["anchors"][k] for k in KEYS] for r in rows],dtype=np.int64)

def stage(a,b,stride):
    return nn.Sequential(nn.Conv2d(a,b,3,stride=stride,padding=1,bias=False),nn.BatchNorm2d(b),nn.SiLU(),
                         nn.Conv2d(b,b,3,padding=1,bias=False),nn.BatchNorm2d(b),nn.SiLU())
class Tracker(nn.Module):
    def __init__(self):
        super().__init__()
        self.embed=nn.Embedding(16,8)
        self.start=stage(8,16,1)
        self.down1=stage(16,24,2)
        self.down2=stage(24,32,2)
        self.down3=stage(32,48,2)
        self.up2=stage(80,32,1)
        self.up1=stage(56,24,1)
        self.up0=stage(40,16,1)
        self.out=nn.Conv2d(16,3,1)
    def forward(self,x):
        p=self.start(self.embed(x).permute(0,3,1,2))
        q=self.down1(p)
        t=self.down2(q)
        u=self.down3(t)
        def join(a,b):
            return torch.cat([a,F.interpolate(b,scale_factor=2)],dim=1)
        y=self.up2(join(t,u))
        y=self.up1(join(q,y))
        return self.out(self.up0(join(p,y))).flatten(2)
    @torch.no_grad()
    def locate(self,images):
        dev=next(self.parameters()).device
        result=[]
        for i in range(0,len(images),32):
            q=self(torch.tensor(images[i:i+32],device=dev,dtype=torch.int)).argmax(2).cpu().numpy()
            result.append(np.stack([q%96,q//96],-1))
        return np.concatenate(result)
def restore():
    spec=load(ROOT/"observer.json")
    check(ROOT/"observer.npz",spec["weights"])
    net=Tracker().to(memory_format=torch.channels_last)
    net.load_state_dict({k:torch.from_numpy(v) for k,v in load_npz(ROOT/"observer.npz").items()})
    return net.eval()

def run(device):
    if device=="cuda":
        torch.cuda.set_per_process_memory_fraction(.13)
        torch.backends.cudnn.allow_tf32=True
    rows,train,images,_=records()
    seed=26487
    torch.manual_seed(seed)
    selected=np.flatnonzero(train)
    x=torch.as_tensor(images[selected],device=device,dtype=torch.int)
    p=positions([rows[i] for i in selected])
    y=torch.tensor(p[:,:,1]*96+p[:,:,0],device=device,dtype=torch.long)
    model=Tracker().to(device=device,memory_format=torch.channels_last)
    steps,batch=2400,40
    opt=torch.optim.AdamW(model.parameters(),lr=.003,weight_decay=.012)
    lr=torch.optim.lr_scheduler.CosineAnnealingLR(opt,steps,eta_min=.00012)
    history=[]
    t0=time.perf_counter()
    for k in range(1,steps+1):
        ix=torch.randint(len(selected),(batch,),device=device)
        pred=model(x[ix])
        loss=F.cross_entropy(pred.flatten(0,1),y[ix].flatten())
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
        lr.step()
        if k==1 or not k%400:
            row=dict(update=k,loss=float(loss.detach()),batchHits=(pred.argmax(2)==y[ix]).float().mean(0).tolist())
            print(row,round(time.perf_counter()-t0,1),flush=True)
            history.append(row)
    np.savez_compressed(ROOT/"observer.npz",**{k:v.cpu().numpy() for k,v in model.state_dict().items()})
    model.eval()
    ids=np.flatnonzero(~train)
    truth=positions([rows[i] for i in ids])
    fit=model.locate(images[ids])
    error=np.abs(truth-fit)
    report=dict(selection=load(FIT/"inputs.json")["selection"],keys=KEYS,weights=sha(ROOT/"observer.npz"),
        seed=seed,steps=steps,batch=batch,torch=str(torch.__version__),device=device,history=history,
        test=len(ids),mae=error.mean((0,2)).tolist(),exact=(error.max(2)==0).mean(0).tolist(),
        withinOne=(error.max(2)<=1).mean(0).tolist(),maxReserved=int(torch.cuda.max_memory_reserved()) if device=="cuda" else 0)
    save(ROOT/"observer.json",report)
    print(report["mae"],report["exact"],report["withinOne"],flush=True)
if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--device",default="cuda" if torch.cuda.is_available() else "cpu")
    run(cli.parse_args().device)
