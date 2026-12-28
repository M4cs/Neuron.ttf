"""Numerical wide-field preview. No output here is a packaged font."""
from study import *
from hdproject import NativeField,split,safe
from codec import assign
from infer import Sampler
import torch,time

class Posed(NativeField):
    def pose(self,tags,ids):
        if getattr(self,'motion',None) is None:return super().pose(tags,ids)
        assert ids is None and len(tags)==len(self.motion)
        return self.motion
class MotionSampler(Sampler):
    active=None
    def select(self,phrase,value):
        if self.active is None:return super().select(phrase,value)
        # Keep the same registered background for every digit.
        actor,world=self.active
        n=self.prior['R']
        out=actor.copy();mask=actor>=n
        out[mask]=self.fusion[world[mask],actor[mask]-n]
        return out

class Backend:
    def __init__(self,device):
        self.device=device
        self.f=Posed(FIELD,device)
        self.s=MotionSampler(WIDE,WIDE,trace=False)
        meta=read(WIDE/'field-change.json')
        assert meta['controls']==sha(FIELD/'controls.npz') and meta['figure']==sha(FIELD/'figure.npz')
        assert meta['factors']==sha(WIDE/'factors.npz') and meta['assignments']==sha(WIDE/'distribution.npz')
        with np.load(WIDE/'distribution.npz') as g:self.center=torch.as_tensor(g['centers'],device=device)
        with np.load(WIDE/'factors.npz') as g:
            self.detail=torch.as_tensor(g['mixedCenters'],device=device)
            self.orig=g['characterTags']
        assert len(self.center)==12288 and len(self.detail)==3560
    @torch.inference_mode()
    def actor(self,tags,pts):
        times=[]
        for j in range(0,len(tags),12):
            batch=tags[j:j+12]
            self.f.motion=pts[j:j+12] if pts is not None else None
            v,empty,full=split(*self.f.predict(batch,np.zeros(len(batch),dtype=bool),mode='actor'))
            r=torch.full((len(v),),len(self.center),dtype=torch.long,device=self.device)
            if full.any():r[full]=assign(safe(v[full,:,:16]).sqrt().reshape(-1,256),self.center)[0]
            mask=~(empty|full)
            if mask.any():r[mask]=len(self.center)+1+assign(v[mask].sqrt().reshape(-1,272),self.detail)[0]
            times.append(r.cpu().numpy().astype('<u2').reshape(-1,32,48))
        return np.concatenate(times)
    def verify(self):
        base=[16*c['subject']+i for c in CASES for i in range(10)]
        q=self.orig[base]
        x=self.actor(q,None)
        y=self.s.actors[base]
        wrong=int((x!=y).sum())
        print('Frozen compatibility',wrong,'/',y.size,flush=True)
        assert wrong==0
        raw=np.fromfile(EV/'wide/shaped-2.u8',dtype='uint8').reshape(-1,128,192)
        for case in CASES:
            i=case['id']
            for d in range(10):
                self.s.active=(x[i*10+d],self.s.worlds[4*case['world']])
                text=self.s.text(case['prompt'],d)
                z,image=list(self.s.sample(text))[-1]
                assert np.array_equal(raw[i*32+d],image),(i,d)
        return dict(samples=120,all_final_equal=True,evidence_mismatch=wrong,sites=int(y.size))
    def sample(self,records,actors,offsets=(False,True)):
        result=[]
        for i,(q,a) in enumerate(zip(records,actors)):
            prompt=CASES[q['case']]['prompt']
            b=self.s.worlds[4*q['world']]
            self.s.active=(a,b)
            values={}
            for vary in offsets:
                seed=q['digit'] if vary else 0
                if seed not in values:
                    text=self.s.text(prompt,seed)
                    for z,img in self.s.sample(text):pass
                    assert z.max()<self.s.mask
                    values[seed]=z.astype('<u2')
                result.append(values[seed])
        return np.stack(result).reshape(-1,len(offsets),32,48)
def decode(z,s):
    base=WIDE if s==2 else LAT/'detail/wide96'
    src=base/'decoder.u8'
    book=np.fromfile(src,dtype='uint8').reshape(-1,2*s,2*s)
    return book[z].transpose(0,1,3,2,4).reshape(-1,64*s,96*s)
def run():
    t=time.perf_counter()
    dev=hardware();backend=Backend(dev)
    lock=read(ROOT/'plans.json')
    assert sha(ROOT/'plans.jsonl')==lock['tags']
    assert sha(ROOT/'poses.npz')==lock['poses']
    verify=backend.verify()
    records=rows(ROOT/'plans.jsonl')
    tags=encode([r['tags'] for r in records])
    pts=np.load(ROOT/'poses.npz')['positions']
    # Unique pose+label compression is independent of any target labels.
    evidence=np.column_stack((tags,pts.reshape(len(pts),-1)))
    _,ix,recover=np.unique(evidence,axis=0,return_index=True,return_inverse=True)
    items=[]
    for first in range(0,len(ix),120):
        indices=ix[first:first+120]
        items.append(backend.actor(tags[indices],pts[indices]))
        print('Actor fields',first+len(indices),'/',len(ix),round(time.perf_counter()-t,1),flush=True)
    actors=np.concatenate(items)[recover]
    z=backend.sample(records,actors)
    np.savez_compressed(ROOT/'sample.npz',z=z,evidence=actors)
    meta=dict(controls=sha(ROOT/'plans.json'),sample=sha(ROOT/'sample.npz'),wide=sha(WIDE/'Latent.ttf'),
              field=sha(WIDE/'field-change.json'),states=list(z.shape),verification=verify,
              peak=int(torch.cuda.max_memory_reserved()) if dev=='cuda' else 0)
    save(ROOT/'sample.json',meta)
    print('Finished',meta,round(time.perf_counter()-t,1),flush=True)

if __name__=='__main__':run()
