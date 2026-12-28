"""Reusable actor and world banks for joint knowledge consolidation.

A foreground is shared across environments. A world layout depends on
the type of ground and camera, independently of animal and color. Teacher
selection is an offline convention. No runtime program chooses a font.
"""
from detail import *
import castplan, overplan
from unigram import dictionary,template,FEATURED,og,cg
from itertools import product

def controls(cf,of,ci,oi,slots=10,worlds=3):
    g=dictionary(slots,worlds)
    route=g['routing']
    cast=castplan.Planner(cf.meta,[cf.named[i] for i in ci])
    road=overplan.Planner([of.annotations[i] for i in oi])
    scenes=get(OUT/'sky-v/coarse/layout.json')
    climates=list(product(og.PLAN['views'],og.PLAN['lights']))
    people=[];land=[];registry={};paths={}
    rng=np.random.default_rng(601133)
    def character(h,view,light,t):
        actor,act,color=h['actor'],h['action'],h['color']
        if actor=='scene':
            if 'empty' not in registry:
                registry['empty']=len(people)
                people.append(dict(kind='empty'))
            return registry['empty']
        if act=='riding' or actor in og.PLAN['actors'] and act in og.ACTS:
            # Profile gets ten gestures, high and low cameras repeat two.
            s=t if view=='profile' else t%2
            key=('over',actor,act,color,view,light,s)
            if key not in registry:
                transfer=actor not in og.PLAN['actors']
                # The shared body teacher has no rabbit/cat/owl anatomy.
                # Pose, coat and limbs borrow its fox basis. The new head
                # field learns identity and color roles from Cast only.
                shape={**h,'actor':'fox'} if transfer else h
                u=road.figure(shape,dict(view=view,light=light),s)
                if transfer:
                    u.update(profile=cg.PLAN['actors'][actor]['train'][s%3],identity=actor)
                    if actor=='rabbit':u['hy']=max(19-u['cy'],u['hy'])
                registry[key]=len(people)
                people.append(dict(kind='over',**u))
        else:
            # The Cast actor field has no view or light embedding.
            key=('cast',actor,act,color,t)
            if key not in registry:
                registry[key]=len(people)
                people.append(dict(kind='cast',**cast.plan(h,t)))
        return registry[key]
    def backdrop(act,s,i):
        if s['setting'] in og.PLAN['settings']:
            surface=act if act in og.ACTS else {'reading':'fishing','playing guitar':'driving','playing keys':'driving','flying':'riding'}[act]
            key=surface,s['setting'],s['view'],s['light'],i
            if key not in paths:
                paths[key]=len(land)
                land.append(dict(kind='over',**road.landscape(surface,s,i)))
        else:
            surface='driving' if act=='riding' else act
            key=surface,s['setting'],s['light'],i
            if key not in paths:
                j=scenes['names'].index(list(key[:-1]))
                pose=scenes['poses'][j*8+2*i]
                assert [pose[k] for k in ('action','setting','light')]==list(key[:-1])
                paths[key]=len(land)
                land.append(dict(kind='sky',style=int(rng.integers(1,2**31)),**pose))
        return paths[key]
    route['actorIds']=[[character(h,v,l,t) for v,l in climates for t in range(slots)] for h in g['subjects']]
    route['worldIds']=[[backdrop(act,s,t) for t in range(worlds)] for act in g['actions'] for s in g['settings']]
    assert all(not {'id','source','seed','variant','split'}.intersection(r) for r in people+land)
    return g,people,land

def describe(g,people,land,prompt,seed):
    i,j=og.Parse(g)(prompt)
    a,w=og.select(g,i,j,seed&31)
    h=g['subjects'][i];r=people[a];s=land[w]
    return dict(prompt=prompt,actor=h['actor'],action=h['action'],color=h['color'],
        person=a,world=w,setting=s['setting'],light=s['light'],body=r.get('actor'),
        design=r.get('profile',r.get('design')),camera=r.get('view','fixed'),surface=s['action'])
