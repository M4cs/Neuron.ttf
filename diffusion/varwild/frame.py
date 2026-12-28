"""Offline curriculum experiment. Keep the test split byte-identical, one
training view per photo. Compare the same seven audited windows using
a view-specific score. Reject every new link to an evaluation component.
"""
from gather import *
import numpy as np
if '--vectors' in sys.argv:import aim
else:
    from divide import *
    import types
    aim=types.SimpleNamespace(**read(ROOT/'framing-vectors.json'))
AIMS={
'cat':('a domestic cat','a single pet cat sitting facing the camera with its whole face visible','a sharp centered portrait of a kitten with both ears, eyes, whiskers and nose visible','a close portrait of a cat looking at the camera'),
'dog':('a dog','one pet dog with its muzzle and both eyes visible','a clear centered portrait of a puppy looking at the camera','a sharply focused picture of the front of a dog with its ears and snout fully visible'),
'car':('a car','a beautiful sports car viewed from its side, the whole vehicle is visible','a photo of a single car with its wheels fully visible','a single parked car viewed from a three quarter angle'),
'bird':('a bird','a close up of a brightly colored bird on a tree branch','an isolated large bird viewed from the side in profile','a wildlife portrait of a songbird with its head and beak visible'),
}
NEG=('a small object in the distance','a poorly framed photo of part of an object','an extreme close up of texture','a painting or illustration','a cluttered background with trees','a cropped photo showing only a small part of a face','a photo of text or lettering')
MORE={
'cat':['a cat walking away from the camera','a closeup of a paw or fur','the back of a cat with its face turned away'],
'dog':['a dog running away from the camera','a closeup of a paw or fur','the back of a dog with its face turned away'],
'car':['a street with a lot of parked cars','a close view of a headlight or a wheel','a partial view of the back of a car'],
'bird':['empty branches against the sky','a small bird hidden behind branches','a flock of birds in the distance']}
def vectors():
    enc=aim.Encoder()
    results={}
    for k,a in AIMS.items():
        q=['a photo of '+w+'.' for w in list(a)+list(NEG)+MORE[k]]
        v=enc.text(q).cpu().numpy()
        results[k]=v*float(enc.net.logit_scale.exp().detach().cpu())
    np.savez(ROOT/'framing-vectors.npz',**results)
    put(ROOT/'framing-vectors.json',dict(KEYS=aim.KEYS,HARD=aim.HARD,CHECKPOINT=aim.CHECKPOINT,
       POSSIBLE=aim.POSSIBLE,AIMS=AIMS,MORE=MORE,NEG=NEG,digest=sha((ROOT/'framing-vectors.npz').read_bytes())))
def read_embed(r):
    with np.load(ROOT/'embeddings2'/(r['record']+'.npz')) as rec:
        z=rec['v'].astype('f');s=rec['s']
        assert rec['photo']==r['source192'] and rec['model']==aim.CHECKPOINT
        assert rec['key']==sha(json.dumps(aim.POSSIBLE,sort_keys=True).encode())
        return z,s
def strategy(r,z,s,vec,guide=None):
    k=r['tag']
    i=r['crop']
    u=z@vec[k].T
    target=aim.KEYS.index(k)
    # The signal needs to favor a clear, recognizable subject as well as
    # the selected view. Limit extreme zoom and protect the original crop.
    want=s[:,target];rival=np.delete(s,target,1).max(-1)
    raw=want+.28*(want-rival).clip(-4,6)
    score=.44*raw+.66*u[:,1:4].max(1)+.2*u[:,1:4].mean(1)-.30*u[:,4:].max(1)
    score-=np.array([0,.21,.45,.27,.45,.53,.53])*(1.7 if k=='car' else .78)
    if guide is not None:
        quality=guide.predict(z,k)
        for crop in range(len(z)):
            observed=guide.labels.get((r['record'],crop))
            if observed is not None:quality[crop]=.7*observed+.3*quality[crop]
        score+=2.35*quality
    score[want<max(-6.5,want[i]-1.65)]-=20
    score[want-rival<.3]-=20
    score[want-s[:,aim.HARD].max(1)<1.3]-=20
    score[i]+=.10
    j=int(score.argmax())
    value=score[j]
    if guide is not None:value=quality[j]+.055*score[j]
    return j,float(value),float(score[j]-score[i])
def render(r,j,cfg):
    orig=read(prefix(r).with_suffix('.json'))
    assert r['record']==orig['record'] and r['source192']==orig['resized'] and r['large']==orig['large']
    if j==0:
        b=prefix(r).with_suffix('.rgb').read_bytes()
        assert sha(b)==r['source192']
        return np.frombuffer(b,'u1').reshape(128,192,3)
    b=prefix(r).with_suffix('.hi').read_bytes()
    assert sha(b)==r['large']
    return np.asarray(Image.frombytes('RGB',(384,256),b).crop(cfg['windows'][j]).resize((192,128),Image.Resampling.LANCZOS))
def prepare(base='ready',name='focused-pilot'):
    assert re.fullmatch('[a-z0-9-]+',name) and name.startswith('focused')
    src=ROOT/base;d=ROOT/name;d.mkdir(exist_ok=True)
    assert not (d/'index.json').exists()
    old=read(src/'rows.json')
    idx=read(src/'index.json')
    test=[j for j,r in enumerate(old) if r['split']=='test']
    cfg=read(ROOT/'runs/field/aim/model.json')
    assert cfg['labels']==aim.POSSIBLE and all(r['license']==LICENSE for r in old)
    x=np.load(src/'pixels.npy',mmap_mode='r')
    assert sha(x)==idx['pixelHash']
    v=ROOT/'framing-vectors.npz'
    assert sha(v.read_bytes())==aim.digest and aim.AIMS==json.loads(json.dumps(AIMS)) and aim.NEG==list(NEG) and aim.MORE==MORE
    vec=dict(np.load(v))
    guide=None
    if name!='focused-pilot':
        from quality import Quality
        guide=Quality()
        for (rid,crop) in guide.labels:
            assert any(r['record']==rid and r['split']=='train' for r in old)
    z0=[];vs=[];aug=[];end=[];picks={};gains={}
    for i,r in enumerate(old):
        z,s=read_embed(r)
        vs.append(z[0]);z0.append(z[r['crop']])
        if r['split']!='train' or r['tag'] not in AIMS:continue
        m,score,diff=strategy(r,z,s,vec,guide)
        picks[i]=(m,score,diff,float(s[m,aim.KEYS.index(r['tag'])]))
        if m!=r['crop']:
            aug.append(i)
            end.append(z[m])
    print('Candidate recompositions',len(aug),'of',len(picks),flush=True)
    # Compare old and proposed windows jointly. No tuning on test photos.
    # New crops are exposed only to a fixed duplicate/split test.
    extra=[];alter=[]
    for i in aug:
        j,sc,df,newScore=picks[i];r=old[i]
        v=render(r,j,cfg);alter.append(v)
        extra.append(dict(r,resized=sha(v),crop=j,baseCrop=r['crop'],score=newScore,frameGain=df))
    rows=[dict(r) for r in old+extra]
    data=np.concatenate([x,np.stack(alter)])
    _,links,causes=dedup(rows,data,np.stack(z0+end),np.stack(vs+[vs[j] for j in aug]))
    testRelated={rows[i]['group'] for i in test}
    excluded={i for i in aug if rows[i]['group'] in testRelated}
    # A second source that becomes an extremely near duplicate by cropping
    # is handled by retaining the original view of both, never adding a copy.
    n=len(old);ids=list(range(n))+aug
    banned=set()
    for link in links:
        a=link['i'];b=link['j']
        if b>=n and ids[a]!=ids[b] and link['duplicate']:
            banned.add(ids[b])
            if a>=n:banned.add(ids[a])
    final=[dict(r,focusWeight=1.) for r in old];image=np.array(x,copy=True)
    for j,i in enumerate(aug):
        if i in banned or i in excluded:continue
        final[i]=dict(extra[j],focusWeight=1.)
        image[i]=data[n+j]
    for tag in AIMS:
        j=[i for i in picks if final[i]['tag']==tag and i not in banned and i not in excluded]
        scores=np.array([picks[t][1] for t in j]);std=max(.01,scores.std())
        for i,u in zip(j,scores):
            final[i]['focusWeight']=round(float(1+.5*np.tanh(1.05*(u-scores.mean())/std)),5)
    if guide:
        for i,r in enumerate(final):
            if r['split']!='train' or r['tag'] not in AIMS:continue
            z,_=read_embed(r)
            signal=float(guide.predict(z[[r['crop']]],r['tag'])[0])
            seen=guide.labels.get((r['record'],r['crop']))
            if seen is not None:signal=.72*seen+.28*signal
            r['viewScore']=round(signal,5)
            r['focusWeight']=round(1+.5*float(np.tanh(2.3*(signal-1.7))),5)
    for i,r in enumerate(final):
        if rows[i]['group'] not in testRelated:r['group']=rows[i]['group']
        if i in test:assert np.array_equal(image[i],x[i]) and r['crop']==old[i]['crop']
        assert r['resized']==sha(image[i]) and old[i]['record']==r['record']
    assert len(final)==len(set(r['resized'] for r in final))
    for key in ('group','source192','record','owner','session','md5','resized','sha256'):
        assert not {r[key] for r in final if r[key] and r['split']=='train'}&{r[key] for r in final if r[key] and r['split']=='test'}
    for file in ('CREDITS.txt','LICENSE-Metadata.txt'):shutil.copyfile(src/file,d/file)
    counts={k:sum('frameGain'in r and r['tag']==k for r in final) for k in AIMS}
    review=dict(base=idx['pixelHash'],testIDs=sha(image[test]),trial=name,viewPrompts=AIMS,negative=NEG,extra=MORE,
      method='visual scoring, one view per training source, test unchanged',model=aim.CHECKPOINT,
      qualityCalibration=bool(guide),changed=counts,proposed=len(aug),duplicate=len(banned),oldSplit=len(excluded),
      rejected=sorted(banned|excluded),causes=causes)
    put(d/'audit.json',review)
    put(d/'rows.json',final);np.save(d/'pixels.npy',image)
    preview(d,list(AIMS),final,image)
    preview(d,list(AIMS),[dict(r,score=r['focusWeight'])for r in final],image,'focus')
    put(d/'index.json',dict(idx,pixelHash=sha(image),audit=sha((d/'audit.json').read_bytes()),transform='Framing experiment v1. '+idx['transform']))
    print(counts,review['duplicate'],review['oldSplit'],sha(image),flush=True)
if __name__=='__main__':
    if '--vectors' in sys.argv:vectors()
    else:prepare(*sys.argv[1:])
