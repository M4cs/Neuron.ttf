"""A factorized learned figure field with low-dimensional posture controls.

The networks receive local coordinates in frames centered on their predicted
landmarks. The labels and two prop-slot correspondences are supervision,
not source art at inference. Body and gear have separate learned features.
A sparse distance basis is shared across all activities. The classifier
learns ink distributions and whether each point belongs to object or prop.
"""
from pathlib import Path
import os,json,time,argparse,math
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from codec import read,write,digest
from fields import OPTIONS
PARTS=['hip','eye','nearGrip','farGrip','nearFoot','farFoot','item0','item1','neck']
SLOTS={'fishing':['rodTip','float'],'reading':['bookSpine','bookSpine'],
       'playing guitar':['peg','soundhole'],'flying':['wingRoot','farWingRoot']}
ATTR=['actor','design','color','action','pose','wings','gesture','outfit','light']
def labels(path,m,rows):
    out=[]
    for i in rows:
        r=i
        assert r['split']=='train'
        an=r['anchors'].copy()
        act=r['action']
        ax,ay=m['centers'][act]
        hx,hy=an['hip']
        for j,key in enumerate(SLOTS[act]):an['item'+str(j)]=an[key]
        d=-1 if r['facing']=='right' else 1
        out.append([[ax+d*(an[k][0]-hx),ay+an[k][1]-hy] for k in PARTS])
    return np.array(out,dtype='int16')
def onehot(tags,m,cols):
    return np.column_stack([np.ones(len(tags)),*[np.eye(len(m['vocab'][key]))[tags[:,m['columns'].index(key)]] for key in cols]])
BODY=['design','action','pose','gesture','reach','neckX']
def regress(tags,m,pts):
    x=onehot(tags,m,BODY)
    y=pts.reshape(len(x),-1)
    w=np.linalg.solve(x.T@x+np.eye(x.shape[1])*.01,x.T@y)
    # Use a separate head by action for hands, feet and interacting props.
    z=[]
    for a,action in enumerate(m['vocab']['action']):
        idx=tags[:,m['columns'].index('action')]==a
        q=onehot(tags[idx],m,['gesture','reach','neckX'])
        y0=y[idx]
        z.append(np.linalg.solve(q.T@q+np.eye(q.shape[1])*.01,q.T@y0))
    return w,np.stack(z)
def plan(tags,m,w,z):
    xy=(onehot(tags,m,BODY)@w).reshape(len(tags),-1,2)
    h=onehot(tags,m,['gesture','reach','neckX'])
    v=z[tags[:,m['columns'].index('action')]]
    pred=np.einsum('na,nab->nb',h,v).reshape(len(tags),-1,2)
    pred[:,1]=xy[:,1]
    return np.rint(pred).astype('int16')
def prepare(path):
    m=read(path/'inputs.json')
    d=dict(np.load(path/'targets.npz'))
    rows=[json.loads(s) for s in (path/'rows.jsonl').read_text('utf-8').splitlines()]
    pts=labels(path,m,[rows[i] for i in d['ids']])
    w,z=regress(d['tags'],m,pts)
    out=plan(d['tags'],m,w,z)
    print('per-joint mean displacement',dict(zip(PARTS,np.linalg.norm(pts-out,axis=-1).mean(0).round(3).tolist())),flush=True)
    np.savez_compressed(path/'joints.npz',w=w,z=z,pts=pts)
    return m,d,pts
def position(x,y):
    return torch.stack([x,y],1)
def signed(a,b):
    # Generic projection onto an edge in the landmark graph. Do not
    # assign a color, radius or meaning to an edge here.
    u=a-b
    norm=u.square().sum(1).clamp_min(1.)
    t=(u*a).sum(1)/norm
    dist=(a[:,0]*u[:,1]-a[:,1]*u[:,0])*norm.rsqrt()
    return torch.stack([t.clamp(-1,2),dist.clamp(-4,4)/2,(dist.abs()+.5).reciprocal(),(t-.5).abs().clamp(0,2)],1)
class Local(nn.Module):
    def __init__(self,n,radius=24):
        super().__init__()
        self.s=2*radius+1
        self.emb=nn.Embedding(self.s**2+1,n)
    def forward(self,d):
        idx=d+self.s//2
        pos=idx[:,0]+self.s*idx[:,1]
        valid=(idx[:,0]>=0)&(idx[:,1]>=0)&(idx[:,0]<self.s)&(idx[:,1]<self.s)
        return self.emb(torch.where(valid,pos,self.s**2))
class LandmarkNet(nn.Module):
    def __init__(self,m):
        super().__init__()
        self.cols=[m['columns'].index(k) for k in ATTR]
        self.code=nn.ModuleList(nn.Embedding(len(m['vocab'][s]),8) for s in ATTR)
        # hip,eye,grips,feet,item endpoints,neck
        self.local=nn.ModuleList(Local(16,k) for k in [32,20,14,14,10,10,18,15,18])
        self.eye=nn.Sequential(nn.Linear(16+32,64),nn.SiLU(),nn.Linear(64,48),nn.SiLU())
        self.body=nn.Sequential(nn.Linear(16*6+8*7,96),nn.SiLU(),nn.Linear(96,64),nn.SiLU())
        self.gear=nn.Sequential(nn.Linear(16*4+8*5+12,80),nn.SiLU(),nn.Linear(80,48),nn.SiLU())
        self.head=nn.Sequential(nn.Linear(160,96),nn.SiLU(),nn.Linear(96,64),nn.SiLU(),nn.Linear(64,19))
    def forward(self,pos,points,attributes):
        t=pos[:,None,:]-points
        d=t.float()
        e=[layer(attributes[:,i]) for i,layer in enumerate(self.code)]
        actor,design,color,act,pose,wings,gesture,suit,light=e
        v=[l(t[:,i]) for i,l in enumerate(self.local)]
        face=self.eye(torch.cat([v[1],actor,design,color,act],1))
        body=self.body(torch.cat([v[0],v[8],v[2],v[3],v[4],v[5],actor,design,color,pose,gesture,suit,act],1))
        geo=[signed(d[:,i],d[:,j]) for i,j in [(3,6),(6,7),(3,2)]]
        prop=self.gear(torch.cat([*v[2:4],*v[6:8],act,wings,color,gesture,light,*geo],1))
        return self.head(torch.cat([face,body,prop],1))
def restore(path,m,device):
    network=LandmarkNet(m)
    state={k:torch.from_numpy(v.copy()) for k,v in np.load(path/'figure.npz').items()}
    network.load_state_dict(state)
    return network.eval().to(device)
def subpoints(m,tags,points,model,device):
    tags=torch.as_tensor(tags,dtype=torch.long,device=device)[:,model.cols]
    pts=torch.as_tensor(points,dtype=torch.long,device=device)
    indices=torch.arange(len(tags)*6144,device=device)
    vals=[]
    for ix in indices.split(65536):
        image=ix//6144
        pos=position(ix%96,ix//96%64)
        vals.append(model(pos,pts[image],tags[image]))
    return torch.cat(vals).reshape(len(tags),64,96,19)
def train(a):
    torch.manual_seed(a.seed);torch.set_num_threads(3)
    if a.device=='cuda':torch.backends.cuda.matmul.allow_tf32=True
    m,d,points=prepare(a.path)
    net=LandmarkNet(m).to(a.device)
    pts=torch.tensor(points,dtype=torch.long,device=a.device)
    tags=torch.tensor(d['tags'],dtype=torch.long,device=a.device)[:,net.cols]
    targets=torch.tensor(np.stack((d['actors'],d['parts']),axis=3).reshape(-1,2),device=a.device)
    optimizer=torch.optim.AdamW(net.parameters(),lr=.007,fused=a.device=='cuda')
    lr=torch.optim.lr_scheduler.CosineAnnealingLR(optimizer,a.updates,eta_min=.00042)
    start=time.time()
    history=[]
    for k in range(1,a.updates+1):
        ix=torch.randint(len(targets),(a.batch,),device=a.device)
        image=ix//6144
        expected,part=targets[ix].long().unbind(1)
        pos=position(ix%96,ix//96%64)
        optimizer.zero_grad(set_to_none=True)
        with torch.autocast('cuda',dtype=torch.bfloat16,enabled=a.device=='cuda'):
            logits=net(pos,pts[image],tags[image])
            ink=F.cross_entropy(logits[:,:16],expected,ignore_index=16,reduction='none')
            obj=F.cross_entropy(logits[:,16:],part,reduction='none')
            weight=1.+(part==2).float()*.45
            loss=(ink*weight).sum()/((part>0)*weight).sum().clamp_min(1)+1.8*(obj*weight).mean()
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(),3.)
        optimizer.step();lr.step()
        if k in [1,a.updates] or k%500==0:
            with torch.no_grad():
                doc=dict(step=k,loss=float(loss))
                fg=part>0;pred=logits[:,16:].argmax(1)
                doc['trainAcc']=float((logits[:,:16].argmax(1)[fg]==expected[fg]).float().mean())
                for label,obs,out in [('trainMask',fg,pred>0),('trainProp',part==2,pred==2)]:
                    doc[label]=float((obs&out).sum()/(obs|out).sum().clamp_min(1))
                assert math.isfinite(doc['loss'])
                print(doc,round(time.time()-start,2),flush=True);history.append(doc)
        if k in [a.updates//2,a.updates]:
            np.savez_compressed(a.path/'figure.npz',**{name:w.detach().cpu().numpy() for name,w in net.state_dict().items()})
            write(a.path/'figure.json',dict(history=history,params=sum(v.numel() for v in net.parameters()),seed=a.seed,updates=a.updates,batch=a.batch,inputs=digest(a.path/'inputs.json'),torch=str(torch.__version__),attributes=ATTR,checkpoint=digest(a.path/'figure.npz'),points=digest(a.path/'joints.npz')))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('path',type=Path);p.add_argument('--device',default='cuda' if torch.cuda.is_available() else 'cpu')
    p.add_argument('--batch',type=int,default=24576);p.add_argument('--updates',type=int,default=15000)
    p.add_argument('--seed',type=int,default=3341)
    train(p.parse_args())
