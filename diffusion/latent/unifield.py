"""Joint distillation into one set of priors, one denoiser and one GSUB.

Prior fitting may use teacher posteriors on TRAIN only. Public controls
can only decode independently sampled geometry, colors and styles. There
is no example, posterior, image, target or mask in the public input.
"""
from detail import *
from hdproject import NativeField, patches, calibrate, restore_centers, factor, prior
from uniplan import controls,describe,FEATURED,template,og
from uniface import Head
import overfield,overworld,skyvae
from overactor import GROUPS
import torch

def stamp(path,**inputs):
    if path.is_file():
        with np.load(path) as b:
            for k,v in inputs.items():assert np.array_equal(b[k],v),k
    else:np.savez_compressed(path,**inputs)

class Joint:
    def __init__(self,a):
        self.device=device=a.device
        self.directory=d=OUT/(a.name+'-source')
        d.mkdir(exist_ok=True)
        bank=OUT/a.bank
        split=get(bank/'split.json')
        self.meta={'selection':digest(bank/'split.json')}
        assert split['domainOrder']==['cast','overland']
        self.world='world'
        self.cf=cf=NativeField(OUT/'cast-model',device)
        self.of=of=overfield.OverField(overfield.arguments().parse_args(['--device',device]))
        self.head=Head(device)
        of.adapt=self.adapt
        path=OUT/'sky-style/teacher-12000.npz'
        assert digest(path)==get(OUT/'sky-v/coarse/layout.json')['teacher']
        self.sky=skyvae.restore(path,device)
        def lookup(f,key):
            ix=split['index'][key]['train']
            locations=np.searchsorted(f.train,ix)
            assert np.array_equal(f.train[locations],ix)
            return locations
        ci=lookup(cf,'cast');oi=lookup(of,'overland')
        self.offset=len(ci)
        self.train=self.tags=np.arange(len(ci)+len(oi))
        self.map=np.concatenate([ci,oi])
        self.right=np.concatenate([cf.right[ci],of.right[oi]])
        self.w=np.load(bank/'importance.npz')['weights']
        assert get(bank/'codec.json')['importance']==digest(bank/'importance.npz')
        self.g,self.people,self.land=controls(cf,of,ci,oi,a.slots,a.worlds)
        print('Read',len(ci),'+',len(oi),'training frames. Actors',len(self.people),'worlds',len(self.land),flush=True)
        plan=dict(grammar=self.g,people=self.people,worlds=self.land,split=self.meta['selection'],
            pose='Train-only learned fit. New rider body uses fox, head transfers separately.',
            sky='Train-fit anchor quantiles, seeded Gaussian prior. No example posterior at generation.')
        if (d/'plan.json').exists():assert plan==get(d/'plan.json')
        else:put(d/'plan.json',plan)
        stamp(d/'figure.npz',cast=digest(cf.directory/'figure.npz'),over=digest(of.directory/'figure.npz'),
            head=self.head.m['sha'])
        stamp(d/'world.npz',cast=digest(cf.directory/(cf.world+'.npz')),over=digest(of.directory/'world.npz'),sky=digest(path))
        stamp(d/'controls.npz',cast=digest(cf.directory/'controls.npz'),over=digest(of.directory/'controls.npz'),
            sky=digest(OUT/'sky-v/coarse/layout.json'),plan=digest(d/'plan.json'),ids=self.train,indices=self.map,right=self.right)
    def adapt(self,z,rows):
        index=[i for i,r in enumerate(rows) if 'profile' in r]
        if not index:return
        z[GROUPS.index('face'),index]=self.head.infer([rows[i] for i in index])
        clean=[i for i in index if rows[i]['identity']!='cat']
        if clean:
            z[GROUPS.index('tail'),clean]=-100
            z[GROUPS.index('tail'),clean,:,:,16]=0
    def weight(self,x,ids,seed):
        w=self.w[ids].ravel().astype('float64')
        assert len(w)==len(x)
        pick=np.searchsorted(w.cumsum(),(np.arange(len(w))+np.random.default_rng(seed).uniform())*(w.sum()/len(w)))
        return x[torch.as_tensor(pick,device=x.device)]
    @torch.no_grad()
    def predict(self,tags,right,ids=None,mode='both'):
        n=len(tags)
        y=torch.zeros(n,128,192,16,device=self.device)
        if mode=='actor':alpha=torch.zeros_like(y[...,:1])
        if ids is not None:
            assert np.array_equal(ids,tags) and ids.min()>=0 and ids.max()<len(self.train)
            groups=np.where(ids<self.offset,'cast','over')
        else:
            assert mode in ('actor','world') and not np.any(right)
            rows=self.people if mode=='actor' else self.land
            groups=np.array([rows[i]['kind'] for i in tags])
        for kind in np.unique(groups):
            if kind=='empty':continue
            ix=np.flatnonzero(groups==kind)
            if ids is not None:
                f=self.cf if kind=='cast' else self.of
                ref=self.map[ids[ix]]
                out=f.predict(f.tags[ref],right[ix],ref,mode)
            else:
                subset=[rows[j] for j in tags[ix]]
                if mode=='actor':
                    if kind=='cast':out=self.cf.predict(self.cf.encode(subset),right[ix],mode=mode)
                    else:out=self.of.paint(subset)
                else:
                    model,label=(self.of.sky,overworld.labels) if kind=='over' else (self.sky,skyvae.labels)
                    u,v=label(subset,self.device)
                    style=np.stack([np.random.default_rng(r['style']).standard_normal((6,8,12)).astype('float32') for r in subset])
                    if kind=='sky':style*=.95
                    out=model.decode(model.features(u,v),v,torch.as_tensor(style,device=self.device)).permute(0,2,3,1).softmax(-1)
            loc=torch.as_tensor(ix,device=self.device)
            if mode=='actor':y[loc],alpha[loc]=out
            else:y[loc]=out
        return (y,alpha) if mode=='actor' else y
    def training(self,ix):return patches(self.predict(ix,self.right[ix],ix)).sqrt().reshape(-1,256)
    def banks(self):
        def bank(rows):return np.arange(len(rows)),np.zeros(len(rows),bool)
        return bank(self.people),bank(self.land)
    def inspect(self,d):
        cases=[describe(self.g,self.people,self.land,p,0) for p in FEATURED]
        ix,wx=[np.array([r[k] for r in cases]) for k in ['person','world']]
        zeros=np.zeros(len(ix),bool)
        a,m=self.predict(ix,zeros,mode='actor')
        b=self.predict(wx,zeros,mode='world')
        image=(a*m+b*(1.-m)).argmax(-1).cpu().numpy().astype('uint8')
        image.tofile(d/'teacher.u8')
        put(d/'teacher.json',dict(info='Free conditional teachers before quantization. No TTF.',prompts=FEATURED,labels=cases))
        print('Teacher diagnostic',digest(d/'teacher.u8'),flush=True)
def run(a):
    torch.set_num_threads(1)
    torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
    d=OUT/a.name;d.mkdir(parents=True,exist_ok=True)
    f=Joint(a);f.inspect(d)
    if a.inspect:return
    if (d/'field-change.json').exists():
        centers=restore_centers(f,d)
        assert get(d/'field-change.json')['requested']==a.experts
    else:centers=calibrate(f,d,a.samples,a.experts,steps=a.iterations,weighting=f.weight)
    if not get(d/'field-change.json').get('factors'):
        factor(f,d,centers,*f.banks(),n=a.mixed,samples=a.mix_samples,pool=a.boundary_pool)
    if not (d/'prior.json').exists():prior(d,OUT/a.bank,template(f.g),f.train)
    print('Prepared',a.name,len(centers),'shared spatial conditions',flush=True)
if __name__=='__main__':
    p=overfield.arguments()
    p.set_defaults(name='unified',bank='unibank',samples=1450,experts=12480,mixed=1650,mix_samples=2000,boundary_pool=1000)
    run(p.parse_args())
