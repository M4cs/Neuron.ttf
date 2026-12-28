"""Project the stored CPU teacher probabilities without reading any source colors."""
from stages import *
from varplanes import Artwork
import torch
torch.set_num_threads(1)
@torch.no_grad()
def predict(name,rows):
    folder=OUT/'vardata'/name
    d=get(folder/'fit.json')
    assert d['checkpoint']==digest(folder/'teacher.npz')
    model=Artwork(d)
    with np.load(folder/'teacher.npz') as z:model.load_state_dict({k:torch.as_tensor(z[k]) for k in model.state_dict()})
    model.eval()
    tags=[]
    for r in rows.values():
        a=[r[k] for k in d['keys']]
        tags.append([d['structures'].index(a[:2]),d['detail'].index(a[:3])]+[d['vocab'][k].index(e) for k,e in zip(d['keys'],a)])
    outputs=[]
    for q in torch.tensor(tags,dtype=torch.int32).split(4):
        n=len(q)
        logits=model(q.repeat_interleave(6144,0),torch.arange(6144,dtype=torch.int32).repeat(n))
        prob=logits.view(n,64,96,d['channels'],2,2,d['n']).permute(0,3,1,4,2,5,6).reshape(n,d['channels'],128,192,d['n']).softmax(-1)
        outputs.extend(prob.numpy())
    ping(name,len(rows))
    return dict(zip(rows,outputs))
def soft():
    bodies={r['actor']:plan['people'][r['actor']] for r in records}
    locs={r['world']:plan['worlds'][r['world']] for r in records}
    # Only names, design controls and anchor coordinates are read for projection.
    br=birds.load('train',parts=False)[0]
    lookup={(r['legacyId'],r['layout']):dict(r,variant=0,tone=0) for r in br}
    heads={(r['noun'],r['layout']):lookup[r['noun'],r['layout']] for r in records}
    feather=predict('feathers',bodies)
    portraits=predict('aviary',heads)
    bg={}
    for name in ('valleys','seasons'):
        bg.update(predict(name,{k:v for k,v in locs.items() if v['kind']==name}))
    for r in records:
        a=r['actor'];w=r['world'];h=(r['noun'],r['layout'])
        back,front=feather[a]
        head=birds.place(portraits[h][0],*bodies[a]['anchors']['face'])
        actor=front.copy()
        for layer in [head,back]:
            actor[...,:16]+=actor[...,16:]*layer[...,:16]
            actor[...,16:]*=layer[...,16:]
        yield actor,bg[w][0]
def smalltiles(x):
    # 2x2 patch-major labels, image-major then row-major
    return x.reshape(-1,64,2,96,2).transpose(0,1,3,2,4).reshape(-1,4)
def enlarge(x):return x.reshape(-1,64,96,2,2).transpose(0,1,3,2,4).reshape(-1,128,192)
def teacher_controls():
    P,J=posteriors()
    wc=np.load(OUT/'varjoint50/distribution.npz')['centers'].astype('f4')
    mc=np.load(BASE/'factors.npz')['mixedCenters'].astype('f4')
    bg=safe(wc.reshape(-1,16,16)**2)
    trans=safe(mc.reshape(-1,16,17)**2)
    stamps={};calls=[]
    for r,(actor,scene) in zip(records,soft()):
        key=(r['actor'],r['noun'],r['world'])
        calls.append(key)
        if key not in stamps:stamps[key]=(actor,scene)
    inverse=np.array([list(stamps).index(k) for k in calls])
    first=[calls.index(k) for k in stamps]
    fg=tiles(np.stack([v[0] for v in stamps.values()]))
    clear=tiles(np.stack([v[1] for v in stamps.values()]))
    raw=fg[...,:16]+fg[...,16:]*clear
    mixed0=mixed[first]
    f0=fused[first]
    bg0=worlds[first]
    a0=actors[first]
    assert np.array_equal(f0[inverse],fused)
    assert np.array_equal(a0[inverse],actors)
    act=fg[mixed0]
    pooled=trans[a0[mixed0]-R-1]
    coarse=bg[bg0[mixed0]]
    def choose(q):return best(q,J)
    r=f0.copy()
    rep=tapes()
    pred=undo(raw.argmax(-1).astype('u1'))[inverse]
    out=dict(teacherMode=pred)
    def project(name,prob):
        r[mixed0]=choose(prob)
        out[name]=rep(r[inverse])
        ping(name)
    project('fullWorldOnly',pooled[...,:16]+pooled[...,16:]*clear[mixed0])
    project('fullActorOnly',act[...,:16]+act[...,16:]*coarse)
    project('fullMixed',raw[mixed0])
    r[~mixed0]=choose(raw[~mixed0])
    out['fullPrism']=rep(r[inverse])
    out['fullPrismMode']=decoded(P,r[inverse])
    r[mixed0]=best(raw[mixed0],P)
    out['fullSpokeHamming']=rep(r[inverse])
    np.savez_compressed(ROOT/'teachers.npz',**out)
    np.savez_compressed(ROOT/'layers.npz',actor=undo(fg.argmax(-1).astype('u1'))[inverse],scene=undo(clear.argmax(-1).astype('u1'))[inverse])
    ref,z=masks()
    for k,x in out.items():
        scores=evaluate(ref,z,x)
        ping(k,*[f'{q}={scores[q]}' for q in ['all','ink','mixed','eye','spoke','gap']])
if __name__=='__main__':teacher_controls()

