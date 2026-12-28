"""Label, geometry and visibility checks. No body, task or background fitting."""
from pathlib import Path
from collections import Counter,defaultdict
import json,sys,os,hashlib
for k in ('OPENBLAS','MKL','OMP','NUMEXPR'):os.environ[k+'_NUM_THREADS']='1'
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
import varbirds as vb
import varmotion as vm

def digest(b):return hashlib.sha256(b).hexdigest()
def read(name):return json.loads(Path(name).read_bytes())
def lines(name):return [json.loads(q) for q in Path(name).read_bytes().splitlines()]
def freeze(name,obj):
    dst=HERE/name
    if dst.exists():
        if read(dst)!=obj:raise AssertionError('Changed assertion file: '+name)
    else:dst.write_bytes((json.dumps(obj,indent=2,sort_keys=True)+'\n').encode())

def measure(labels):
    modes=len({a.tobytes() for a in labels})
    masks=len({(a!=16).tobytes() for a in labels})
    assert modes==masks==48
    within=[]
    for n in range(12):
        a=labels[n*4:n*4+4]
        for i in range(4):
            for j in range(i+1,4):
                union=int(((a[i]!=16)|(a[j]!=16)).sum())
                within.append((int(((a[i]!=16)^(a[j]!=16)).sum())/union,int((a[i]!=a[j]).sum())/union,n,i,j))
    d,e,n,i,j=min(within)
    return dict(unique=modes,uniqueMasks=masks,withinSpeciesPairs=len(within),closestMask=[vb.BIRDS[n],i,j],
                minMaskJaccardDistance=round(d,6),medianMaskJaccardDistance=round(float(np.median([q[0] for q in within])),6),
                minLabelChangeInUnion=round(min(q[1] for q in within),6))

def check_axis(rows,heads,bodies,hp,bp):
    paths=['legacyteacher/approved.jsonl','legacyteacher/provenance.jsonl','latent/detail/vardata/nouns/lexicon.json']
    old={name:digest((ROOT/name).read_bytes()) for name in paths}
    allow=lines(ROOT/paths[0]);prov=lines(ROOT/paths[1]);lex=read(ROOT/paths[2])
    blank=np.zeros((128,192,17),'f4');blank[...,16]=1
    assert (vb.place(blank,39,21,'right')==blank).all()
    for i,r in enumerate(rows):
        n=r['legacyId'];noun=r['noun']
        for z in (allow[n],prov[n],lex[n]):
            assert z['name']==noun and z['sourceId']==r['sourceId']
        assert r['headSHA']==digest(heads[i].tobytes()) and r['bodySHA']==digest(bodies[i].tobytes())
        for canvas,parts,key in [(heads,hp,'anchors'),(bodies,bp,'bodyAnchors')]:
            a=canvas[i];t=parts[i]
            assert a.max()==16 and all((z==16).all() for z in (a[0],a[-1],a[:,0],a[:,-1]))
            for k in ('eye','beak'):
                u,v=[round(2*x) for x in r[key][k]]
                assert t[v,u]==vb.PARTS[k],(i,k)
                assert all((t[y::2,x::2]==vb.PARTS[k]).any() for x in range(2) for y in range(2))
        assert heads[i,66,96]!=16
        # The placement helper accepts output from a neural decoder.
        # This one-hot diagnostic only checks shape, direction, alpha and mass.
        p=np.eye(17,dtype='f4')[heads[i]]
        for side in ('left','right'):
            q=vb.place(p,44,19,side)
            assert np.array_equal(q.argmax(-1),vb.place(heads[i],44,19,side))
            assert (q.sum(-1)==1).all()
        assert np.array_equal(heads[i],vb.place(heads[i],48,24))
    assert prov[771]['name']=='pelican' and prov[771]['origin']=='Studio'
    return dict(historicalMetadata=old,pelican=dict(legacyId=771,sourceId=1375,origin='Studio'))

def ride(rows,heads,hp):
    m=vm.load(verify=True)
    assert np.array_equal(m.palette,vb.PALETTE)
    # Prove that palettes share the same occupancy and hand geometry before grouping.
    grouped=defaultdict(list)
    positions=set()
    clips=0
    for mr in m.rows:
        pos=tuple(mr['anchors']['face'])
        positions.add(pos)
        if mr['action']!='cycling':continue
        i=mr['id']
        k=(mr['design'],mr['gesture'])
        grouped[k].append(mr)
    assert len(grouped)==32
    for group in grouped.values():
        assert len(group)==6
        i=group[0]['id']
        assert all(q['anchors']==group[0]['anchors'] and
                   np.array_equal(m.front[q['id']]==16,m.front[i]==16) and
                   np.array_equal(m.backParts[q['id']],m.backParts[i]) and
                   np.array_equal(m.back[q['id']]==16,m.back[i]==16) for q in group)
    for x,y in positions:
        for head in heads:
            z=vb.place(head,x,y)
            clips+=int((z!=16).sum()!=(head!=16).sum())
    assert clips==0
    results=defaultdict(list)
    for group in grouped.values():
        token=group[0];i=token['id']
        x,y=token['anchors']['face']
        assert token['anchors']['neck']==[x,y+9]
        clear=m.front[i]==16
        hand=(m.backParts[i]==vm.PARTS['farHand'])&clear
        assert hand.any()
        for k,r in enumerate(rows):
            head=vb.place(heads[k],x,y)
            parts=vb.place(hp[k],x,y)
            assert head[2*(y+9),2*x]!=16
            assert np.any((head!=16)&(m.back[i]!=16))
            right=vb.place(heads[k],95-x,y,'right')
            assert np.array_equal(head[:,::-1],right)
            assert np.array_equal(parts[:,::-1],vb.place(hp[k],95-x,y,'right'))
            comp=vm.composite(m.back[i],head,m.front[i])
            assert np.array_equal(comp[:,::-1],vm.composite(m.back[i,:,::-1],right,m.front[i,:,::-1]))
            anchor=vb.anchors(r,x,y)
            assert anchor['neck']==[x,y+9]
            measurements={'row':k,'motion':i}
            for key in ('eye','beak'):
                use=parts==vb.PARTS[key]
                visible=use&clear
                measurements[key]=int(visible.sum())/int(use.sum())
                measurements[key+'PhaseMin']=min(int(visible[dy::2,dx::2].sum()) for dx in (0,1) for dy in (0,1))
                ax,ay=[round(v*2) for v in anchor[key]]
                assert visible[ay,ax] and measurements[key+'PhaseMin']>0
            measurements['farHand']=int((hand&(head==16)).sum())/int(hand.sum())
            results[r['noun']].append(measurements)
    def summarize(items):
        out={}
        for key in ('eye','beak','farHand','eyePhaseMin','beakPhaseMin'):
            q=min(items,key=lambda v:v[key])
            out[key]=dict(min=round(q[key],6),mean=round(float(np.mean([v[key] for v in items])),6),
                          worstExample=[q['row'],q['motion']])
        return out
    all_rows=[v for group in results.values() for v in group]
    summary=summarize(all_rows)
    assert summary['eye']['min']==1 and summary['beak']['min']>=.90 and summary['farHand']['min']>.96
    return dict(motionHashes=m.manifest['hashes'],motionSelection=m.manifest['selection'],
                positionsAllActions=len(positions),clippedAllActions=clips,cyclingPoseCostumeGroups=len(grouped),
                colorVariantsPerGroup=6,testedGeometryPairs=len(all_rows),mirroredGeometryPairs=2*len(all_rows),
                coveredCyclingCombinations=len(all_rows)*2*6,all=summary,perSpecies={k:summarize(v) for k,v in results.items()})

def main():
    manifest=vb.verify()
    rows,h,b,hp,bp=vb.load(None,parts=True)
    assert set(z['source'] for z in rows if z['split']=='train').isdisjoint(
        z['source'] for z in rows if z['split']=='test_design')
    for split in vb.SPLITS:
        r,hh,bb=vb.load(split)
        assert np.array_equal(hh,h[[q['id'] for q in r]]) and np.array_equal(bb,b[[q['id'] for q in r]])
    report=dict(metadata=check_axis(rows,h,b,hp,bp),counts=dict(Counter(r['split'] for r in rows)),
                heads=measure(h),bodies=measure(b),cycling=ride(rows,h,hp))
    freeze('audit.json',report)
    freeze('freeze.json',manifest)
    print(report['heads'],report['bodies'],report['cycling']['all'])
    print('Pelican',report['cycling']['perSpecies']['pelican'])
    print('Checked all',report['cycling']['positionsAllActions'],'distinct action face anchors')
if __name__=='__main__':main()

