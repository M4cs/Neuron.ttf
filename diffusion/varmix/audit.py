"""Independent CPU replay and source/transfer separation checks."""
from pathlib import Path
import sys,os,json,itertools,hashlib
from collections import defaultdict,Counter
from functools import lru_cache
for k in ('OPENBLAS','MKL','NUMEXPR','OMP'):os.environ[k+'_NUM_THREADS']='1'
sys.dont_write_bytecode=True
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import varmix, varweather, varvalley, varplume, varfur, varbirds, varmuzzles, varskeleton
def sha(x):return hashlib.sha256(x).hexdigest()
def normals():
    posed={}
    for source in (varbirds,varmuzzles):
        for asleep in ([False] if source==varbirds else [False,True]):
            if source==varbirds:r,x,_=source.load('train')
            else:r,x=source.load('train',sleeping=asleep)
            for rec,head in zip(r,x):
                assert rec['split']=='train' and rec['layout']<3
                posed[(source.__name__,rec['id'],asleep)]=(rec,head)
    worlds={}
    for source in (varweather,varvalley):
        r,x=source.load('train')
        for rec,img in zip(r,x):
            assert rec['split']=='train' and rec['layout']<3
            worlds[source.__name__,rec['id']]=(rec,img)
    bodies={s.__name__:s.load(verify=True) for s in (varplume,varfur)}
    assert varplume.PARTS==varfur.PARTS==varskeleton.PARTS
    return posed,bodies,worlds
@lru_cache(maxsize=16)
def apparatus(action,gesture,color):
    return varskeleton.layers(dict(action=action,gesture=gesture,color=color,design='ridge'))
def boxes(pose):
    a=pose['action']
    if a not in ('driving','riding','cycling','skateboarding','surfing','snowboarding'):return
    q=apparatus(a,pose['gesture'],pose.get('equipment',pose.get('equipmentColor')))
    p=varskeleton.PARTS
    for side in ('far','near'):
        if a in ('cycling','riding','driving'):
            control=(q.controlsParts==p[side+'Grip']) if a!='cycling' else ((q.controlsParts==p['handlebar'])|(q.frameParts==p['handlebar']))
            yield side+'Grip',p[side+'Hand'],control
            if a=='cycling':yield side+'Pedal',p[side+'Foot'],q.seatParts==p[side+'Pedal']
            elif a=='riding' and side=='near':yield side+'Peg',p[side+'Foot'],q.bindingParts==p['footpeg']
        else:yield side+'Contact',p[side+'Foot'],(q.frameParts==p['rail'])|(q.frameParts==p['board'])
def distance(a,b):
    x,y=np.argwhere(a),np.argwhere(b)
    if not len(x) or not len(y):return 99
    return int(np.abs(x[:,None,:]-y[None,:,:]).max(2).min())
def transfer_stats(rows):
    splits=[[r for r in rows if r['split']==s] for s in varmix.SPLITS]
    expected=set(itertools.product(varmix.NOUNS,varmix.ACTIONS))
    result={}
    for s,subset in zip(varmix.SPLITS,splits):
        pairs=Counter((r['noun'],r['action']) for r in subset)
        assert set(pairs)==(expected-varmix.HELD if s=='train' else varmix.HELD)
        assert set(pairs.values())=={36}
        assert set(r['layout'] for r in subset)=={0,1,2}
        assert set(r['worldLayout'] for r in subset)=={0,1,2}
        assert set(r['gesture'] for r in subset)==set(range(6))
        assert set(Counter(r['foreground'] for r in subset).values())=={2}
        result[s]=dict(rows=len(subset),pairs=len(pairs),distinctHeads=len({r['proof']['head']['sha256'] for r in subset}),
            distinctBackgrounds=len({r['proof']['world']['sha256'] for r in subset}),foregrounds=len({r['foreground'] for r in subset}))
    group={
     'frames':lambda r:r['sha256'],
     'source':lambda r:r['source'],
     'foregrounds':lambda r:r['foreground'],
     'actorAction':lambda r:(r['noun'],r['action']),
     'captions':lambda r:r['caption'],
     'bodyIdentity':lambda r:(r['proof']['body']['bank'],r['proof']['body']['id']),
     'portraitId':lambda r:(r['proof']['head']['bank'],r['proof']['head']['id']),
     'headLabels':lambda r:r['proof']['head']['sha256'],
     'worlds':lambda r:r['proof']['world']['sha256'],
     'motions':lambda r:r['action'],
     'actors':lambda r:r['noun']}
    overlaps={}
    for k,fn in group.items():
        a,b=[{fn(r) for r in data} for data in splits]
        overlaps[k]=len(a&b)
        if k in ('frames','source','foregrounds','actorAction','captions'):assert not (a&b)
        if k in ('actors','motions','portraitId'):assert a==b
    result['overlapCounts']=overlaps
    return result
def main():
    records,images=varmix.load(None)
    assert len(images)==9360 and len({r['sha256'] for r in records})==9360
    report=transfer_stats(records)
    heads,bodies,worlds=normals();seen=set();pairs=Counter();references=Counter()
    checks=defaultdict(Counter);failures=defaultdict(list);worst=defaultdict(int)
    border=Counter();bows=Counter();sky=Counter();covers=defaultdict(list)
    for row,image in zip(records,images):
        stage=row['split'];t=row['proof'];act=row['action']
        h,b,w=(t[k] for k in ('head','body','world'))
        person,portrait=heads[h['bank'],h['id'],row['closedEyes']]
        frame=bodies[b['bank']]
        pose=frame.rows[b['id']]
        setting,base=worlds[w['bank'],w['id']]
        assert (person['noun'],person['layout'],person['source'])==(row['noun'],row['layout'],h['key'])
        assert pose['split']=='train' and pose['source']==b['key'] and pose['id']==b['id']
        assert row['closedEyes']==(act=='sleeping' and row['family']=='mammals')
        assert all(pose[k]==row[k] for k in ('action','design','color','gesture','face','neck'))
        assert all(setting[k]==row[k] for k in ('setting','variant','light')) and setting['layout']==row['worldLayout']
        assert sha(base)==w['sha256'] and sha(portrait)==h['sha256']
        references[stage]+=1
        assert h['bank']==('varbirds' if row['family']=='feathers' else 'varmuzzles')
        assert b['bank']==('varplume' if row['family']=='feathers' else 'varfur')
        assert person['legacyId']==row['legacyId']
        if h['bank']=='varbirds':
            assert row['design']==varplume.form(row['noun'])
            assert row['color']==varplume.plumage(row['noun'],row['layout'])
        else:
            assert row['design']==person['furDesign'] and row['color']==person['furColor']
        idx=pose['id'];back,front=frame.back[idx],frame.front[idx]
        x,y=row['face']
        mask=portrait!=16
        v,u=np.nonzero(mask)
        xx,yy=u+2*(x-48),v+2*(y-24)
        assert 0<xx.min()<=xx.max()<191 and 0<yy.min()<=yy.max()<127
        # Scatter the raw head samples directly onto a private copy.
        fg=back.copy()
        fg[yy,xx]=portrait[v,u]
        np.copyto(fg,front,where=front!=16)
        assert sha(fg)==row['foreground']
        reconstructed=base.copy()
        np.copyto(reconstructed,fg,where=fg!=16)
        assert np.array_equal(reconstructed,image) and sha(image)==row['sha256']
        if 'bandPixels' in row:
            colors=int(np.count_nonzero(row['bandPixels']))
            bows[colors]+=1
            if colors<8:failures['hiddenInnerBand'].append(row['id'])
            if (row['noun'],act)==('pelican','cycling'):sky[colors]+=1
        if row['foreground'] in seen:continue
        seen.add(row['foreground'])
        part=frame.backParts[idx].copy()
        part[yy,xx]=255
        high=frame.frontParts[idx]
        np.copyto(part,high,where=high>0)
        assert round(float((part==255).sum()/len(xx)),6)==row['visibleHead']
        covers[act].append(row['visibleHead'])
        if act=='driving':
            q,z=pose['anchors']['hip'];cut=part[2*z-3:2*z+5,2*q-3:2*q+5]
            assert (cut==varskeleton.PARTS['door']).any() and not (cut==varskeleton.PARTS['torso']).any()
            border['doorAtHip']+=1
        for name,expected,physical in boxes(pose):
            px,py=pose['anchors'][name]
            tx,ty=round(px*2),round(py*2)
            region=(slice(ty-5,ty+6),slice(tx-5,tx+6))
            target=physical[region]
            limb=part[region]==expected
            d=distance(target,limb)
            # Move the limb sample window 12 logical units as a negative check.
            dx=24 if tx<96 else -24
            control=distance(target,part[ty-5:ty+6,tx+dx-5:tx+dx+6]==expected)
            slot=act+'/'+name
            checks[slot]['count']+=1
            pairs[stage]+=1
            checks[slot]['within1']+=int(d<=1)
            checks[slot]['within2']+=int(d<=2)
            checks[slot]['offsetWithin2']+=int(control<=2)
            worst[slot]=max(worst[slot],d)
            if d>2:failures[slot].append(row['id'])
    report.update(contacts=checks,worstDistance=worst,issues=failures,occlusion=border,
        rainbowVisibleBands=bows,pelicanCyclingRainbowVisibleBands=sky,
        headVisibility={k:dict(count=len(v),minimum=min(v),mean=round(sum(v)/len(v),6)) for k,v in covers.items()})
    report['totals']={k:sum(v[k] for v in checks.values()) for k in ('count','within1','within2','offsetWithin2')}
    report['reconstructedBySplit']=references
    report['landmarksBySplit']=pairs
    assert report['totals']==dict(count=7020,within1=7020,within2=7020,offsetWithin2=0)
    assert sky==Counter({8:9}) and bows==Counter({8:1165,7:5}) and border['doorAtHip']==468
    print(report['overlapCounts'],report['totals'],border,bows,flush=True)
    print('Exceptions',[(k,len(v),v[:4]) for k,v in failures.items()])
    raw=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode()
    if '--check' in sys.argv:assert (ROOT/'audit.json').read_bytes()==raw
    else:(ROOT/'audit.json').write_bytes(raw)
if __name__=='__main__':main()
