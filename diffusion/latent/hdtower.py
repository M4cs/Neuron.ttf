"""Train ink and visibility distributions at native resolution from semantic controls.

At generation the two networks receive only categorical attributes and
regressed landmarks. They are lowered to a shared alphabet of uncertain
local conditions. No predicted ink or opacity is written to the font.
"""
import os
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
from detail import *
import torch
import torch.nn as nn
import torch.nn.functional as F
from fields import Field, OPTIONS
from joints import LandmarkNet, position, plan

def prepare(dest,source=SOURCE,hr=HR):
    dest.mkdir(parents=True,exist_ok=True)
    m=get(source/'inputs.json')
    assert digest(source/'rows.jsonl')==m['selection']
    if source==SOURCE:
        assert m['selection']==EXPECTED['ledger'] and digest(hr/'scenes.u8')==EXPECTED['targets']
    rows=list(map(json.loads,(source/'rows.jsonl').read_bytes().splitlines()))
    with np.load(source/'targets.npz') as d:
        ids=d['ids'];tags=d['tags']
    assert np.array_equal(ids,np.flatnonzero([s['split']=='train' for s in rows]))
    shape=len(rows),128,192
    images=np.memmap(hr/'scenes.u8',mode='r',dtype='u1',shape=shape)
    masks=np.memmap(hr/'masks.u8',mode='r',dtype='u1',shape=shape)
    right=np.array([rows[i]['facing']=='right' for i in ids])
    with np.load(source/'joints.npz') as joints:
        np.savez_compressed(dest/'controls.npz',tags=tags,ids=ids,right=right,w=joints['w'],z=joints['z'],pts=joints['pts'])
    with (dest/'ink.u8').open('wb') as ink,(dest/'sky.u8').open('wb') as sky:
        for n,i in enumerate(ids):
            r=rows[i]
            assert r['split']=='train'
            a=images[i];masks_i=masks[i]
            if right[n]:a=a[:,::-1];masks_i=masks_i[:,::-1]
            visible=(masks_i==1)|(masks_i==2)
            sky.write(np.where(visible,np.uint8(255),a).tobytes())
            x0,y0=m['centers'][r['action']]
            hx,hy=r['anchors']['hip']
            if right[n]:hx=95-hx
            y,x=np.where(visible)
            u=x+2*(x0-hx);v=y+2*(y0-hy)
            ok=(u>=0)&(u<192)&(v>=0)&(v<128)
            parts=np.zeros((128,192,2),dtype='u1');parts[:,:,0]=16
            parts[v[ok],u[ok],0]=a[y[ok],x[ok]]
            parts[v[ok],u[ok],1]=masks_i[y[ok],x[ok]]
            ink.write(parts.reshape(64,2,96,2,2).transpose(0,2,1,3,4).tobytes())
    meta={k:m[k] for k in ('centers','columns','vocab','selection')}
    meta.update(images=len(ids),controls=digest(dest/'controls.npz'),ink=digest(dest/'ink.u8'),
                sky=digest(dest/'sky.u8'),target=digest(hr/'scenes.u8'),mask=digest(hr/'masks.u8'))
    put(dest/'settings.json',meta)
    print('Registered training rows',len(ids),flush=True)

def state(model,path):
    with np.load(path) as f:
        model.load_state_dict({name:torch.from_numpy(v) for name,v in f.items()})

def create(m,task,warm=None):
    if task=='figure':
        if 'carPaint' in m['vocab']:
            from castnet import Character
            assert not warm
            return Character(m)
        net=LandmarkNet(m)
        if warm:state(net,warm/'figure.npz')
        old=net.head[-1]
        out=nn.Linear(64,4*19)
        if warm:
            with torch.no_grad():
                out.weight.copy_(old.weight.repeat(4,1));out.bias.copy_(old.bias.repeat(4))
        net.head[-1]=out
    else:
        net=Field([len(m['vocab'][k]) for k in OPTIONS['world']],16)
        if warm:state(net,warm/'world.npz')
        old=net.out[-2]
        out=nn.Conv2d(64,16*16,1)
        if warm:
            def repeat(t):
                return t.reshape(16,2,2,-1).repeat_interleave(2,1).repeat_interleave(2,2).reshape(256,-1)
            with torch.no_grad():
                out.weight.copy_(repeat(old.weight).reshape(out.weight.shape));out.bias.copy_(repeat(old.bias).flatten())
        net.out[-2]=out
        net.out[-1]=nn.PixelShuffle(4)
        net.cols=[m['columns'].index(k) for k in OPTIONS['world']]
        if task=='street':
            # Reading/driving and keyboard/guitar can share a pose label
            # while requiring a different background. Add action as an
            # explicit variable, starting from the pose-only world tower.
            net.embed.append(nn.Embedding(len(m['vocab']['action']),16))
            net.cols.append(m['columns'].index('action'))
            layer=net.condition[0]
            net.condition[0]=nn.Linear(layer.in_features+16,layer.out_features)
    return net

def train(dest,a):
    torch.manual_seed(a.seed);torch.set_num_threads(1)
    device=a.device;task=a.task
    m=get(dest/'settings.json')
    assert digest(dest/'controls.npz')==m['controls']
    if not a.cold:assert m['selection']==EXPECTED['ledger']
    with np.load(dest/'controls.npz') as z:
        labels=torch.tensor(z['tags'],dtype=torch.long,device=device)
        points=torch.tensor(z['pts'],dtype=torch.long,device=device)
    kind='ink' if task=='figure' else 'sky'
    assert digest(dest/(kind+'.u8'))==m[kind]
    net=create(m,task,None if a.cold else SOURCE)
    if task=='street':
        assert a.cold and 'carPaint' in m['vocab']
        with np.load(dest/'world.npz') as w:
            base=dict(net.state_dict())
            for key,v in w.items():
                if key=='condition.0.weight':
                    base[key].zero_()
                    base[key][:,:v.shape[1]]=torch.from_numpy(v)
                else:
                    base[key]=torch.from_numpy(v)
            net.load_state_dict(base)
    if device=='cuda':
        torch.backends.cuda.matmul.allow_tf32=True
        torch.backends.cudnn.allow_tf32=True
    tags=labels[:,net.cols]
    target=torch.tensor(np.fromfile(dest/(kind+'.u8'),dtype='u1'),device=device)
    if task=='figure':
        net.to(device)
        target=target.reshape(-1,4,2)
        batch=a.batch or 24576;lr=a.lr or (.006 if a.cold else .0024)
    else:
        net.to(device=device,memory_format=torch.channels_last)
        target=target.reshape(-1,128,192)
        batch=a.batch or 40;lr=a.lr or (.002 if a.cold else .0012)
    opt=torch.optim.AdamW(net.parameters(),lr=lr,weight_decay=.012,fused=device=='cuda')
    scheduler=torch.optim.lr_scheduler.CosineAnnealingLR(opt,a.updates,eta_min=lr*.05)
    start=time.time();hist=[]
    for k in range(1,a.updates+1):
        ix=torch.randint(len(target),(batch,),device=device)
        obs=target[ix].long()
        opt.zero_grad(set_to_none=True)
        with torch.autocast('cuda',dtype=torch.bfloat16,enabled=device=='cuda'):
            if task=='figure':
                image=ix//6144
                h=net(position(ix%96,ix//96%64),points[image],tags[image]).reshape(-1,19)
                ink,role=obs.reshape(-1,2).unbind(1)
                inkLoss=F.cross_entropy(h[:,:16],ink,ignore_index=16,reduction='none')
                roleLoss=F.cross_entropy(h[:,16:],role,reduction='none')
                weight=1.+.48*(role==2).float()
                loss=(inkLoss*weight).sum()/((role!=0)*weight).sum().clamp_min(1)+1.8*(roleLoss*weight).mean()
            else:
                h=net(tags[ix])
                loss=F.cross_entropy(h,obs,ignore_index=255)
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(),3.)
        opt.step();scheduler.step()
        if k in (1,a.updates) or k%500==0:
            doc=dict(step=k,loss=float(loss.detach()))
            assert np.isfinite(doc['loss'])
            with torch.no_grad():
                if task=='figure':
                    valid=role>0
                    doc['inkAccuracy']=float((h[:,:16].argmax(1)[valid]==ink[valid]).float().mean())
                    pred=h[:,16:].argmax(1)
                    for label,agree,guess in [('IoU',valid,pred>0),('propIoU',role==2,pred==2)]:
                        doc[label]=float((agree&guess).sum()/(agree|guess).sum().clamp_min(1))
                else:
                    doc['inkAccuracy']=float((h.argmax(1)==obs).sum()/(obs!=255).sum())
            print(task,doc,round(time.time()-start,2),flush=True);hist.append(doc)
        if k in (a.updates//2,a.updates):
            output=dest/(task+'.npz')
            np.savez_compressed(output,**{name:w.detach().cpu().numpy() for name,w in net.state_dict().items()})
            put(dest/(task+'.json'),dict(steps=k,seed=a.seed,warmStart=digest(dest/'world.npz') if task=='street' else None if a.cold else digest(SOURCE/(task+'.npz')),
                batch=batch,lr=lr,parameters=sum(w.numel() for w in net.parameters()),settings=digest(dest/'settings.json'),
                checkpoint=digest(output),torch=str(torch.__version__),trainingBatches=hist))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('task',choices=['prepare','figure','world','street'])
    p.add_argument('--name',default='scene')
    p.add_argument('--updates',type=int,default=8500)
    p.add_argument('--seed',type=int,default=4812)
    p.add_argument('--device',default='cuda')
    p.add_argument('--lr',type=float)
    p.add_argument('--batch',type=int)
    p.add_argument('--cold',action='store_true')
    a=p.parse_args()
    if a.task=='prepare':prepare(OUT/a.name)
    else:train(OUT/a.name,a)
