"""Factor a learned field into composable local categorical evidence.

Every registered character distribution independent of the setting.
Every environment distribution independent of who visits it. A patch
that straddles them is assigned a soft foreground evidence code. The
font receives two dictionaries and a small assignment table to compute
their joint prior; it never stores a subject by place scene array.
"""
from pathlib import Path
import argparse,time,shutil,collections
import torch
import numpy as np
from grammar import grammar,ACTIONS,PLACES,LIGHTS,Parse
from compose import Planner
from project import Fields,blocks,kmeans
from codec import read,write,assign,digest
def patches(x):
    return x.reshape(-1,32,2,48,2,x.shape[-1]).transpose(2,3).reshape(-1,4,x.shape[-1])
def split(ink,fg):
    # Categorical forecaster plus probability of empty space per subcell.
    v=patches(torch.cat([ink*fg,1.-fg],-1))
    empty=v[:,:,16].amin(1)>.94
    full=v[:,:,16].amax(1)<.06
    return v,empty,full
def profile(fields,meta):
    planner=Planner(fields.named)
    tags=[];right=[]
    for s in meta['subjects']:
        for j in range(16):
            # Canonical character lighting is held fixed to decouple scene
            # choices. All colors and poses remain from the fitted model.
            case=(s['phrase'],s['actor'],s['action'],'pine lake','sunset',s['color'])
            row,f=planner.plan(case,j)
            right.append(f);tags.append(row)
    return fields.encode(tags),np.array(right)
def backgrounds(fields,meta):
    planner=Planner(fields.named)
    tags=[];right=[]
    # The world tower sees only setting, light, pose and layout variables.
    # Use training quartiles for the second bank of sky positions.
    for action in ACTIONS:
        for setting in meta['settings']:
            light=setting['light'];place=setting['setting']
            case=('', 'robot',action,place,light,None)
            skies=planner.points('robot',action,place,light)[2]
            rows=[r for r in fields.named if r['setting']==place and r['light']==light]
            for j in range(4):
                row,f=planner.plan(case,0)
                if j>=2:
                    for k,q in [('sunX',.825),('sunY',.23),('horizon',.76)]:
                        u=sorted(r[k] for r in rows)
                        row[k]=u[int(len(u)*q)]
                tags.append(row)
                right.append(bool(j%2))
    return fields.encode(tags),np.array(right)
@torch.no_grad()
def encode_actors(fields,actors,centers,detail):
    tags,flip=actors
    out=[];n=len(centers)
    for ix in blocks(np.arange(len(tags)),32):
        ink,fg,_=fields.predict(tags[ix],flip[ix],separate=True)
        v,empty,full=split(ink,fg)
        mixed=~(empty|full)
        result=torch.full((len(v),),n,dtype=torch.long,device=v.device)
        h=v[full,:,:16]
        result[full]=assign((h/h.sum(-1,keepdims=True).clamp_min(.00001)).sqrt().reshape(-1,64),centers)[0]
        result[mixed]=n+1+assign(v[mixed].sqrt().reshape(-1,68),detail)[0]
        out.append(result.cpu().numpy().astype('<u2'))
    return np.concatenate(out).reshape(len(tags),32,48)
@torch.no_grad()
def encode_world(fields,worlds,centers):
    tags,flip=worlds
    out=[]
    for ix in blocks(np.arange(len(tags)),32):
        _,_,bg=fields.predict(tags[ix],flip[ix],separate=True)
        out.append(assign(patches(bg).sqrt().reshape(-1,64),centers)[0].cpu().numpy().astype('<u2'))
    return np.concatenate(out).reshape(len(tags),32,48)
@torch.no_grad()
def link(centers,detail):
    # When a patch has evidence from both models, use the same nearest
    # conditional distribution as on the training set. This involves no
    # images. A column of this table stands for a mixed local observation.
    color=detail.reshape(-1,4,17).square()
    color=color/color.sum(-1,keepdims=True)
    pigment=color[None,:,:,:16];alpha=color[None,:,:,16:]
    background=centers.reshape(-1,4,16).square()
    background=background/background.sum(-1,keepdims=True)
    out=[]
    for ids in torch.arange(len(centers),device=centers.device).split(48):
        joined=pigment+background[ids,None]*alpha
        mix=assign(joined.sqrt().reshape(-1,64),centers)[0].reshape(len(ids),-1)
        out.append(torch.cat([ids[:,None],mix],1).cpu().numpy().astype('<u2'))
    return np.concatenate(out)
@torch.no_grad()
def run(a):
    t=time.time();rng=np.random.default_rng(3967)
    base=a.base;dest=base.parent/a.name
    dest.mkdir(exist_ok=True,parents=True)
    m=read(base/'prior.json')
    for key in ('figure','actor','world','joints'):
        assert m[key]==digest(base.parent/(key+'.npz'))
    assert digest(base/'transition.u16')==read(base/'export-check.json')['transition']
    f=Fields(base.parent,a.device,True)
    centers=torch.as_tensor(np.load(base/'project.npz')['centers'],device=a.device)
    ids=rng.permutation(len(f.train))[:a.fit]
    vectors=[]
    for ix in blocks(ids,32):
        flip=rng.integers(0,2,len(ix))
        ink,fg,_=f.predict(f.tags[ix],flip,ix,True)
        v,empty,full=split(ink,fg)
        vectors.append(v[~(empty|full)].sqrt().reshape(-1,68))
    x=torch.cat(vectors)
    print('fit soft seams',x.shape,flush=True)
    detail=kmeans(x,a.mixed,16,9408)
    meta=grammar()
    actors=profile(f,meta);worlds=backgrounds(f,meta)
    letter=encode_actors(f,actors,centers,detail)
    place=encode_world(f,worlds,centers)
    print('factor shapes',letter.shape,place.shape,round(time.time()-t,2),flush=True)
    fusion=link(centers,detail)
    print('fusion table',fusion.shape,round(time.time()-t,2),flush=True)
    letter.tofile(dest/'actors.u16')
    place.tofile(dest/'worlds.u16')
    fusion.tofile(dest/'fusion.u16')
    np.savez_compressed(dest/'factors.npz',characterTags=actors[0],characterRight=actors[1],worldTags=worlds[0],worldRight=worlds[1],mixedCenters=detail.cpu().numpy())
    model=read(base/'prior.json')
    for key in ('globalCounts','root'):model.pop(key)
    model.update(composition=meta,base=base.name,A=len(letter),W=len(place),mix=a.mixed,calibrate=a.fit)
    for name in ['independent.u16','transition.u16','sampler.json','export-check.json']:
        shutil.copyfile(base/name,dest/name)
    write(dest/'prior.json',model)
    keys=['actors.u16','worlds.u16','fusion.u16','factors.npz','prior.json','transition.u16','sampler.json']
    write(dest/'lock.json',{k:digest(dest/k) for k in keys})
    print('fraction of sites by learned evidence',dict(background=float((letter==len(centers)).mean()),overlap=float((letter>len(centers)).mean()),figure=float((letter<len(centers)).mean())),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('base',type=Path);p.add_argument('name')
    p.add_argument('--device',default='cuda' if torch.cuda.is_available() else 'cpu')
    p.add_argument('--mixed',type=int,default=1600)
    p.add_argument('--fit',type=int,default=1300)
    a=p.parse_args();torch.set_num_threads(1);torch.backends.cuda.matmul.allow_tf32=False
    run(a)
