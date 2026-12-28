"""A learned palette-independent head prior for transferring Cast anatomy."""
from detail import *
import torch,torch.nn as nn
import torch.nn.functional as F
from skyvae import parameters
FACE=OUT/'uniface'
class Profile(nn.Module):
    def __init__(self,n):
        super().__init__()
        self.location=nn.Embedding(48*48,32)
        self.design=nn.Embedding(n,12)
        self.gaze=nn.Embedding(2,4)
        self.net=nn.Sequential(nn.Linear(48,96),nn.SiLU(),nn.Linear(96,96),nn.SiLU(),nn.Linear(96,88))
    def forward(self,xy,who,book):
        return self.net(torch.cat([self.location(xy),self.design(who),self.gaze(book)],-1)).view(-1,4,22)
def train(a):
    torch.set_num_threads(1);torch.manual_seed(601111)
    torch.backends.cuda.matmul.allow_tf32=True
    m=get(FACE/'roles.json')
    assert digest(FACE/'roles.u8')==m['paint'] and digest(OUT/'unibank/split.json')==m['split']
    z=np.fromfile(FACE/'roles.u8','u1').reshape(-1,48,2,48,2).transpose(0,1,3,2,4).reshape(-1,2304,4)
    labels=m['labels']
    vocab=sorted(set(r['design'] for r in labels))
    x=torch.tensor([[vocab.index(r['design']),r['book']] for r in labels],device=a.device)
    y=torch.tensor(z,device=a.device)
    net=Profile(len(vocab)).to(a.device)
    opt=torch.optim.AdamW(net.parameters(),lr=.005,weight_decay=.003,fused=a.device=='cuda')
    schedule=torch.optim.lr_scheduler.CosineAnnealingLR(opt,a.steps,eta_min=.0004)
    history=[]
    for step in range(a.steps):
        i=torch.randint(len(y),(a.batch,),device=a.device)
        p=torch.randint(2304,(a.batch,),device=a.device)
        pred=net(p,*x[i].T)
        target=y[i,p].long()
        loss=F.cross_entropy(pred.flatten(0,1),target.flatten())
        opt.zero_grad(set_to_none=True);loss.backward();opt.step();schedule.step()
        if step%400==0 or step+1==a.steps:
            hit=float((target==pred.argmax(-1))[target!=21].float().mean())
            history.append(dict(step=step+1,trainForeground=hit,ce=float(loss.detach())))
            print(history[-1],flush=True)
    np.savez_compressed(FACE/'face.npz',**parameters(net))
    put(FACE/'face.json',dict(seed=601111,steps=a.steps,batch=a.batch,labels=digest(FACE/'roles.json'),vocab=vocab,
        tones=m['tones'],history=history,sha=digest(FACE/'face.npz'),examples=len(labels),scope='Fit split only. Independent diagnostic of anatomical hue reuse.'))
class Head:
    def __init__(self,device):
        m=self.m=get(FACE/'face.json')
        assert digest(FACE/'face.npz')==m['sha']
        self.device=device
        self.net=Profile(len(m['vocab']))
        with np.load(FACE/'face.npz') as a:self.net.load_state_dict({k:torch.as_tensor(v) for k,v in a.items()})
        self.net=self.net.eval().to(device)
        self.x=torch.arange(96,device=device)[None,None,:]
        self.y=torch.arange(64,device=device)[None,:,None]
    @torch.no_grad()
    def infer(self,rows):
        m=self.m;dev=self.device;n=len(rows)
        def col(k):return torch.tensor([r[k] for r in rows],device=dev)[:,None,None]
        i=torch.arange(n,device=dev)[:,None,None].expand(-1,64,96)
        x=self.x-col('cx')-col('hx')+24
        y=self.y-col('cy')-col('hy')+24
        valid=(x>=0)&(x<48)&(y>=0)&(y<48)
        z=(y*48+x).clamp(0,2303)
        who=torch.tensor([m['vocab'].index(r['profile']) for r in rows],device=dev)
        # New cycling prompts draw the learned non-reading gaze.
        logits=self.net(z.flatten(),who[i.flatten()],torch.zeros_like(z.flatten()))
        pigment=torch.tensor([list(range(16))+m['tones'][r['color']]+[r['eyeColor'],16] for r in rows],device=dev)
        prob=logits.softmax(-1)
        colors=prob.new_zeros(len(prob),4,17)
        colors.scatter_add_(-1,pigment[i.flatten()][:,None].expand_as(prob),prob)
        out=colors.view(n,64,96,4,17)
        out=torch.where(valid[...,None,None],out,torch.eye(17,device=dev)[16])
        return out.view(n,64,96,2,2,17).transpose(2,3).reshape(n,128,192,17).clamp_min(1.e-12).log()
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--device',default='cuda')
    p.add_argument('--steps',type=int,default=3600)
    p.add_argument('--batch',type=int,default=16384)
    train(p.parse_args())
