"""Offline distillation of spatial object features against independently drawn items.
One shared patch decoder. Predict from noun and design IDs, never from a target at launch.
"""
from varfine import *
from torch import nn
from torch.nn import functional as F
import varsnacks
def aligned():
    vocab,net=vs.load()
    result=vs.estimate(net,len(vocab),DEVICE)
    out=torch.full((len(vocab),48,48),16,dtype=torch.long)
    for i,a in enumerate(result):
        y,x=torch.where(a[...,16]<.5)
        src=a[y.min():y.max()+1,x.min():x.max()+1]
        h,w=src.shape[:2]
        ratio=min(39/w,39/h)
        r,c=round(h*ratio),round(w*ratio)
        obj=F.interpolate(src.permute(2,0,1)[None],(r,c),mode='bilinear',align_corners=False)[0]
        out[i,24-r//2:24-r//2+r,24-c//2:24-c//2+c]=obj.argmax(0)
    return out.numpy().astype('u1')
def corpus_prop(subset='train'):
    options={'pilot':True} if subset=='pilot' else ({'extended':True} if subset=='extended' else {})
    rows,x=varsnacks.load('train',**options)
    assert all(r['split']=='train' for r in rows)
    native={int(r['legacyId']) for r in rows}
    fallback=aligned()
    catalog=get(DATA/'nouns/lexicon.json')
    total=max(SIZE,1+max(native))
    catalog=catalog+[dict(category='things') for _ in range(total-SIZE)]
    meta=[dict(legacyId=i,layout=0,source='condition teacher') for i in range(SIZE) if i not in native]
    labels=[fallback[r['legacyId']] for r in meta]
    for r,y in zip(rows,x):
        meta.append(dict(legacyId=int(r['legacyId']),layout=int(r['layout']),source='original'))
        labels.append(y)
    meta=[dict(r,category=catalog[r['legacyId']]['category']) for r in meta]
    assert len(meta)==total+2*len(native)
    return meta,np.stack(labels)
class ObjectHead(nn.Module):
    def __init__(self,d):
        super().__init__()
        self.feature=nn.Embedding(576*len(d['items']),12)
        self.identity=nn.Embedding(max(SIZE,1+max(r['legacyId'] for r in d['items'])),16)
        self.group=nn.Embedding(len(d['categories']),8)
        self.corner=nn.Embedding(3,4)
        for h in [self.feature,self.identity,self.group,self.corner]:nn.init.normal_(h.weight,std=.21)
        self.decoder=nn.Sequential(nn.Linear(42,128),nn.SiLU(),nn.Linear(128,128),nn.SiLU(),nn.Linear(128,68))
        self.register_buffer('xy',torch.tensor([[(i%24-11.5)/12,(i//24-11.5)/12] for i in range(576)]))
        self.register_buffer('meta',torch.tensor([[r['legacyId'],d['categories'].index(r['category']),r['layout']] for r in d['items']]))
    def forward(self,idx):
        identity,cat,design=self.meta[idx//576].unbind(1)
        return self.decoder(torch.cat([self.feature(idx),self.identity(identity),self.group(cat),self.corner(design),self.xy[idx%576]],1)).view(-1,4,17)
def path_prop(key):
    assert re.fullmatch('[a-z0-9]+',key)
    return DATA/key
@torch.no_grad()
def predict_prop(key):
    d=path_prop(key)
    meta=get(d/'fit.json')
    assert meta['checkpoint']==digest(d/'teacher.npz')
    t=ObjectHead(meta)
    with np.load(d/'teacher.npz') as v:t.load_state_dict({k:torch.as_tensor(v[k]) for k in t.state_dict()})
    t=t.cuda().eval()
    p=torch.cat([t(z).argmax(-1).cpu() for z in torch.arange(len(meta['items'])*576,device=DEVICE).split(49152)])
    return meta['items'],p.view(-1,24,24,2,2).permute(0,1,3,2,4).reshape(-1,48,48).numpy().astype('u1')
def train(key,subset='train',steps=6000):
    torch.set_num_threads(1);torch.manual_seed(11479)
    torch.backends.cuda.matmul.allow_tf32=False
    out=path_prop(key);out.mkdir(exist_ok=True)
    assert not (out/'fit.json').exists()
    data,x=corpus_prop(subset)
    meta=dict(items=data,subset=subset,trainOnly=True,trainingHash=sha256(x).hexdigest(),seed=11479,rows=len(data),categories=sorted(set(r['category'] for r in data)),steps=steps)
    t=ObjectHead(meta).cuda()
    label=torch.tensor(x,device=DEVICE).view(-1,24,2,24,2).permute(0,1,3,2,4).reshape(-1,4)
    pos=torch.where((label!=16).any(-1))[0]
    opt=torch.optim.AdamW(t.parameters(),lr=.006,fused=True)
    schedule=torch.optim.lr_scheduler.CosineAnnealingLR(opt,steps,eta_min=.00025)
    start=time.perf_counter();history=[]
    for i in range(1,steps+1):
        ids=torch.randint(len(label),(16384,),device=DEVICE)
        ids[:8192]=pos[torch.randint(len(pos),(8192,),device=DEVICE)]
        opt.zero_grad(set_to_none=True)
        with torch.autocast('cuda',torch.bfloat16):
            y=t(ids)
            loss=F.cross_entropy(y.flatten(0,1),label[ids].flatten().long())
        loss.backward();opt.step();schedule.step()
        if i in (1,steps) or i%1000==0:
            h=dict(step=i,ce=float(loss.detach()),accuracy=float((y.detach().argmax(-1)==label[ids]).float().mean()))
            print(h,flush=True);history.append(h)
    np.savez_compressed(out/'teacher.npz',**{k:v.detach().cpu().numpy() for k,v in t.state_dict().items()})
    meta.update(history=history,seconds=time.perf_counter()-start,weights=sum(w.numel() for w in t.parameters()),checkpoint=digest(out/'teacher.npz'))
    put(out/'fit.json',meta)
    _,p=predict_prop(key)
    status=dict(visibleMatch=float((p[x<16]==x[x<16]).mean()),maskIoU=float(((x<16)&(p<16)).sum()/((x<16)|(p<16)).sum()),distinct=len(set(sha256(q).hexdigest() for q in p)),blank=int((p==16).all((1,2)).sum()))
    put(out/'scores.json',status)
    print(status,flush=True)
    assert status['blank']==0
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('key');ap.add_argument('--subset',default='train');ap.add_argument('--steps',type=int,default=6000)
    train(**vars(ap.parse_args()))
