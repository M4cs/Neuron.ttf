"""Fit concept codes from the reviewed Ultra teacher, then freeze the field.

Each label has an aligned training illustration. This tests retention and
compositional use of known nouns. There is no unseen noun claim.
"""
from detail import *
import torch
from torch import nn
from torch.nn import functional as F
from collections import Counter
from PIL import Image
from pathlib import Path

SRC=ROOT.parent/'legacyteacher'
VALID='905d67a07f2d55c3cb1c18d75dcf85685f7c74c64856d49b292aba1e21042ed8'
MODEL=OUT/'vardata'/'nouns'
def intake():
    d=SRC/'out';info=get(d/'manifest.json')
    assert digest(d/'rows.jsonl')==info['rows'] and digest(d/'foreground.u8')==VALID==info['files']['foreground.u8']['sha256']
    rows=[json.loads(x) for x in (d/'rows.jsonl').read_bytes().splitlines()]
    assert [r['id'] for r in rows]==list(range(1091))
    return rows,np.fromfile(d/'foreground.u8','u1').reshape(1091,64,96),info
class Concept(nn.Module):
    """A 24 × 16 shared local feature lattice and a global noun vector."""
    def __init__(self,rows,depth=8):
        super().__init__()
        cats=sorted({r['category'] for r in rows})
        self.register_buffer('context',torch.tensor([cats.index(r['category']) for r in rows]))
        self.register_buffer('axis',torch.tensor([[i%48/24-1,i//48/16-1] for i in range(1536)]))
        self.register_buffer('cells',torch.tensor([i//96*24+(i%48)//2 for i in range(1536)]))
        self.register_buffer('side',torch.tensor([(i//48%2)*2+i%2 for i in range(1536)]))
        self.coarse=nn.Embedding(len(rows)*384,depth)
        self.label=nn.Embedding(len(rows),18)
        self.category=nn.Embedding(len(cats),8)
        self.corner=nn.Embedding(4,12)
        self.head=nn.Sequential(nn.Linear(40+depth,160),nn.SiLU(),nn.Linear(160,160),nn.SiLU(),
                                nn.Linear(160,128),nn.SiLU(),nn.Linear(128,68))
        for q in [self.coarse,self.label,self.category,self.corner]:nn.init.normal_(q.weight,std=.23)
    def forward(self,noun,pos):
        a=torch.cat([self.coarse(noun*384+self.cells[pos]),self.label(noun),self.category(self.context[noun]),
                     self.corner(self.side[pos]),self.axis[pos]],1)
        return self.head(a).view(-1,4,17)
@torch.no_grad()
def estimate(net,n,device):
    chunks=[]
    for ix in torch.arange(n,device=device).split(32):
        z=net(ix.repeat_interleave(1536),torch.arange(1536,device=device).repeat(len(ix)))
        chunks.append(z.view(-1,32,48,2,2,17).transpose(2,3).reshape(-1,64,96,17).float().softmax(-1).cpu())
    return torch.cat(chunks)
def load(device='cuda',d=MODEL):
    # A compiled run has no need for the aligned ground truth or encoder.
    doc=get(d/'noun.json')
    assert doc['checkpoint']==digest(d/'noun.npz')
    rows=get(d/'lexicon.json')
    net=Concept(rows,doc['depth']).to(device)
    with np.load(d/'noun.npz') as a:net.load_state_dict({k:torch.as_tensor(a[k]) for k in net.state_dict()})
    return rows,net.eval()
def train(steps=18000,depth=8,seed=6272,batch=32768,device='cuda',d=MODEL):
    if (d/'noun.json').is_file():
        assert get(d/'noun.json')['steps']==steps
        load(device,d)
        return
    d.mkdir(exist_ok=True,parents=True)
    rows,x,info=intake()
    items=[{k:r[k] for k in ['category','name','id','spellings','prompt','placement','family','sourceId']} for r in rows]
    put(d/'lexicon.json',items)
    torch.set_num_threads(1);torch.manual_seed(seed);torch.backends.cuda.matmul.allow_tf32=True
    net=Concept(items,depth).to(device)
    n=len(rows);y=torch.as_tensor(x,device=device,dtype=torch.uint8)
    target=y.view(n,32,2,48,2).transpose(2,3).reshape(-1,4)
    fg=torch.nonzero((target!=16).any(1),as_tuple=True)[0]
    num=sum(p.numel() for p in net.parameters())
    opt=torch.optim.AdamW(net.parameters(),lr=.006,weight_decay=.002,fused=True)
    lr=torch.optim.lr_scheduler.CosineAnnealingLR(opt,steps,eta_min=.00028)
    print('Concepts',n,'original noun supervision',num,'parameters',len(fg),'active tiles',flush=True)
    t=time.monotonic();history=[]
    for s in range(1,steps+1):
        i=torch.cat([torch.randint(len(target),(batch//2,),device=device),fg[torch.randint(len(fg),(batch//2,),device=device)]])
        opt.zero_grad(set_to_none=True)
        val=target[i].long()
        with torch.autocast('cuda',torch.bfloat16):
            pred=net(i//1536,i%1536)
            loss=F.cross_entropy(pred.flatten(0,1),val.flatten())
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(),3.)
        opt.step();lr.step()
        if s==1 or s%1000==0 or s==steps:
            sel=val<16
            history.append(dict(step=s,ce=float(loss.detach()),ink=float((pred.detach().argmax(-1)[sel]==val[sel]).float().mean())))
            print(history[-1],round(time.monotonic()-t,1),'s',flush=True)
    cost=time.monotonic()-t
    torch.backends.cuda.matmul.allow_tf32=False
    pred=estimate(net.eval(),n,device).argmax(-1).numpy().astype('u1')
    active=x<16;out=pred<16
    j=np.logical_and(active,out).sum((1,2))/np.logical_or(active,out).sum((1,2))
    hit=(pred==x)
    ratio=(hit&active).sum((1,2))/active.sum((1,2))
    scores=dict(accuracy=float(hit.mean()),ink=float(hit[active].mean()),worstInk=float(min(ratio)),mask=float(j.mean()),minMask=float(min(j)),
                unique=len(set(z.tobytes() for z in pred)))
    colors=np.array(info['palette']+[[255,237,188]],'u1')
    take=np.r_[np.argsort(ratio)[:8],np.random.default_rng(54).choice(n,24,replace=False)]
    pair=np.concatenate([x[take],pred[take]],axis=2).reshape(8,4,64,192).transpose(0,2,1,3).reshape(-1,768)
    Image.fromarray(colors[pair]).save(d/'retention.png')
    np.savez_compressed(d/'noun.npz',**{k:v.detach().cpu().numpy() for k,v in net.state_dict().items()})
    put(d/'noun.json',dict(role='fitted retention of known nouns, one source mode per concept',seed=seed,steps=steps,n=n,depth=depth,batch=batch,seconds=cost,params=num,supervision=VALID,
        counts=Counter(r['category'] for r in rows),fit=scores,history=history,checkpoint=digest(d/'noun.npz'),labels=digest(d/'lexicon.json')))
    print('Training set retention',scores,flush=True)
if __name__=='__main__':
    train()
