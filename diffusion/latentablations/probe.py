"""Independent offline measurement only. No probe result is fed back to the generator."""
from common import (np, HERE, FIT, load, save, sha, check, load_npz)
from records import records
import torch, time
from torch import nn
from torch.nn import functional as F
torch.set_num_threads(1)
LABELS=["actor","action","color","setting","light"]
def get_vocab():
    vocab=load(FIT/"inputs.json")["vocab"]
    return {k:vocab[k] for k in LABELS}
def labels(rows):
    vocab=get_vocab()
    return np.array([[vocab[k].index(r[k]) for k in LABELS] for r in rows])
def block(a,b):
    return nn.Sequential(nn.Conv2d(a,b,3,padding=1,stride=2,bias=False),
                         nn.BatchNorm2d(b),nn.SiLU(),
                         nn.Conv2d(b,b,3,padding=1,bias=False),nn.BatchNorm2d(b),nn.SiLU())
class Probe(nn.Module):
    def __init__(self):
        super().__init__()
        self.embed=nn.Embedding(16,8)
        self.c1,self.c2,self.c3,self.c4=block(8,16),block(16,24),block(24,32),block(32,48)
        self.classifier=nn.Sequential(nn.Flatten(),nn.Dropout(.2),nn.Linear(4*6*48,128),
                nn.SiLU(),nn.Linear(128,sum(map(len,get_vocab().values()))))
        self.decoder=nn.Sequential(nn.Conv2d(16+24+32,24,1),nn.SiLU(),
                                   nn.Conv2d(24,3*4,1),nn.PixelShuffle(2))
        self.sizes=[len(v) for v in get_vocab().values()]
    def forward(self,x):
        v=self.embed(x).permute(0,3,1,2)
        v=self.c1(v)
        a=F.avg_pool2d(v,2)
        s=self.c2(v)
        t=self.c3(s)
        logits=self.classifier(self.c4(t))
        cat=torch.cat([a,s,F.interpolate(t,scale_factor=2)],1)
        return logits.split(self.sizes,dim=1),self.decoder(cat)
    @torch.no_grad()
    def predict(self,x):
        results=[]
        for chunk in range(0,len(x),128):
            scores,parts=self(torch.as_tensor(x[chunk:chunk+128],dtype=torch.int32))
            results.append((np.column_stack([s.argmax(1).numpy() for s in scores]),
                            parts.argmax(1).byte().numpy()))
        return tuple(np.concatenate(v) for v in zip(*results))
def human_mask(mask):
    # Visible actor, visible gear and everything else, at the latent grid (2x2 majority).
    x=mask.reshape(-1,32,2,48,2)
    f=(x==1).sum((2,4))
    g=(x==2).sum((2,4))
    return np.stack([4-f-g,f,g],axis=1).argmax(1)
def reload():
    spec=load(HERE/"probe.json")
    check(HERE/"probe.npz",spec["checkpoint"])
    assert spec["selection"]==load(FIT/"inputs.json")["selection"]
    net=Probe().to(memory_format=torch.channels_last)
    net.load_state_dict({k:torch.from_numpy(v) for k,v in load_npz(HERE/"probe.npz").items()})
    return net.eval()
def train():
    seed=80043
    torch.manual_seed(seed)
    rows,train,images,masks=records()
    chosen=np.flatnonzero(train)
    x=torch.as_tensor(images[chosen],dtype=torch.int32)
    y=torch.from_numpy(labels([rows[i] for i in chosen])).long()
    mask=torch.from_numpy(human_mask(masks[chosen])).long()
    model=Probe().to(memory_format=torch.channels_last)
    updates,batch=2400,48
    opt=torch.optim.AdamW(model.parameters(),lr=.003,weight_decay=.01)
    lr=torch.optim.lr_scheduler.CosineAnnealingLR(opt,updates,eta_min=.00015)
    weights=torch.tensor([.45,1.5,2.5])
    start=time.perf_counter()
    history=[]
    for i in range(1,updates+1):
        ix=torch.randint(len(x),(batch,))
        logits,parts=model(x[ix])
        loss=sum(F.cross_entropy(a,b) for a,b in zip(logits,y[ix].T))+3*F.cross_entropy(parts,mask[ix],weight=weights)
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
        lr.step()
        if i==1 or i%300==0:
            with torch.no_grad():
                row=dict(update=i,loss=float(loss),batchTop1=[float((a.argmax(1)==b).float().mean()) for a,b in zip(logits,y[ix].T)])
                history.append(row)
                print(row,round(time.perf_counter()-start,2),flush=True)
    np.savez_compressed(HERE/"probe.npz",**{k:v.numpy() for k,v in model.state_dict().items()})
    save(HERE/"probe.json",dict(checkpoint=sha(HERE/"probe.npz"),selection=load(FIT/"inputs.json")["selection"],
         seed=seed,torch=str(torch.__version__),updates=updates,batch=batch,history=history))
if __name__=="__main__":
    train()
