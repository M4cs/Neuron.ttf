"""Learn light, body, head, arm, prop, and hand fields with different invariances.
All projected anchors come from regression over training joints.
No individual held frame, mask, source geometry or gesture raster at inference.
"""
from varverbs import *
from collections import defaultdict
import varverbs as trial
DIR=DATA/'roles'
LAYERS=[['aura','steam'],['tail'],['leg','farFoot','nearFoot','foot','farArm','coat','torso','scarf','metal','apron','strap','boot','arm'],
        ['head','fur','eye','beard','hat'],['nearArm'],['noodles','bowl','pot','cup','coffee','crystal','easel','canvas','paint','palette','brush','mouth','chopsticks'],
        ['farHand'],['nearHand','hand']]
P=len(LAYERS)
def design(rows):
    # Symbolic input only. Interactions between observed mouth offsets and the action
    # are estimable because mouth labels exist for every training action.
    mouth=defaultdict(list)
    for r in rows:
        t=r['anchors']
        mouth[r['design']].append(np.subtract(t['mouth'],t['face']))
    d=dict(mouth={k:np.median(v,0).tolist() for k,v in mouth.items()},
           vocab={k:sorted({r[k] or '-' for r in rows}) for k in ['actor','design','color','action','canvas']})
    x=regress(rows,d)
    pts=np.array([[r['anchors'][k] for k in ['face','hip','mouth','nearGrip','farGrip','nearElbow','farElbow']] for r in rows])
    B=np.linalg.lstsq(x,pts.reshape(len(x),-1),rcond=.00001)[0]
    d.update(B=B.tolist(),error=float(abs(np.rint(x@B).reshape(pts.shape)-pts).mean()))
    return d
def regress(rows,d):
    x=[]
    for r in rows:
        act=r['action'];j=d['vocab']['action'].index(act)
        e=np.eye(4)[j];g=np.eye(7)[r['gesture']]
        m=d['mouth'][r['design']]
        x.append([1,*e,*g,*m,*np.outer(g,e).flatten(),*np.outer(e,m).flatten()])
    return np.array(x)
def inputs(rows,d):
    u=np.rint(regress(rows,d)@np.array(d['B'])).astype(int).reshape(-1,7,2)
    points=[];factors=[]
    for row_,(face,hip,mouth,near,far,elbow,other) in zip(rows,u):
        a,b,c,v,t=[d['vocab'][k].index(row_[k] or '-')+1 for k in ['actor','design','color','action','canvas']]
        g=row_['gesture']+1
        z=mouth if row_['action']=='eating' else hip
        # Each layer ignores irrelevant attributes. These restrictions are an
        # inductive bias. Position, visibility and pigment are learned.
        points.append([[z,z,z],[hip,hip,hip],[hip,face,far],[face,face,face],[hip,elbow,near],[z,z,z],[far,far,far],[near,near,near]])
        factors.append([[0,0,0,v,g,0],[a,b,c,0,g,0],[a,0,c,v,g,0],[a,b,c,0,0,0],[a,0,c,v,g,0],[0,0,0,v,g,t],[a,0,c,0,0,0],[a,0,c,0,0,0]])
    return np.array(points),np.array(factors)
def collect():
    ds=wc.load();rr=[];x=[];y=[]
    for r in ds.rows:
        if r['split']!='train' or r['facing']!='left':continue
        rr.append(r);x.append(ds.idx[r['id']]);y.append(ds.parts[r['id']])
        if r['action']=='painting':
            q=dict(r,canvas='landscape' if r['canvas']=='wizard' else 'wizard')
            a,b,c=wc.render(q);rr.append(dict(q,anchors=c));x.append(a);y.append(b)
    roles={name:i+1 for i,names in enumerate(LAYERS) for name in names}
    lookup=np.array([roles.get(k,0) for k in wc.PLAN['parts']],dtype='u1')
    layer=lookup[np.stack(y)]
    obs=np.array(x)
    assert np.array_equal(layer==0,obs==16)
    assert sha256(obs.tobytes()).hexdigest()==get(trial.DIR/'plan.json')['data']
    return rr,obs,layer
class Anatomy(nn.Module):
    def __init__(self):
        super().__init__()
        self.register_buffer('pos',torch.tensor(np.stack(np.meshgrid(np.arange(96),np.arange(64)),2).reshape(-1,2),dtype=torch.int32))
        self.register_buffer('offsets',torch.arange(6,dtype=torch.int32)*16)
        self.grid=nn.Embedding(84*68*P,20)
        self.joint=nn.Embedding(2*46*46*P,8)
        self.profile=nn.Embedding(16*42*42,16)
        self.category=nn.Embedding(96,8)
        self.layer=nn.Embedding(P,12)
        self.read=nn.Sequential(nn.Linear(20+16+16+48+12+6,192),nn.SiLU(),nn.Linear(192,160),nn.SiLU(),nn.Linear(160,128),nn.SiLU(),nn.Linear(128,68))
        for e in [self.grid,self.joint,self.profile,self.layer,self.category]:nn.init.normal_(e.weight,std=.23)
    def forward(self,cell,layer,points,values):
        d=self.pos[cell,None]-points
        x,y=d.unbind(-1)
        q=self.grid((x[:,0]+44).clamp(0,83)+84*((y[:,0]+38).clamp(0,67)+68*layer))
        addr=(x+23).clamp(0,45)+46*(y+23).clamp(0,45)
        f=self.joint(addr[:,1]+46**2*layer)
        g=self.joint(addr[:,2]+46**2*(layer+P))
        h=self.profile((x[:,0]+21).clamp(0,41)+42*((y[:,0]+21).clamp(0,41)+42*values[:,1]))
        k=self.category(values+self.offsets).flatten(1)
        inp=torch.cat([q,f,g,h,k,self.layer(layer),(d.flatten(1).float()/18).clamp(-2,2)],1)
        return self.read(inp).reshape(-1,4,17)
def tensor(z):return torch.as_tensor(z,dtype=torch.int32,device='cuda')
class Figure:
    def __init__(self,d=DIR):
        self.d=get(d/'role.json')
        assert digest(d/'role.npz')==self.d['checkpoint']
        net=Anatomy()
        with np.load(d/'role.npz') as a:net.load_state_dict({k:torch.as_tensor(a[k]) for k in net.state_dict()})
        self.net=net.cuda().eval()
    @torch.no_grad()
    def layers(self,rows,subset=None):
        pt,f=map(tensor,inputs(rows,self.d))
        pos=torch.arange(6144,device='cuda',dtype=torch.int32).repeat(len(pt))
        for j in (range(P) if subset is None else subset):
            layer=torch.full_like(pos,j)
            px=self.net(pos,layer,pt[:,j].repeat_interleave(6144,0),f[:,j].repeat_interleave(6144,0))
            yield px.view(-1,64,96,2,2,17).transpose(2,3).reshape(-1,128,192,17).float().softmax(-1)
    @torch.no_grad()
    def render(self,rows,replace=None):
        out=torch.zeros(len(rows),128,192,17,device='cuda');out[...,16]=1
        for j,p in enumerate(self.layers(rows)):
            if replace and j in replace:p=replace[j](p)
            out=out*p[...,16:]
            out[...,:16]+=p[...,:16]
        return out
    def raw(self,rows):
        return torch.cat([self.render(rows[i:i+8]) for i in range(0,len(rows),8)])
def evaluate():
    net=Figure()
    ds=wc.load()
    labels=['actor','action','design','gesture','color','canvas']
    test=[r for r in ds.rows if r['split']=='test_action' and r['facing']=='left' and r['gesture']<7]
    data=[{k:r[k] for k in labels} for r in test]
    y=net.raw(data).argmax(-1).cpu().numpy().astype('u1')
    x=np.array([ds.idx[r['id']] for r in test])
    m=np.array([ds.masks[r['id']] for r in test])
    metrics={};sheets=[]
    for actor,act in dict.fromkeys((r['actor'],r['action']) for r in test):
        ids=[j for j,r in enumerate(test) if (r['actor'],r['action'])==(actor,act)]
        a,b=x[ids],y[ids];p=a<16;q=b<16
        def acc(k):return float((a[k]==b[k]).mean())
        e=dict(n=len(a),ink=acc(p),maskIoU=float((p&q).sum()/(p|q).sum()),character=acc(m[ids]==1),tool=acc(m[ids]==2))
        metrics[actor+'/'+act]=e;print(actor,act,e,flush=True)
        sheets.append(np.hstack([z for j in [0,14,39] for z in [a[j],b[j]]]))
    put(DIR/'transfer.json',metrics)
    Image.fromarray(np.vstack([PALETTE,[247,226,187]]).astype('u1')[np.vstack(sheets)]).save(DIR/'transfer.png')
def train(steps=15000,batch=32768,seed=4727):
    if (DIR/'role.json').exists():return
    DIR.mkdir(parents=True,exist_ok=True)
    torch.set_num_threads(1);torch.manual_seed(seed);torch.backends.cuda.matmul.allow_tf32=True
    rows,x,labels=collect()
    d=design(rows)
    print('Label error',d['error'],flush=True)
    pts,vals=map(tensor,inputs(rows,d))
    net=Anatomy().cuda()
    def cells(x):return torch.tensor(x,dtype=torch.uint8,device='cuda').reshape(-1,64,2,96,2).transpose(2,3).reshape(-1,4)
    y,m=cells(x),cells(labels)
    active,channel=(m>0).nonzero(as_tuple=True)
    opt=torch.optim.AdamW(net.parameters(),lr=.004,weight_decay=.002,fused=True)
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,steps,eta_min=.00018)
    t=time.monotonic();hist=[]
    for s in range(1,steps+1):
        a=torch.randint(len(active),(batch//3,),device='cuda')
        hit=active[a]
        ix=torch.cat([hit,hit,torch.randint(len(m),(batch-2*len(hit),),device='cuda')])
        k=torch.cat([m[hit,channel[a]].int()-1,torch.randint(P,(batch-len(hit),),device='cuda',dtype=torch.int32)])
        target=torch.where(m[ix]==(k+1)[:,None],y[ix].long(),16)
        # Covered layers receive no loss under a nearer opaque surface.
        target[m[ix]>(k+1)[:,None]]=-100
        image=ix//6144
        opt.zero_grad(set_to_none=True)
        with torch.autocast('cuda',torch.bfloat16):
            v=net(ix%6144,k,pts[image,k],vals[image,k])
            loss=F.cross_entropy(v.flatten(0,1),target.flatten())
        loss.backward();nn.utils.clip_grad_norm_(net.parameters(),3)
        opt.step();sched.step()
        if s==1 or not s%1000 or s==steps:
            valid=(target>=0)&(target<16)
            e=dict(step=s,ce=float(loss.detach()),ink=float((v.detach().argmax(-1)[valid]==target[valid]).float().mean()))
            hist.append(e);print(e,round(time.monotonic()-t,1),'s',flush=True)
    np.savez_compressed(DIR/'role.npz',**{k:v.detach().cpu().numpy() for k,v in net.state_dict().items()})
    d.update(steps=steps,batch=batch,seed=seed,history=hist,params=sum(z.numel() for z in net.parameters()),
             seconds=time.monotonic()-t,checkpoint=digest(DIR/'role.npz'),data=digest(trial.DIR/'plan.json'))
    put(DIR/'role.json',d)
if __name__=='__main__':train();evaluate()
