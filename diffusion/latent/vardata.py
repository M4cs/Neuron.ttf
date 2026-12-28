"""Seeded, split-first training data for the prelaunch Neuron experiments.
The code drawing the original artwork runs only when preparing the dataset.
"""
from detail import *
import sys, random, itertools
from collections import Counter
from PIL import Image
sys.path.append(str(ROOT.parent))
import varcast as vc
import varworld as vw
from unibank import held,UNI
from varbank import seal, historical

DATA=OUT/'vardata'
PALETTE=np.asarray(get(UNI/'codec.json')['palette'],dtype='u1')
assert (PALETTE==vc.PALETTE).all() and np.array_equal(PALETTE,vw.PALETTE)
LIGHT=['daylight','sunset','moonlight']
ROADS=['mountains','city','cherry grove','sea cliffs']
SMALL={True:2304,False:4240}
POSE_NAMES=['lean','bend','reach','pitch','gesture']
COLORS=['silver','blue','red','bronze','purple']
def hashrow(x):
    return sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def canonical(setting,action,view,light):
    return (setting,action,view,light)
def worlds():
    source=get(OUT/'unified-source/plan.json')['worlds']
    return {canonical(r['setting'],r['action'],r.get('view','profile'),r['light']):r for r in source}
def raw():
    from unibank import sources
    # Indices refer only to the training subset of the original teacher.
    dirs=sources();rows=[];views=[];masks=[]
    for kind,(meta,ids,high,low) in enumerate(dirs):
        assert digest(high/'masks.u8')==get(high/'manifest.json')['hashes']['masks.u8']
        x=np.memmap(high/'scenes.u8',mode='r',dtype='u1').reshape(-1,128,192)
        mask=np.memmap(high/'masks.u8',mode='r',dtype='u1').reshape(x.shape)
        views.append(x);masks.append(mask)
        items=[]
        for loc,k in enumerate(ids):
            t=meta[k]
            if held(t):continue
            assert t['split']=='train'
            items.append(dict(source=['cast','over'][kind],ref=loc,row=int(k),
                    **{u:t[u] for u in ('actor','design','action','color','facing','anchors','light','setting','sun','horizon')},
                    view=t.get('view','profile')))
        rows.append(items)
    return rows,views,masks
def choices(limited):
    pairs=list(vc.TRAIN_PAIRS)
    if limited:
        pairs=[p for p in pairs if p[0] in vc.ROBOTS['train'][:2] and p[1] in vc.BIKES['train'][:2]]
    return pairs
def bikes(n,limited=False):
    rng=random.Random(166111)
    pairs=choices(limited)
    realized=set()
    pose=list(itertools.product(range(len(pairs)),range(200)))
    count=0
    assert n<=len(pose)*len(COLORS)*4*len(LIGHT)
    while count<n:
        rng.shuffle(pose)
        for i,p in pose:
            robot,bike=pairs[i]
            while True:
                color=rng.choice(COLORS);paint=rng.randrange(4);light=rng.choice(LIGHT)
                key=(robot,bike,color,paint,light,p)
                if key not in realized:break
            realized.add(key)
            row=vc.controls(dict(color=color,paint=paint,light=light),p,robot,bike)
            assert vc.split_for(robot,bike)==row.pop('split')=='train'
            row.update(actor='robot',action='riding',source='varcast',design=robot,setting=ROADS[count%4])
            yield row
            count+=1
            if count>=n:return
def matched(legacy,n):
    """Legacy designs under a fresh world. One rotation through the historical bank before re-use."""
    rng=random.Random(16143)
    a,b=legacy
    stream=list(a)+list(b)
    rng.shuffle(stream)
    for i in range(n):
        if i and not i%len(stream):rng.shuffle(stream)
        yield stream[i%len(stream)].copy()
def schedule(legacy,limited=False,nrobot=2304,nold=4240):
    seeds=random.Random(47518)
    origins=worlds()
    for i,r in enumerate(itertools.chain(bikes(nrobot,limited),matched(legacy,nold))):
        k=canonical(r['setting'],r['action'],r['view'],r['light'])
        orig=origins[k]
        layout=vw.DESIGNS[r['setting']]['train']
        style=seeds.getrandbits(31)
        if r['source']=='varcast':
            # Independent light position, weather, mountain geometry and road details.
            sunX=seeds.choice([seeds.randint(10,29),seeds.randint(65,84)])
            sunY=seeds.randint(8,21);radius=seeds.randint(4,8);horizon=seeds.randint(29,39)
            cx=52
        else:
            sunX,sunY,radius=r.pop('sun')
            horizon=r.pop('horizon')
            cx=r['anchors']['hip'][0]
        design_id=seeds.randrange(len(layout))
        fac=layout[design_id%2 if limited else design_id]
        w=dict(setting=k[0],action=k[1],view=k[2],light=k[3],design=fac,style=style,
               cx=cx,floor=orig['floor'],sunX=sunX,sunY=sunY,radius=radius,horizon=horizon)
        assert not held(r)
        yield dict(subject=r,world=w)

def mapped(path,n,write=False):
    shape=(n,128,192)
    return np.memmap(path,mode='w+' if write else 'r',dtype='u1',shape=shape)

def sources_stamp(folder):
    return {p.name:digest(p) for p in sorted(folder.iterdir()) if p.suffix in ['.py','.mjs','.json']
        and p.name not in ['audit.json','report.json','check.json','scores.json','metrics.json','review.py','test.py','proof.py','verify.py','preview.py']}
def source_manifest():
    return dict(varcast=sources_stamp(ROOT.parent/'varcast'),varworld=sources_stamp(ROOT.parent/'varworld'),
                base=digest(UNI/'split.json'),code=digest(ROOT/'vardata.py'))
def reduce2(x):
    """Palette medoid for fresh examples where an independently drawn 96 raster is unavailable."""
    from nativefit import distances
    d=distances(PALETTE.tolist())
    z=x.reshape(-1,64,2,96,2).transpose(0,1,3,2,4).reshape(-1,4)
    c=np.stack([d[z[:,i,None],z].sum(1) for i in range(4)],1)
    return z[np.arange(len(z)),c.argmin(1)].reshape(-1,64,96)
def render(out,rows,inputs):
    n=len(rows);t=time.perf_counter()
    out.mkdir(exist_ok=True,parents=True)
    _,views,masks=inputs
    target=out/'record.json'
    if target.is_file():
        report=get(target)
        assert report['plan']==digest(out/'plan.json') and all(digest(out/k)==v for k,v in report['hashes'].items())
        return
    X=mapped(out/'actor.u8',n,True);Y=mapped(out/'world.u8',n,True)
    used=set();actors=set();worlds_=set()
    stamps=[];layouts=Counter();names=Counter();exactPairs=Counter()
    for i,row in enumerate(rows):
        a,w=row['subject'],row['world']
        assert w['design'] in vw.DESIGNS[w['setting']]['train']
        assert not held(a)
        if a['source'] in ('varcast','varhare'):
            if a['source']=='varhare':
                import varhare as vh
                assert a['setting']!='mountains' and vh.split_for(a['rabbit'],a['bike'],a['setting'])=='train'
                actor,parts,anchors=vh.render_train(a,rabbit=a['rabbit'],bike=a['bike'])
            else:actor,parts,anchors=vc.render(a,robot=a['robot'],bike=a['bike'])
            assert (actor==16).sum()==(parts==0).sum()
            a['anchors']=anchors
            exactPairs[a['design']+'/'+a['bike']]+=1
        else:
            j=['cast','over'].index(a['source'])
            ids=masks[j][a['row']]
            actor=np.where((ids==1)|(ids==2),views[j][a['row']],16).astype('u1')
        x=vw.render(w,w['style'],w['design'])
        if w.get('atmosphere'):
            from varworld.atmosphere import grade
            x=grade(x,w,w['atmosphere'])
        assert x.shape==actor.shape==(128,192) and actor.max()==16 and x.max()<16
        assert 350<(actor<16).sum()<22000
        X[i]=actor;Y[i]=x
        frame=np.where(actor<16,actor,x)
        h=sha256(frame).digest()
        assert h not in used,(i,'duplicate, resplit before training')
        used.add(h);actors.add(sha256(actor).digest());worlds_.add(sha256(x).digest())
        names[a['source']+'/'+a['actor']+'/'+a['design']]+=1
        layouts[w['setting']+'/'+w['design']]+=1
        stamps.append(h.hex())
        if (i+1)%2000==0:print('Drew',i+1,round(time.perf_counter()-t,2),'s',flush=True)
    X.flush();Y.flush();vc.close()
    if 'varhare' in sys.modules:sys.modules['varhare'].close()
    (out/'rows.jsonl').write_bytes(''.join(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n' for r in rows).encode())
    (out/'ids.txt').write_bytes(('\n'.join(stamps)+'\n').encode())
    hashes={k:digest(out/k) for k in ['actor.u8','world.u8','rows.jsonl','ids.txt']}
    rep=dict(plan=digest(out/'plan.json'),hashes=hashes,size=n,unique=len(used),uniqueActors=len(actors),
             uniqueWorlds=len(worlds_),sourceDesigns=dict(names),layoutFamilies=dict(layouts),robotBike=dict(exactPairs),
             seconds=time.perf_counter()-t,provenance='Original project artwork. No third-party material. Distinct renders belong to finite authored source families.')
    put(target,rep)
    print('Frozen',n,len(actors),'unique foregrounds',len(worlds_),'worlds',len(names),'actor sources',len(layouts),'layouts',round(rep['seconds'],2),flush=True)
def open_mix(key):
    out=DATA/key
    m=get(out/'record.json')
    assert m['unique']==m['size'] and m['plan']==digest(out/'plan.json')
    assert all(digest(out/k)==v for k,v in m['hashes'].items())
    a=[json.loads(b) for b in (out/'rows.jsonl').read_bytes().splitlines()]
    assert len(a)==m['size']
    return a,mapped(out/'actor.u8',len(a)),mapped(out/'world.u8',len(a))
def prepare(key,nrobot,nold,limited=False,pilot=False):
    inputs=raw()
    rows=list(schedule(inputs[0],limited,nrobot,nold))
    if pilot:
        print('Planned',len(rows),Counter(r['subject']['source'] for r in rows),len(set(r['world']['design'] for r in rows)),hashrow(rows))
        return
    out=DATA/key
    out.mkdir(exist_ok=True,parents=True)
    meta=dict(limited=limited,nrobot=nrobot,nold=nold,selection=hashrow(rows),source=source_manifest(),
              holdouts='All explicit reserved triples, original design holdouts, robot & bike source holdouts, held robot-bike pairs and held landscape layouts.')
    if (out/'record.json').exists():
        existing=get(out/'plan.json')
        assert all(existing[k]==v for k,v in meta.items() if k!='source')
    else:seal(out,'plan.json',meta)
    render(out,rows,inputs)

if __name__=='__main__':
    p=argparse.ArgumentParser(__doc__)
    p.add_argument('key')
    p.add_argument('--nrobot',type=int,default=2304)
    p.add_argument('--nold',type=int,default=4240)
    p.add_argument('--limited',action='store_true')
    p.add_argument('--pilot',action='store_true')
    a=p.parse_args()
    prepare(**vars(a))
