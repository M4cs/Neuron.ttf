"""Conditional distributions over the registered figure and environment.

These *training* networks are finite over the categorical inputs. Lowering
enumerates those inputs, pools calibration observations by uncertainty and
projects into the learned latent alphabet. The exported GSUB fields choose
distributions, never display colors or bypass the VQ decoder.
"""
from pathlib import Path
import os
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import argparse,math,time
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from codec import read,write,digest
OPTIONS={'actor':['actor','design','action','pose','color','gesture','outfit','wings','neckX','reach'],
         'world':['setting','light','pose','hipX','hipY','sunX','sunY','horizon']}
class Block(nn.Module):
    def __init__(self,prev,width,embedding):
        super().__init__()
        self.conv=nn.Conv2d(prev,width,3,padding=1)
        self.norm=nn.GroupNorm(8,width,affine=False)
        self.linear=nn.Linear(embedding,width*2)
        self.tune=nn.Sequential(nn.Conv2d(width,width,3,padding=1),nn.GroupNorm(8,width),nn.SiLU())
    def forward(self,h,conditioning):
        x=F.interpolate(h,scale_factor=2,mode='nearest')
        x=self.norm(self.conv(x))
        gain,bias=self.linear(conditioning).chunk(2,dim=1)
        x=F.silu(x*(1+gain[...,None,None])+bias[...,None,None])
        return x+self.tune(x)
class Field(nn.Module):
    def __init__(self,classes,out,scale=1):
        super().__init__()
        # Attribute embeddings plus position embeddings at each octave.
        self.embed=nn.ModuleList(nn.Embedding(n,16) for n in classes)
        self.condition=nn.Sequential(nn.Linear(16*len(classes),160),nn.SiLU(),nn.Linear(160,128),nn.SiLU())
        depth=[96,96,64,48]
        self.inp=nn.Linear(128,4*6*depth[0])
        self.grid=nn.ParameterList(nn.Parameter(torch.randn((1,k,4*2**i,6*2**i))*.25) for i,k in enumerate(depth))
        self.stages=nn.ModuleList([Block(depth[i],depth[i+1],128) for i in range(3)])
        self.out=nn.Sequential(nn.Conv2d(depth[-1],64,3,padding=1),nn.SiLU(),nn.Conv2d(64,out*4,1),nn.PixelShuffle(2))
    def forward(self,d):
        x=torch.cat([l(d[:,i]) for i,l in enumerate(self.embed)],1)
        e=self.condition(x)
        h=self.inp(e).reshape(len(d),-1,4,6)+self.grid[0]
        for i,block in enumerate(self.stages):h=block(h,e)+self.grid[i+1]
        return self.out(h)
def load(path,task):
    meta=read(path/'inputs.json')
    assert digest(path/'targets.npz')==meta['targets']
    data=dict(np.load(path/'targets.npz',allow_pickle=False))
    cols=OPTIONS[task];ids=[meta['columns'].index(c) for c in cols]
    table=data['tags'][:,ids].astype('int64')
    sizes=[len(meta['vocab'][f]) for f in cols]
    net=Field(sizes,19 if task=='actor' else 16)
    return net,table,data,meta
def fitted(path,task,device):
    net,table,data,meta=load(path,task)
    path=path/(task+'.npz')
    state={k:torch.from_numpy(v.copy()) for k,v in np.load(path,allow_pickle=False).items()}
    net.load_state_dict(state)
    return net.eval().to(device),table,data,meta
def lossfunc(task,logits,truth):
    if task=='world':return F.cross_entropy(logits,truth,ignore_index=255)
    actor,part=truth
    ce=F.cross_entropy(logits[:,:16],actor,ignore_index=16,reduction='none')
    mask=F.cross_entropy(logits[:,16:],part,reduction='none')
    weights=1.+(part==2).float()*.9
    return (ce*weights).sum()/((part!=0)*weights).sum()+2.*(mask*weights).mean()
def train(a):
    torch.manual_seed(a.seed);torch.set_num_threads(3)
    net,attrs,data,meta=load(a.dir,a.task)
    device=a.device
    if device=='cuda':
        torch.backends.cudnn.allow_tf32=True
        torch.backends.cuda.matmul.allow_tf32=True
    net.to(device=device,memory_format=torch.channels_last)
    ids=torch.tensor(attrs,device=device)
    if a.task=='actor':
        target=torch.tensor(np.stack((data['actors'],data['parts']),axis=1),device=device)
    else:
        target=torch.tensor(data['background'],device=device)
    optimizer=torch.optim.AdamW(net.parameters(),lr=.0022,fused=device=='cuda',weight_decay=.014)
    lr=torch.optim.lr_scheduler.CosineAnnealingLR(optimizer,a.updates,eta_min=.00014)
    history=[]
    start=time.time()
    for k in range(1,a.updates+1):
        idx=torch.randint(len(ids),(a.batch,),device=device)
        expected=target[idx].long()
        optimizer.zero_grad(set_to_none=True)
        with torch.autocast('cuda',dtype=torch.bfloat16,enabled=device=='cuda'):
            output=net(ids[idx])
            loss=lossfunc(a.task,output,expected.unbind(1) if a.task=='actor' else expected)
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(),4.)
        optimizer.step();lr.step()
        if k==1 or k==a.updates or k%250==0:
            with torch.no_grad():
                if a.task=='actor':
                    v=expected[:,1]>0
                    pred=output[:,16:].argmax(1)>0
                    acc=(expected[:,0][v]==output[:,:16].argmax(1)[v]).float().mean()
                    iou=(pred&v).sum()/(pred|v).sum()
                else:
                    v=expected!=255
                    acc=(expected[v]==output.argmax(1)[v]).float().mean()
                    iou=torch.tensor(0.)
                row=dict(step=k,loss=float(loss),trainAcc=float(acc),trainIoU=float(iou))
                print(a.task,row,round(time.time()-start,2),flush=True)
                history.append(row)
            if not math.isfinite(row['loss']):raise RuntimeError('Loss diverged')
        if k in {a.updates//2,a.updates}:
            np.savez_compressed(a.dir/(a.task+'.npz'),**{name:w.detach().cpu().numpy() for name,w in net.state_dict().items()})
            write(a.dir/(a.task+'.json'),dict(history=history,task=a.task,params=sum(v.numel() for v in net.parameters()),seed=a.seed,updates=a.updates,batch=a.batch,inputs=digest(a.dir/'inputs.json'),torch=str(torch.__version__),attributes=OPTIONS[a.task],checkpoint=digest(a.dir/(a.task+'.npz'))))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dir',type=Path)
    p.add_argument('task',choices=list(OPTIONS))
    p.add_argument('--device',default='cuda' if torch.cuda.is_available() else 'cpu')
    p.add_argument('--updates',type=int,default=5400)
    p.add_argument('--batch',type=int,default=48)
    p.add_argument('--seed',type=int,default=60184)
    train(p.parse_args())
