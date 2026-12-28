"""Numerical and optional native shaping for the frozen matched panel.

No TTF is required for numerical experiments. Sampling uses infer.Sampler's
actual reverse loop. The compressed fusion lookup avoids allocating the full
R by mix product. Counterfactual layer isolation is evaluation-only.
"""
from panel import *
import argparse,re,statistics,time

FILESET=['prior.json','sampler.json','actors.u16','worlds.u16','fusion.u16','transition.u16','decoder.u8']
def array(folder,name,shape,dtype='<u2'):
    return np.memmap(folder/name,dtype=dtype,mode='r').reshape(shape)

def ids(folder):
    paths=FILESET+[p for p in ['factors.npz','route.u16','codec.json','export-check.json'] if (folder/p).is_file()]
    return {name:digest((folder/name).read_bytes()) for name in paths}

class Model(Sampler):
    def __init__(self,folder,native=False):
        p=self.prior=get(folder/'prior.json')
        c=get(folder/'sampler.json')
        self.sources=ids(folder)
        self.meta=dict(structural=True)
        assert p['structural']
        self.mask=p['K']
        self.w,self.h=p['w'],p['h']
        self.n=self.w*self.h
        assert (self.w,self.h) in [(48,32),(96,64)]
        self.side=192//self.w;self.area=self.side**2
        self.steps=c['steps']
        self.alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'
        assert c['shape']==[p['R'],81,32] and c['bins']==32
        self.draw=array(folder,'transition.u16',c['shape'])
        self.groups=np.array([*p['classes'],0])
        assert len(self.groups)==self.mask+1
        self.route=None
        self.spatial=None
        self.g=p['composition']
        self.parse=Parse(self.g)
        self.actors=array(folder,'actors.u16',(p['A'],self.h,self.w))
        self.worlds=array(folder,'worlds.u16',(p['W'],self.h,self.w))
        self.pool=None
        if 'boundaryRows' in p:
            self.pool=array(folder,'route.u16',(p['R'],))
            self.fusion=array(folder,'fusion.u16',(p['boundaryRows'],p['mix']))
            assert self.sources['route.u16']==p['route']
        else:self.fusion=array(folder,'fusion.u16',(p['R'],p['mix']+1))[:,1:]
        self.book=array(folder,'decoder.u8',(self.mask,self.area),dtype='u1')
        if 'decoder' in p:assert self.sources['decoder.u8']==p['decoder']
        self.decoder=np.vstack([self.book,np.full((1,self.area),16,np.uint8)])
        self.palette=np.asarray(get((folder if (folder/'codec.json').exists() else BASE)/'codec.json')['palette'],np.uint8)
        assert len(self.palette)==16
        self.independent=False
        self.force=None
        self.plan=None
        plan=folder.with_name(folder.name+'-source')/'plan.json'
        if plan.exists():
            self.sources['sourcePlan']=digest(plan.read_bytes())
            candidate=get(plan)
            if candidate['grammar']['routing']==self.g['routing']:
                self.plan=candidate
        self.boundary=None
        if p.get('dense'):
            with np.load(folder/'factors.npz') as f:self.boundary=np.repeat(f['masks'],16,0).astype(float)
        elif (folder/'factors.npz').exists():
            with np.load(folder/'factors.npz') as f:
                v=f['mixedCenters'].astype(np.float64).reshape(p['mix'],16,17)**2
            self.boundary=1.-v[:,:,16]/np.maximum(v.sum(-1),1e-12)
            if (folder/'field-change.json').is_file():
                assert get(folder/'field-change.json')['factors']==self.sources['factors.npz']
        if (folder/'export-check.json').is_file():
            assert get(folder/'export-check.json')['transition']==self.sources['transition.u16']
        self.native=None
        if native:
            ttf=folder/'Latent.ttf'
            self.native=Font(ttf)
            self.sources['ttf']=digest(ttf.read_bytes())
            self.sources['ttfMeta']=digest(ttf.with_suffix('.json').read_bytes())
            assert np.array_equal(self.native.book,self.decoder)
            assert np.array_equal(self.native.meta['palette'][:16],self.palette)
            assert self.native.meta['T']==self.steps
    def route_id(self,phrase,digit):
        return select(self.g,*self.parse(phrase),int(digit))
    def select(self,phrase,digit):
        a,b=self.route_id(phrase,digit) if self.force is None else self.force
        bg=self.worlds[b]
        if a is None:return bg
        fg=self.actors[a]
        if 'dyes' in self.g:fg=self.parse.flex.recolor(phrase,fg,a)
        n=self.prior['R']
        mask=fg>n
        merged=np.where(fg<n,fg,bg)
        row=bg[mask] if self.pool is None else self.pool[bg[mask]]
        merged[mask]=self.fusion[row,fg[mask]-n-1]
        return merged
    def alpha(self,actor):
        # Code R is clear, lower codes opaque, higher codes use the mixed
        # centroid's normalized background weight as in hdproject.factor.
        fg=self.actors[actor]
        n=self.prior['R']
        a=np.repeat((fg<n)[...,None],self.area,-1).astype(float)
        mixed=fg>n
        a[mixed]=self.boundary[fg[mixed]-n-1] if self.boundary is not None else .5
        a=a.reshape(self.h,self.w,self.side,self.side).transpose(0,2,1,3).reshape(128,192)
        return np.rint(np.clip(255*a,0,255)).astype('u1')
    def metadata(self,id_a,id_b):
        route=dict(actorRow=id_a,worldRow=id_b)
        if self.plan is not None:
            actor=self.plan['people'][id_a]
            world=self.plan['worlds'][id_b]
            route['actor']={k:v for k,v in actor.items() if k in {
                'kind','actor','identity','view','profile','design','color','gesture','pose','facing',
                'object','outfit','slot','anchors','bodyPaint','height','hx','hy','lean','cx','cy','paint',
                'vehicle','style','build','bike','machine','vehicleDesign','bikeDesign','bikeStyle'}}
            route['world']=world
        return route
    def render(self,text,force=None,native=False):
        self.force=force
        try:
            for z,pix in self.sample(text):pass
        finally:self.force=None
        if native:
            assert force is None and self.native is not None
            actual=self.native.shape(text,self.steps)
            assert np.array_equal(actual,pix),('Numerical/TTF mismatch',text[:100],np.count_nonzero(actual!=pix))
            pix=actual
        assert pix.max()<16
        return z.astype('<u2'),pix

def run_model(folder,out,native=False):
    frozen=freeze();tapes=frozen['tapes']
    out.mkdir(exist_ok=True,parents=True)
    model=Model(folder,native)
    if model.n!=1536:
        full=[model.text('x',j)[2:-1] for j in SEEDS]
        assert all(t.startswith(a) for a,t in zip(tapes,full))
        tapes=full
    route=model.g['routing']
    record=dict(panel=digest((HERE/'panel.json').read_bytes()),directory=folder.name,sourceHashes=model.sources,
        render='numerical and native TTF verified' if native else 'numerical only',nativeFrames=0,
        steps=model.steps,codes=model.mask,conditions=model.prior['R'],slots=route['slots'],worlds=route['worlds'],
        poseControls=f'Direct routing uses the first character. The remaining {model.n*2} characters select update times and draws.',
        alpha='mixed centroids and foreground field' if model.boundary is not None else 'coarse binary tile support',
        prompts={})
    if model.n!=1536:
        record.update(extendedTapes=tapes,alpha='learned foreground mask occupancy',
            tapeProtocol='Each larger grid uses its original seed, same header, extended uniform tape.')
    for q in frozen['prompts']:
        caption=q['prompt'];key=q['name']
        i,j=model.parse(caption)
        h=model.g['subjects'][i];p=model.g['settings'][j%len(model.g['settings'])]
        meaning={k:v for r in [h,p] for k,v in r.items() if k in q['meaning']}
        assert meaning==q['meaning'],(caption,meaning,q['meaning'])
        rows=[model.route_id(caption,s) for s in SEEDS]
        a0,b0=rows[0]
        record['prompts'][key]=dict(meaning=meaning,controls=[model.metadata(a,b) for a,b in rows])
        controls=record['prompts'][key]
        tag=['pose %d   /   world %s'%(s%route['slots'],chr(65+(s//route['slots'])%route['worlds'])) for s in SEEDS]
        outputs={k:[] for k in ['pixels','alpha','latents','noise0','layout0','actorOnly','worldOnly','emptyWorld','noiseShift','counterfactual']}
        cache={}
        for s,(a,b) in enumerate(rows):
            def render(head,tail,mode='auto'):
                t=caption+'|'+tapes[head][0]+tapes[tail][1:]+'.'
                force=None if mode=='auto' else mode
                cachekey=(head,tail,force)
                if cachekey not in cache:
                    check=native and force is None and head==tail
                    cache[cachekey]=model.render(t,force,native=check)
                    if check:record['nativeFrames']+=1
                return cache[cachekey]
            assert model.text(caption,s)==caption+'|'+tapes[s]+'.'
            z,pix=render(s,s)
            outputs['pixels'].append(pix)
            outputs['latents'].append(z)
            outputs['alpha'].append(model.alpha(a))
            outputs['noise0'].append(render(s,0)[1])
            outputs['layout0'].append(render(0,s)[1])
            outputs['actorOnly'].append(render(0,0,(a,b0))[1])
            outputs['worldOnly'].append(render(0,0,(a0,b))[1])
            outputs['emptyWorld'].append(render(0,0,(None,b))[1])
            outputs['noiseShift'].append(render(s,(s+1)%16)[1])
            outputs['counterfactual'].append(render(0,s,(None,b))[1])
        outputs={k:np.stack(v) for k,v in outputs.items()}
        outputs['palette']=model.palette
        np.savez_compressed(out/(key+'.npz'),**outputs)
        controls['archive']=digest((out/(key+'.npz')).read_bytes())
        label=folder.name+'   /   192 x 128   /   '+('native TTF' if native else 'numerical')+'   /   step '+str(model.steps)
        grid(out/(key+'.png'),caption,model.palette[outputs['pixels']],label,marks=tag)
        print(key, len(set(a for a,b in rows)),'foreground rows,',len(set(b for a,b in rows)),'background rows',flush=True)
    if native:
        record['shapeMedianMs']=round(statistics.median(model.native.times),3)
        assert record['nativeFrames']==80
    assert all(model.sources[k]==v for k,v in ids(folder).items()),'Checkpoint changed during sampling'
    save(out/'run.json',record)
    print('Saved',out,record['render'],'HarfBuzz median ms',record.get('shapeMedianMs'),flush=True)
def name(s):
    if not re.fullmatch('[a-zA-Z0-9_-]+',s):raise ValueError(s)
    return s
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('model',type=name)
    a.add_argument('--native',action='store_true')
    a.add_argument('--out',type=name)
    args=a.parse_args()
    run_model(LAT/'detail'/args.model,HERE/(args.out or args.model),args.native)
