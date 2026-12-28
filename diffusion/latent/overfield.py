"""Distill a learned scene, pose and visibility model to shared spatial priors.

The only use of a background posterior or labeled anchor is training calibration.
Compilation of the public phrase banks runs from generated control records and
fresh style noise only. The TTF receives no Python, teacher, or source images.
"""
from overactor import Ensemble,encode,GROUPS,NUM
from overplan import Planner,dictionary,FEATURED,describe,Parse
from overgrammar import template,select
from overworld import *
from hdproject import patches,calibrate,factor,prior,restore_centers
import shutil

class OverField:
    def __init__(self,a):
        self.device=a.device
        self.directory=d=OUT/(a.name+'-source')
        d.mkdir(parents=True,exist_ok=True)
        self.meta=dict(selection=get(OUT/a.bank/'codec.json')['inputRows'])
        self.world='world'
        self.actorConfig=cfg=get(OUT/'overactor/config.json')
        assert cfg['source']==digest(OVER/'manifest.json')
        for dest,file in [('figure',OUT/'overactor'/('teacher-'+str(a.character)+'.npz')),('world',OUT/'overworld'/('teacher-'+str(a.scenery)+'.npz'))]:
            record=get(file.with_suffix('.json'))
            assert record['teacher']==digest(file)
            if dest=='figure':assert record['config']==digest(OUT/'overactor/config.json')
            else:assert record['selection']==SELECTION
            target=d/(dest+'.npz')
            if target.exists():assert digest(target)==digest(file)
            else:shutil.copyfile(file,target)
        net=Ensemble(cfg['width'])
        with np.load(d/'figure.npz',allow_pickle=False) as state:
            net.load_state_dict({k:torch.as_tensor(v) for k,v in state.items()})
        self.figure=net.to(a.device).eval()
        self.sky=restore(d/'world.npz',a.device)
        self.g=dictionary(a.slots,a.worlds)
        tags,self.x=data_split('train')
        self.train=np.array([r['id'] for r in tags])
        self.right=np.array([r['facing']=='right' for r in tags])
        self.tags=np.arange(len(tags))
        planner=Planner(tags)
        self.people,self.places=planner.build(self.g)
        self.records=tags+self.people+self.places
        self.person_ids=np.arange(len(tags),len(tags)+len(self.people))
        self.place_ids=np.arange(len(tags)+len(self.people),len(self.records))
        self.styles=np.stack([np.random.default_rng(r['style']).standard_normal((6,8,12)).astype('float32') for r in self.places])
        plan=dict(trainingSelection=SELECTION,people=self.people,worlds=self.places,
            grammar=self.g,residual=planner.history,seed=3840,fitOrigin='training only, fixed camera within action and view')
        if (d/'plan.json').exists():assert plan==get(d/'plan.json')
        else:put(d/'plan.json',plan)
        if not (d/'controls.npz').exists():
            np.savez_compressed(d/'controls.npz',plan=digest(d/'plan.json'),ids=self.train,right=self.right,**planner.motion)
        else:
            with np.load(d/'controls.npz') as held:assert held['plan']==digest(d/'plan.json')
        self.pos=torch.arange(6144,device=a.device,dtype=torch.int32)
        self.xy=torch.stack([self.pos%96,self.pos//96],-1)
        self.id=torch.arange(NUM,device=a.device)
        self.fit=torch.tensor(np.array(self.x),device=a.device)
        self.annotations=tags
    def banks(self):
        return (self.person_ids,np.zeros(len(self.people),bool)),(self.place_ids,np.zeros(len(self.places),bool))
    @torch.no_grad()
    def paint(self,rows):
        n=len(rows)
        pts,attr=[torch.as_tensor(u,device=self.device) for u in encode(rows,self.actorConfig)]
        logits=[]
        for k in range(0,n,4):
            q=min(4,n-k)
            def spread(v):
                return v[:,k:k+q,None].expand(NUM,q,6144,*v.shape[2:]).flatten(1,2)
            y=self.figure(self.xy.repeat(q,1).expand(NUM,-1,-1),spread(pts),spread(attr))
            logits.append(y.reshape(NUM,q,64,96,2,2,17).transpose(3,4).reshape(NUM,q,128,192,17))
        z=torch.cat(logits,1)
        if hasattr(self,'adapt'):self.adapt(z,rows)
        # Learned partial order with per-part support. No baked pixels.
        order=torch.tensor([[GROUPS.index(k) for k in self.actorConfig['order'][row['action']]] for row in rows],device=self.device)
        present=torch.tensor([[row[k] in valid for k,valid in self.actorConfig['supports']] for row in rows],device=self.device)
        ii=torch.arange(n,device=self.device)
        y=torch.zeros((n,128,192,16),device=self.device)
        sky=torch.ones((n,128,192,1),device=self.device)
        for idx in order.T:
            a=z[idx,ii].softmax(-1)*present[ii,idx,None,None,None]
            tr=1.-a[...,:16].sum(-1,keepdim=True).clamp_max(1.)
            y=y*tr+a[...,:16];sky=sky*tr
        return y/(1.-sky).clamp_min(1.e-8),1.-sky
    @torch.no_grad()
    def predict(self,tags,right,ids=None,mode='both'):
        rows=[self.records[i] for i in tags]
        if ids is not None:
            assert np.array_equal(tags,ids) and max(ids)<len(self.train)
        else:
            assert min(tags)>=len(self.train)
            assert all(not {'id','source','seed','variant','split'}.intersection(r) for r in rows)
        flip=torch.tensor(right,dtype=torch.bool,device=self.device)[:,None,None,None]
        def reflect(x):return torch.where(flip,x.flip(2),x)
        if mode!='actor':
            u,v=labels(rows,self.device)
            c=self.sky.features(u,v)
            if ids is not None:
                style,_=self.sky.encode(self.fit[torch.as_tensor(ids,device=self.device)],c)
            else:
                i=tags-self.place_ids[0]
                assert i.min()>=0
                style=torch.as_tensor(self.styles[i],device=self.device)
            bg=reflect(self.sky.decode(c,v,style).permute(0,2,3,1).softmax(-1))
            if mode=='world':return bg
        assert max(tags)<self.place_ids[0]
        ink,mask=map(reflect,self.paint(rows))
        if mode=='actor':return ink,mask
        return ink*mask+bg*(1.-mask)
    def training(self,ids):
        return patches(self.predict(self.tags[ids],self.right[ids],ids)).sqrt().reshape(-1,256)
    def controls(self,prompt,seed):
        i,j=select(self.g,*Parse(self.g)(prompt),seed&31)
        return self.person_ids[i],self.place_ids[j]
    @torch.no_grad()
    def inspect(self,d):
        ix,jx=map(np.asarray,zip(*(self.controls(p,0) for p in FEATURED)))
        z=np.zeros(len(ix),bool)
        a,m=self.predict(ix,z,mode='actor')
        b=self.predict(jx,z,mode='world')
        result=(a*m+b*(1.-m)).argmax(-1).cpu().numpy().astype('u1')
        result.tofile(d/'teacher.u8')
        put(d/'teacher.json',dict(info='Free generative teacher before spatial quantization, not the TTF.',
            prompts=FEATURED,labels=[describe(self.g,self.people,self.places,p,0) for p in FEATURED]))
        print('Teacher control panel ready',digest(d/'teacher.u8'),flush=True)
def run(a,weighting=None):
    torch.set_num_threads(1)
    torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
    d=OUT/a.name;d.mkdir(parents=True,exist_ok=True)
    f=OverField(a)
    f.inspect(d)
    if a.inspect:return
    if (d/'field-change.json').exists():
        centers=restore_centers(f,d)
        assert get(d/'field-change.json')['requested']==a.experts
    else:centers=calibrate(f,d,a.samples,a.experts,steps=a.iterations,weighting=weighting)
    if not get(d/'field-change.json').get('factors'):
        factor(f,d,centers,*f.banks(),n=a.mixed,samples=a.mix_samples,pool=a.boundary_pool)
    prior(d,OUT/a.bank,template(f.g),f.train)
    print('Prepared',a.name,len(centers),'shared spatial conditions',flush=True)
def arguments():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name',default='overland')
    p.add_argument('--bank',default='overbank')
    p.add_argument('--character',type=int,default=12000)
    p.add_argument('--scenery',type=int,default=8400)
    p.add_argument('--device',default='cuda')
    p.add_argument('--samples',type=int,default=864)
    p.add_argument('--iterations',type=int,default=18)
    p.add_argument('--experts',type=int,default=9216)
    p.add_argument('--mixed',type=int,default=1408)
    p.add_argument('--mix-samples',type=int,default=1296)
    p.add_argument('--boundary-pool',type=int,default=832)
    p.add_argument('--slots',type=int,default=10)
    p.add_argument('--worlds',type=int,default=3)
    p.add_argument('--inspect',action='store_true')
    return p
if __name__=='__main__':run(arguments().parse_args())
