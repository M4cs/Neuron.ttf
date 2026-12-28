"""Diverse class-only modes with optional co-conditioned surroundings.
Each new observation is independently drawn again with perturbed noise.
No teacher image is copied to a font. This study uses a fixed training
curriculum of plausible pairs. It is not a held-out relationship evaluation.
"""
from blendteacher import *
PAIRED=[
    ('daisy','sunset'),('sunflowers','sunset'),('sunflowers','mountain'),('tulips','mountain'),
    ('forest','sunset'),('beach','sunset'),('mountain','sunset'),('waterfall','forest'),
    ('waterfall','sunset'),('ship','sunset'),('ship','mountain'),('airplane','sunset'),
    ('airplane','mountain'),('train','mountain'),('train','forest'),('train','sunset'),
    ('butterfly','daisy'),('mountain','forest'),('sunset','mountain'),('sunset','ship'),
    ('bird','forest'),('panda','forest'),('beach','mountain'),('forest','mountain'),
]
def review(enc,left,right,frames,z,scores,m):
    a,b=enc.groups.index(left),enc.groups.index(right)
    s0,s1=scores[:,a],scores[:,b]
    other=np.delete(scores,[a,b],axis=1).max(1)
    phrases=enc.text(['a photo of '+NAMES[left]+q+NAMES[right]+'.' for q in [' with ',' in a landscape with ',' and ']])
    relevance=z@phrases.cpu().numpy().T*float(enc.net.logit_scale.exp().detach().cpu())
    rank=.63*s0+.38*s1+.46*relevance.mean(-1)+.2*(s0-other).clip(-5,6)
    # Prefer a recognizable main subject. A uniform orange cast alone is
    # insufficient evidence of a sky and no reference image participates.
    rank-=np.square(np.minimum(0,s0-s1+2.7))
    rank-=2*np.maximum(0,other-s0-1.)
    if right=='sunset':
        col=frames[:,:32].astype('f').mean((1,2))
        rank+=np.clip((col[:,0]-col[:,2])/40.,-1.3,1.3)
    score=(rank-rank.mean())/max(rank.std(),.00001)
    selected=[]
    for j in range(m):
        v=score.copy()
        if j:
            sim=(z@z[selected].T).max(1)
            v+=1.4*np.clip((.88-sim)/.18,0,1)
        v[selected]=-1000.
        selected.append(int(v.argmax()))
    return selected
def run(name,checkpoint,count=48,k=4,steps=36):
    configure();init()
    home=PH/name;home.mkdir(exist_ok=True)
    path=varvista.OUT/checkpoint
    net=varvista.load(path);enc=semantics.Encoder()
    meta=dict(pairs=[list(a) for a in PAIRED],teacher=sha(path.read_bytes()),source=checkpoint,
         count=count,k=k,steps=steps,trial='paired categoric guidance',basis='Gaussian',encoder=semantics.CHECKPOINT)
    if (home/'config.json').exists():assert read(home/'config.json')==meta
    else:put(home/'config.json',meta)
    credits(home)
    rng=np.random.default_rng(441333)
    choices={};panel=[];labels=[];start=time.perf_counter()
    for i,(a,b) in enumerate(PAIRED):
        ids=rng.choice(88000000,size=count,replace=False)+9000000
        w=np.resize([.28,.33,.37,.42,.45,.48],count).astype('f')
        if a in ('mountain','forest','beach','waterfall','sunset'):w=np.minimum(w+.045,.50)
        if a in ('train','bird','butterfly','panda','airplane'):w=w-.065
        cfg=np.resize([2.55,3.15,2.7,3.35],count).astype('f')
        f=home/(a+'_'+b+'.npz')
        if not f.exists():
            batches=[]
            for g in range(0,count,32):
                s=slice(g,g+32);n=len(ids[s])
                batches.append(mix(net,[a]*n,[b]*n,ids[s].tolist(),w[s].tolist(),steps=steps,cfg=cfg[s].tolist()))
            x=np.concatenate(batches);z,y=batch_embed(enc,x)
            np.savez(f,x=x,z=z,scores=y,ids=ids,cfg=cfg,w=w)
        result=np.load(f)
        for key,val in [('ids',ids),('w',w),('cfg',cfg)]:assert np.array_equal(result[key],val)
        x,z,y=result['x'],result['z'],result['scores']
        ix=review(enc,a,b,x,z,y,k)
        panel.append(x[ix]);labels.append((a,b))
        choices.setdefault(a,[]).extend([dict(seed=int(ids[j]),cfg=float(cfg[j]),index=int(j),mix=b,weight=float(w[j])) for j in ix])
        print(a,b,'screened',len(ids),'elapsed',round(time.perf_counter()-start,2),flush=True)
    put(home/'pairs.json',dict(**meta,choices=choices,seconds=time.perf_counter()-start))
    font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',16)
    page=Image.new('RGB',(1784,1925),'#121c21')
    d=ImageDraw.Draw(page)
    d.text((16,12),'Training studies      /      paired labels, blended scores       /       preselection before distillation',fill='#eee9de',font=font)
    for i,(left,right) in enumerate(labels):
        xx=16+884*(i//12);yy=44+(i%12)*154
        d.text((xx,yy),NAMES[left]+' + '+NAMES[right],fill='#9ee4cd',font=font)
        for j,im in enumerate(panel[i][:4]):
            page.paste(Image.fromarray(im).resize((192,128),Image.Resampling.NEAREST),(xx+j*199,yy+20))
    d.text((16,1899),'Offline training only    ·   TF Flowers CC BY 2.0 and PD12M Commons CC0    ·    Credits in this folder',fill='#b9d8cf',font=font)
    page.save(home/'sample.png')
def combine(single,paired,dest):
    q=read(PH/single/'selection.json');r=read(PH/paired/'pairs.json')
    assert q['teacher']==r['teacher'] and q['steps']==r['steps']
    assert q['n']==32 and r['k']==4
    q['single']=single;q['paired']=paired
    picks={}
    for label in q['classes']:
        changes=r['choices'].get(label,[])
        # The first qualitative training screen found missing main subjects
        # in these combinations. Keep them in the negative-results sheet.
        changes=[c for c in changes if (label,c['mix']) not in
            [('bird','forest'),('airplane','mountain'),('ship','mountain'),('butterfly','daisy')]]
        vanilla=q['decisions'][label][:32-len(changes)]
        samples=[]
        # Preserve simple single-class examples for the first seeds. Space
        # out co-conditioned neighborhoods across the remaining input range.
        locations=np.linspace(4,31,len(changes),dtype=int)
        j=0;h=0
        for i in range(32):
            if i in locations:samples.append(changes[h]);h+=1
            else:samples.append(vanilla[j]);j+=1
        assert len(set(c['seed'] for c in samples))==32
        picks[label]=samples
    q.update(decisions=picks,unconditionedScreen=q.pop('metrics'),policy='Paired training neighborhoods uniformly spaced after seed 3')
    d=PH/dest;d.mkdir(exist_ok=True)
    put(d/'selection.json',q)
    credits(d)
if __name__=='__main__':
    if sys.argv[1]=='merge':combine(*sys.argv[2:])
    else:run(*sys.argv[1:])
