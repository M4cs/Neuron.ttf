"""Train a single joint diffusion program with an expanded original corpus.

No raster or teacher posterior enters a generated control. Old foregrounds
and new learned fields share one spatial projection, vocabulary and sampler.
"""
from vardata import *
from varbank import args, reverse
import unifield as uf
from uniplan import controls,describe,FEATURED,template,og
from varactor import Outline
import varsky
from hdproject import calibrate,restore_centers,factor,prior,patches
import torch, copy

def bank_notes(people,land,artist,limited,extra=None,hares=False):
    """Use held motions. Crossed foreground and setting IDs are controls, not tensors."""
    fresh=[]
    pairs=choices(limited)
    # Spread body and frame across the original ten available poses. All pairs
    # are training design combinations, all ten gestures are withheld.
    order=[0,4,8,11,1,5,6,9,2,7]
    for r in people:
        hare=hares and r.get('identity')=='rabbit'
        if (not hare and r.get('actor')!='robot') or r['action']!='riding' or r['view']!='profile':continue
        slot=r['slot']
        if hare:import varhare as api
        else:api=vc
        pool=api.TRAIN_PAIRS if hare else pairs
        a,b=pool[slot%len(pool) if limited else order[slot]]
        u=api.controls({k:r[k] for k in ('color','paint','light')},200+slot,a,b)
        if hare:r.pop('profile',None)
        assert u.pop('split')=='train'
        for k in ('coat','drift','height','tailLift','eyeColor','coat','hy','hx','rodLength','rodHeight','outfit','deep','scarf','bounce','steering'):
            r.pop(k,None)
        r.update(**u,kind='varhare' if hare else 'varcast',design=a)
        fresh.append(r)
    assert len(fresh)>0
    artist.annotate(fresh)
    if extra is not None:extra(people)
    bygroup={}
    for r in land:
        s=r['setting']
        key=(s,r['action'],r['light'],r.get('view','profile'))
        p=bygroup.get(key,0)
        bygroup[key]=p+1
        v=vw.DESIGNS[s]['train']
        if limited:v=v[:2]
        # Layout IDs are separate from randomness. The first two use a
        # different silhouette, all generated stylistic tensors are fresh.
        r.update(kind='varworld',design=v[p%len(v)],worldSlot=p)
        assert 'style' in r
    assert set(bygroup.values())=={3}

class Expanded:
    weight=uf.Joint.weight
    banks=uf.Joint.banks
    training=uf.Joint.training
    inspect=uf.Joint.inspect

    def __init__(self,a,key):
        self.device=a.device
        self.directory=d=OUT/(a.name+'-source')
        d.mkdir(exist_ok=True)
        root=DATA/key
        limited=get(root/'plan.json')['limited']
        basearg=args('varbase')
        basearg.bank='unibank'
        self.base=base=uf.Joint(basearg)
        self.first=len(self.base.train)
        bank=OUT/a.bank
        sealref=get(bank/'split.json')
        assert sealref['addition']['ledger']==digest(root/'record.json')
        self.meta=dict(selection=digest(bank/'split.json'))
        self.world='world'
        self.actor=Outline(root,a.device)
        self.sky=varsky.model(root,a.device)
        self.data,_,back=open_mix(key)
        self.subj=[r['subject'] for r in self.data]
        self.world_data=[r['world'] for r in self.data]
        self.bg=torch.tensor(np.asarray(back),device=a.device,dtype=torch.uint8)
        self.kind=np.array([r['source'] for r in self.subj])
        for r in self.subj:
            if r['source'] in ('varcast','varhare'):continue
            f=base.cf if r['source']=='cast' else base.of
            assert f.train[r['ref']]==r['row']
        self.train=self.tags=np.arange(self.first+len(self.data))
        self.right=np.r_[base.right,[r['facing']=='right' for r in self.subj]]
        self.g,self.people,self.land=copy.deepcopy([base.g,base.people,base.land])
        bank_notes(self.people,self.land,self.actor,limited,hares=bool(get(root/'plan.json').get('nhare')))
        assert all('id' not in r and 'row' not in r and 'seed' not in r for r in self.land+self.people)
        self.w=np.load(bank/'importance.npz')['weights']
        assert len(self.train)==len(self.w) and get(bank/'codec.json')['importance']==digest(bank/'importance.npz')
        print('Calibrating',len(self.train),'images. Original',self.first,'new',len(self.data),'limited',limited,flush=True)
        plan=dict(grammar=self.g,people=self.people,worlds=self.land,split=self.meta['selection'],
            pose='216 authored motion vectors. Train indices 0..199. Emit 200..209. Landmark regression fitted to training only.',
            sky='Train-only landscape design IDs and fresh Gaussian style draws. No posterior at generation.')
        seal(d,'plan.json',plan)
        uf.stamp(d/'figure.npz',base=digest(base.directory/'figure.npz'),new=digest(root/'actor.npz'))
        uf.stamp(d/'world.npz',base=digest(base.directory/'world.npz'),new=digest(root/'sky.npz'))
        uf.stamp(d/'controls.npz',plan=digest(d/'plan.json'),ids=self.train,right=self.right,source=digest(root/'record.json'))

    def figures(self,rows,mapping,groups,right,training):
        n=len(mapping)
        ink=torch.zeros(n,128,192,16,device=self.device)
        alpha=torch.zeros_like(ink[...,:1])
        for kind in np.unique(groups):
            ix=np.flatnonzero(groups==kind)
            subset=[rows[j] for j in mapping[ix]]
            if kind in ('varcast','varhare'):
                c,m=self.actor.paint(subset)
                if right[ix].any():
                    flip=torch.as_tensor(right[ix],device=self.device,dtype=torch.bool)[:,None,None,None]
                    c=torch.where(flip,c.flip(2),c)
                    m=torch.where(flip,m.flip(2),m)
            elif training:
                f=self.base.cf if kind=='cast' else self.base.of
                ref=np.array([r['ref'] for r in subset])
                c,m=f.predict(f.tags[ref],right[ix],ref,'actor')
            else:
                c,m=self.base.predict(mapping[ix],right[ix],mode='actor')
            ii=torch.as_tensor(ix,device=self.device)
            ink[ii]=c;alpha[ii]=m
        return ink,alpha

    @torch.no_grad()
    def predict(self,tags,right,ids=None,mode='both'):
        if ids is None:
            assert not np.any(right)
            if mode=='world':return varsky.paint(self.sky,[self.land[i] for i in tags],self.device)
            assert mode=='actor'
            groups=np.array([self.people[i]['kind'] for i in tags])
            return self.figures(self.people,tags,groups,right,False)
        assert np.array_equal(ids,tags) and ids.min()>=0 and ids.max()<len(self.train)
        old=np.flatnonzero(tags<self.first)
        new=np.flatnonzero(tags>=self.first)
        y=torch.empty(len(tags),128,192,16,device=self.device)
        if mode=='actor':op=torch.empty_like(y[...,:1])
        if len(old):
            out=self.base.predict(tags[old],right[old],ids[old],mode)
            ii=torch.as_tensor(old,device=self.device)
            if mode=='actor':y[ii],op[ii]=out
            else:y[ii]=out
        if len(new):
            items=tags[new]-self.first
            ii=torch.as_tensor(new,device=self.device)
            fg,a=self.figures(self.subj,items,self.kind[items],right[new],True)
            if mode=='actor':y[ii],op[ii]=fg,a
            else:
                # Posterior conditioning only for fitting the training evidence clusters.
                w=[self.world_data[i] for i in items]
                bg=varsky.paint(self.sky,w,self.device,self.bg[torch.as_tensor(items,device=self.device)])
                y[ii]=fg*a+bg*(1.-a)
        return (y,op) if mode=='actor' else y

def run(key,inspect=False):
    start=time.perf_counter()
    a=args('var'+key)
    torch.set_num_threads(1)
    torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
    torch.cuda.reset_peak_memory_stats()
    d=OUT/a.name;d.mkdir(exist_ok=True)
    assert not (d/'freeze.json').exists()
    f=Expanded(a,key);f.inspect(d)
    if inspect:return
    if (d/'field-change.json').exists():centers=restore_centers(f,d)
    else:centers=calibrate(f,d,a.samples,a.experts,steps=a.iterations,weighting=f.weight)
    if not get(d/'field-change.json').get('factors'):
        factor(f,d,centers,*f.banks(),n=a.mixed,samples=a.mix_samples,pool=a.boundary_pool)
    if not (d/'prior.json').exists():prior(d,OUT/a.bank,template(f.g),f.train)
    print('Learned',a.name,len(centers),'spatial conditions',flush=True)
    del f,centers
    torch.cuda.empty_cache()
    reverse(a.name)
    put(d/'cost.json',dict(learnerSeconds=time.perf_counter()-start,peakAllocated=torch.cuda.max_memory_allocated(),
        gpu=torch.cuda.get_device_name(),updates=13500,slots=10,worlds=3,training=get(d/'codec.json')['trainingImages']))
    print('Complete',get(d/'cost.json'),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('key')
    p.add_argument('--inspect',action='store_true')
    run(**vars(p.parse_args()))
