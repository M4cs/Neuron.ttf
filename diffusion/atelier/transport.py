"""Fit a cross-character latent coordinate transform from paired observations.

Only 12 paired actors enter fitting and validation. The font reads one inverse
map of a reference lattice. It never receives the source observation arrays.
"""
import argparse, base64, json, hashlib, sys
from pathlib import Path
import numpy as np
import torch
from torch.nn import functional as F

DIR=Path(__file__).resolve().parent
N=84
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def write(path,value):
    path.write_bytes((json.dumps(value,sort_keys=True,separators=(',',':'))+'\n').encode())
def read(path):
    return json.loads(path.read_bytes())

def paired(split,device):
    pairs={}
    for row in read(DIR/'observations.json'):
        if row['split']!=split or row['pose']=='standing':continue
        t=np.frombuffer(base64.b64decode(row['rgba']),dtype='uint8').reshape(N,N,4)
        pairs.setdefault(row['actor'],{})[row['pose']]=t
    def batch(key):
        tensor=torch.tensor(np.stack([q[key] for q in pairs.values()]),device=device,dtype=torch.float32).permute(0,3,1,2)/255
        return torch.cat((tensor[:,:3]*tensor[:,3:],tensor[:,3:]*1.65),dim=1)
    return list(pairs),batch('working'),batch('seated')

def lattice(device):
    x=torch.arange(N,dtype=torch.float32,device=device)+.5-N/2
    y,x=torch.meshgrid(x,x,indexing='ij')
    return torch.stack((x,y),-1)[None]

def sample(src,field):
    return F.grid_sample(src,(field*2/N).expand(len(src),-1,-1,-1),align_corners=False)

def observations(src,dst,n):
    if n!=1:
        src=F.avg_pool2d(src,n,1,n//2,count_include_pad=False)
        dst=F.avg_pool2d(dst,n,1,n//2,count_include_pad=False)
    return src,dst

def costs(src,dst,field):
    pred=sample(src,field)
    err=(pred-dst).square()
    return (err[:,:3].mean()+err[:,3:].mean()*.55)

def metrics(src,dst,field):
    pred=sample(src,field)
    alpha=pred[:,3]>.825
    truth=dst[:,3]>.825
    iou=(alpha&truth).sum((1,2))/(alpha|truth).sum((1,2))
    mae=(pred[:,:3]-dst[:,:3]).abs().mean((1,2,3))
    return [[round(float(k),6) for k in arr] for arr in torch.stack((iou,mae),-1).detach().cpu().tolist()]

def fit_affine(src,dst):
    base=lattice(src.device)
    x=torch.cat((base/(N/2),torch.ones_like(base[:,:,:,:1])),3)
    a=torch.zeros(3,2,device=src.device,requires_grad=True)
    for n,steps,rate in [(15,84,.6),(7,70,.22),(3,48,.09),(1,40,.045)]:
        opt=torch.optim.Adam([a],lr=rate)
        s,t=observations(src,dst,n)
        for _ in range(steps):
            field=base+x@a
            loss=costs(s,t,field)+a.square().mean()*.000005
            opt.zero_grad()
            loss.backward()
            opt.step()
    return (base+x@a).detach()

def regularize(displacement):
    dx=displacement[:,:,1:]-displacement[:,:,:-1]
    dy=displacement[:,1:]-displacement[:,:-1]
    a,b=dx[:,:-1].unbind(-1)
    c,d=dy[:,:,:-1].unbind(-1)
    det=(1+a)*(1+d)-b*c
    smooth=dx.square().mean()+dy.square().mean()
    bend=(dx[:,:,1:]-dx[:,:,:-1]).square().mean()+(dy[:,1:]-dy[:,:-1]).square().mean()
    fold=torch.relu(.31-det).square().mean()
    return .003*smooth+.035*bend+.12*fold

def fit(src,dst,initial,weight,detail):
    grid=lattice(src.device)
    field=initial
    for k,n,steps,rate in [(4,13,120,.68),(6,9,115,.48),(9,7,96,.33),(13,5,85,.28),(18,3,70,.17),(25,1,56,.11)]:
        if k>detail: break
        offsets=torch.zeros(1,2,k,k,requires_grad=True,device=src.device)
        opt=torch.optim.Adam([offsets],lr=rate)
        s,t=observations(src,dst,n)
        for i in range(steps):
            delta=F.interpolate(offsets,size=N,mode='bicubic',align_corners=False).permute(0,2,3,1)
            loss=costs(s,t,field+delta)+weight*regularize(field+delta-grid)
            opt.zero_grad()
            loss.backward()
            opt.step()
        field=(field+delta).detach()
    return field

def encode(field):
    off=((field-lattice(field.device))*256).round().cpu().numpy()
    assert abs(off).max()<32767
    return base64.b64encode(off.astype('<i2').tobytes()).decode('ascii')
def decode(row,device):
    v=np.frombuffer(base64.b64decode(row),'<i2').reshape(1,N,N,2)
    return lattice(device)+torch.tensor(v,dtype=torch.float32,device=device)/256

def validate(names,s,t):
    settings=[(.25,18),(1.,13),(1.,25),(3.,18)]
    results={str(opt):[] for opt in settings}
    for i in range(4):
        val=np.arange(i*3,(i+1)*3)
        train=np.setdiff1d(np.arange(12),val)
        aff=fit_affine(s[train],t[train])
        for opt in settings:
            coords=fit(s[train],t[train],aff,*opt)
            values=metrics(s[val],t[val],coords)
            results[str(opt)].extend(values)
            print('Validation',i,opt,'IoU and MAE',np.array(values).mean(0).round(5).tolist(),flush=True)
    score=lambda opt:np.mean([i-1.5*e for i,e in results[str(opt)]])
    best=max(settings,key=score)
    return best,results

def summarize(names,s,t,fields):
    output={}
    for method,field in fields.items():
        values=metrics(s,t,field)
        output[method]=dict(zip(names,values))
        avg=np.mean(values,axis=0).round(6).tolist()
        print(method,'mean IoU & MAE',avg,flush=True)
    return output

def run(a):
    torch.set_num_threads(3)
    torch.backends.cuda.matmul.allow_tf32=False
    if a.task=='test':
        assert digest(DIR/'transport.py')==read(DIR/'freeze.json')['trainer']
        assert digest(DIR/'motion.json')==read(DIR/'freeze.json')['model']
        names,s,t=paired('test',a.device)
        assert names==['toad','panda','bear','pig']
        coords={k:decode(x,a.device) for k,x in read(DIR/'motion.json')['fields'].items()}
        out=summarize(names,s,t,{'working':lattice(a.device),**coords})
        print(json.dumps(out))
        write(DIR/'evaluation.json',out)
        return
    names,s,t=paired('train',a.device)
    assert len(names)==12 and not set(names)&set('toad panda bear pig'.split())
    print('Paired training actors',names,flush=True)
    settings,cv=validate(names,s,t) if a.task=='train' else ((1.,18),{})
    affine=fit_affine(s,t)
    field=fit(s,t,affine,*settings)
    print('Selected',settings,flush=True)
    result=summarize(names,s,t,{'working':lattice(a.device),'affine':affine,'learned':field})
    filename='motion.json' if a.task=='train' else 'pilot.json'
    write(DIR/filename,dict(size=N,units=256,fields=dict(affine=encode(affine),learned=encode(field))))
    if a.task=='train':
        write(DIR/'training.json',dict(settings=settings,folds=cv,fit=result,names=names))
        write(DIR/'freeze.json',dict(trainer=digest(DIR/'transport.py'),observations=digest(DIR/'observations.json'),model=digest(DIR/filename),plan=digest(DIR/'study.md')))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('task',choices=['pilot','train','test'])
    p.add_argument('--device',default='cuda' if torch.cuda.is_available() else 'cpu')
    run(p.parse_args())
