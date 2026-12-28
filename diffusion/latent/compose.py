"""Compile prompt categories and seeds into predicted distribution IDs.

Generation uses two neural fields, trained categorical distributions and
independent tape symbols. No per-image appearance controls or anchors are
read here. The small set of variants is scheduled across training-derived
design and gesture classes. Authored choices are listed explicitly below.
"""
from pathlib import Path
from collections import Counter
import argparse,hashlib,copy,json,sys
import torch,numpy as np
from codec import write,read,digest,assign
from project import Fields,blocks
CASES=[
 ('a lonely robot fishing beneath a cherry blossom tree at sunset','robot','fishing','cherry pond','sunset',None),
 ('a purple winged fox','fox','flying','pine lake','moonlight','purple'),
 ('a robot reading beside a pine forest lake at dawn','robot','reading','pine lake','dawn',None),
 ('a fox playing guitar in a quiet harbor at sunset','fox','playing guitar','harbor','sunset',None),
 ('a toad flying over a city canal in the moonlight','toad','flying','canal','moonlight',None),
 ('a blue toad fishing beside a pine forest lake','toad','fishing','pine lake','daylight','blue'),
 ('a fox reading beneath a cherry blossom tree','fox','reading','cherry pond','daylight',None),
 ('a winged robot over a quiet harbor at dawn','robot','flying','harbor','dawn',None),
 ('a toad playing guitar beneath a cherry blossom tree','toad','playing guitar','cherry pond','sunset',None),
 ('a fox fishing beside a city canal at dawn','fox','fishing','canal','dawn',None),
 ('a robot playing guitar by the water at night','robot','playing guitar','pine lake','moonlight',None),
 ('a toad reading in a quiet harbor','toad','reading','harbor','daylight',None),
]
ALIASES=[
 ['a robot fishing','a robot fishing at sunset','a robot fishing under a cherry blossom tree','a lonely robot fishing'],
 ['a flying purple fox','a purple fox with wings','a purple fox flying'],
 ['a robot reading','a robot reading a book','a robot reading by a lake'],
 ['a fox playing guitar','a fox playing the guitar','a fox playing a guitar'],
 ['a toad flying','a flying toad','a toad with wings'],
 ['a toad fishing','a blue toad fishing'],
 ['a fox reading','a fox reading a book'],
 ['a winged robot','a robot flying','a flying robot'],
 ['a toad playing guitar','a toad playing the guitar'],
 ['a fox fishing','a fox fishing at dawn'],
 ['a robot playing guitar','a robot playing the guitar'],
 ['a toad reading','a toad reading a book']]
def pick(attrs,key):
    return Counter(r[key] for r in attrs).most_common(1)[0][0]
def middle(attrs,key):return sorted(r[key] for r in attrs)[len(attrs)//2]
class Planner:
    def __init__(self,rows):
        self.rows=rows
        self.cache={}
    def points(self,actor,action,place,light):
        key=actor,action,place,light
        if key in self.cache:return self.cache[key]
        persons=[r for r in self.rows if r['actor']==actor]
        actions=[r for r in self.rows if r['action']==action]
        landscapes=[r for r in self.rows if r['setting']==place and r['light']==light]
        centers={k:middle(actions,k) for k in ('hipX','hipY')}
        centers.update({k:middle(landscapes,k) for k in ('sunX','sunY','horizon')})
        centers['pose']=pick(actions,'pose')
        out=(persons,actions,centers)
        self.cache[key]=out
        return out
    def plan(self,case,n):
        text,actor,action,place,light,color=case
        persons,actions,center=self.points(actor,action,place,light)
        designs=sorted(set(r['design'] for r in persons))
        # Stratify the first ten roots over designs and postures without
        # changing camera, position or sun. Remaining roots include mirrors.
        design=designs[n%len(designs)]
        family=[r for r in persons if r['design']==design]
        poses=sorted(set(t['gesture'] for t in actions))
        move=poses[(n//4+3*n)%len(poses)]
        moving=[r for r in actions if r['gesture']==move]
        posture=sorted(Counter((r['neckX'],r['neckY'],r['reach']) for r in moving).most_common(6))
        nx,ny,reach=posture[(n*5+n//4)%len(posture)][0]
        clothes=sorted(set(r['outfit'] for r in family))
        colors=[k for k,_ in Counter(r['color'] for r in family).most_common()]
        tint=color or colors[0 if n<4 else ((n//4+n)%min(4,len(colors)))]
        wings=sorted(set(t['wings'] for t in actions))
        row=dict(**center,actor=actor,design=design,action=action,setting=place,light=light,
          color=tint,gesture=move,reach=reach,neckX=nx,neckY=ny,outfit=clothes[(n+n//4)%len(clothes)],wings=wings[(n//4+n)%len(wings)])
        return row,n>=10
def generate(a):
    path=a.path;dest=path/a.name
    m=read(dest/'prior.json')
    fields=Fields(path,a.device,'figure' in m)
    for key in (['actor','world','figure','joints'] if fields.posture else ['actor','world']):
        assert digest(path/(key+'.npz'))==m[key]
    project=dest/'project.npz'
    assert digest(project)==m['project']
    centers=torch.as_tensor(np.load(project)['centers'],device=a.device)
    plan=Planner(fields.named)
    prompts=[];roots=[];cases=[];seeds=[];aliases={};tags=[];flips=[]
    for p,case in enumerate(CASES):
        text=case[0];prompts.append(text)
        local=[]
        for n in range(a.variants):
            row,flip=plan.plan(case,n)
            local.append(len(tags));tags.append(row);flips.append(flip)
            cases.append(dict(prompt=p,attributes=row,reversed=flip))
        roots.append([local[i%len(local)] for i in range(32)])
        for k in ALIASES[p]:aliases[k]=text
    tags_encoded=fields.encode(tags)
    result=[]
    for ix in blocks(np.arange(len(tags)),40):
        x=fields.features(tags_encoded[ix],np.array(flips)[ix])
        result.append(assign(x,centers)[0].cpu().numpy().reshape(-1,32,48))
    grids=np.concatenate(result).astype('<u2')
    m.update(prompts=prompts,aliases=aliases,root=roots,globalCounts=[1]*len(tags),structural=True)
    write(dest/'prior.json',m)
    write(dest/'plans.json',cases)
    grids.tofile(dest/'clusters.u16')
    print(len(prompts),'prompts',len(aliases),'aliases',grids.shape,len(np.unique(grids)),'distributions used')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('path',type=Path)
    p.add_argument('name')
    p.add_argument('--variants',type=int,default=16)
    p.add_argument('--device',default='cuda' if torch.cuda.is_available() else 'cpu')
    a=p.parse_args();torch.set_num_threads(1);torch.backends.cuda.matmul.allow_tf32=False
    generate(a)
