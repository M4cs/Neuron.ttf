"""Nested 10k and 50k scenarios with the same split, palette, views and design families."""
from vardata import *
import varhare as vh
SCALES={'joint10':(2160,2224),'joint50':(15360,15824)}
def riders(n,kind):
    robot=kind=='varcast'
    api=vc if robot else vh
    pairs=api.TRAIN_PAIRS
    assert len(pairs)==12
    colors=COLORS if robot else vh.COLORS
    motion=list(itertools.product(range(len(pairs)),range(200)))
    rng=random.Random(6717 if robot else 7585)
    used=set()
    roads=ROADS if robot else ROADS[1:]
    while len(used)<n:
        rng.shuffle(motion)
        for i,code in motion:
            if len(used)>=n:return
            design,bike=pairs[i]
            while True:
                color=rng.choice(colors);paint=rng.randrange(4);light=rng.choice(LIGHT)
                key=(design,bike,color,paint,light,code)
                if key not in used:break
            used.add(key)
            setting=rng.choice(roads)
            a=api.controls(dict(color=color,paint=paint,light=light),code,design,bike)
            assert a.pop('split')=='train'
            a.update(actor='robot' if robot else 'rabbit',design=design,action='riding',source=kind,setting=setting)
            assert not held(a)
            yield a
def frames(items,source):
    # Independent streams per domain make each smaller group's list a true prefix.
    rng=random.Random(dict(varcast=42671,varhare=62602,legacy=62130)[source])
    orig=worlds()
    for a in items:
        s=a['setting'];layout=rng.choice(vw.DESIGNS[s]['train'])
        light=a['light'];act=a['action'];view=a['view']
        floor=orig[s,act,view,light]['floor']
        if source=='legacy':
            sx,sy,rad=a.pop('sun')
            h=a.pop('horizon')
            cx=a['anchors']['hip'][0]
        else:
            sx=rng.choice([rng.randint(10,28),rng.randint(66,83)])
            sy=rng.randint(9,18);rad=rng.randint(5,8)
            h=rng.randint(32,40);cx=52
        w=dict(setting=s,action=act,light=light,view=view,design=layout,style=rng.getrandbits(31),sunX=sx,
               sunY=sy,radius=rad,horizon=h,floor=floor,cx=cx,atmosphere='distance')
        yield dict(subject=a,world=w)
def joint(key):
    d=DATA/key;d.mkdir(parents=True,exist_ok=True)
    n,old=SCALES[key]
    original=raw()
    parts=[list(frames(riders(n,k),k)) for k in ['varcast','varhare']]
    parts.append(list(frames(matched(original[0],old),'legacy')))
    rows=list(itertools.chain.from_iterable(parts))
    assert 3456+len(rows)==int(key[5:])*1000
    stamp=source_manifest()
    stamp.update(varhare=sources_stamp(ROOT.parent/'varhare'),joint=digest(ROOT/'varjoint.py'))
    small=[hashrow(p[:q]) for p,q in zip(parts,[2160,2160,2224])]
    plan=dict(limited=False,nrobot=n,nhare=n,nold=old,selection=hashrow(rows),prefix=small,source=stamp,
          exclusions='Varcast + Varhare split before pose expansion. 0..199 training, 200..215 held. No rabbits riding in mountains, no robot riding by pine lake. Historical held triples excluded across all domains. No test designs or test design pairs.',
          inherited=digest(UNI/'split.json'),contrast='distance')
    assert not any(held(r['subject']) for r in rows)
    assert all(len({r['subject']['design'] for r in p})==4 for p in parts[:2])
    if key=='joint50':
        assert small==get(DATA/'joint10/plan.json')['prefix']
    if (d/'record.json').exists():
        assert plan['selection']==get(d/'plan.json')['selection']
    else:seal(d,'plan.json',plan)
    print('Frozen',key,'new rows',len(rows),'split',plan['selection'],flush=True)
    render(d,rows,original)
    if key=='joint50':
        small=set((DATA/'joint10/ids.txt').read_text().splitlines())
        big=set((d/'ids.txt').read_text().splitlines())
        assert len(small)==6544 and small<=big and len(big)==46544
        print('All 10,000 small rows retained pixel-for-pixel in 50,000',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('key',choices=list(SCALES))
    joint(p.parse_args().key)
