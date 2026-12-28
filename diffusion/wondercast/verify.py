"""Independent split, pose and visible connectivity checks against the emitted buffers."""
from collections import defaultdict, Counter
from pathlib import Path
from statistics import mean
import hashlib, itertools, json, sys
import numpy as np
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
import wondercast as w

def group(r):
    return r['actor'],r['action'],r['object']

def connected(mask,start,end,limit=2):
    """Flood only the target part. Endpoints are world-space integer pixel centers."""
    y,x=np.where(mask)
    if not x.size:return False
    x0=max(0,x.min()-1)
    y0=max(0,y.min()-1)
    roi=mask[y0:y.max()+2,x0:x.max()+2]
    h,width=roi.shape
    pixels=bytearray(roi.tobytes())
    def region(v):
        a,b=2*v[0]-x0,2*v[1]-y0
        return [j*width+i for j in range(max(0,b-limit),min(h,b+2+limit)) for i in range(max(0,a-limit),min(width,a+2+limit))]
    targets=set(region(end))
    pending=[k for k in region(start) if pixels[k]]
    for k in pending:pixels[k]=0
    nbr=(-1,1,-width,width)
    while pending:
        i=pending.pop()
        if i in targets:return True
        for offset in nbr:
            j=i+offset
            if pixels[j]:
                pixels[j]=0
                pending.append(j)
    return False

def path_tests(frame,r):
    a=r['anchors']
    action=r['action']
    tests={'eating':[('noodles','mouth','lift',2),('noodles','lift','rim',4)],
           'pouring':[('coffee','spout','cupLip',2)],
           'holding':[('crystal','gemTip','gemCenter',2)],
           'painting':[('brush','brushTip','nearGrip',5)]}
    for visible,i,j,limit in tests[action]:
        mask=frame==w.PARTS[visible]
        ok=connected(mask,a[i],a[j],limit)
        values=a[i],a[j]
        d=int(abs(values[0][1]-values[1][1])>=abs(values[0][0]-values[1][0]))
        cut=values[0][d]+values[1][d]
        if d:mask[cut:cut+2,:]=False
        else:mask[:,cut:cut+2]=False
        fail=connected(mask,a[i],a[j],limit)
        yield i+'-'+j,(ok,not fail)

def verify():
    d=w.load(verify=True)
    train={group(r) for r in d.rows if r['split']=='train'}
    designs={r['source'] for r in d.rows if r['split']=='train'}
    poses=defaultdict(list)
    actions=defaultdict(Counter)
    samples=defaultdict(Counter)
    controls=0
    seen=set()
    first=set()
    for row in w.examples():
        i=row['id'];r=d.rows[i]
        assert all(r[k]==v for k,v in row.items())
        assert (group(r) not in train)==(r['split'] in ('test_both','test_action'))
        assert (r['source'] not in designs)==(r['split'] in ('test_both','test_design'))
        assert np.array_equal(d.idx[i]==16,d.parts[i]==0)
        assert np.array_equal(w.ROLES[d.parts[i]],d.masks[i])
        assert hashlib.sha256(d.idx[i].tobytes()).hexdigest()==r['idxSHA256']
        if r['action']=='painting':
            key=r['actor']+' / '+r['split']
            samples[key][r['canvas']]+=1
        pos=r['source'],r['action']
        geom=(*pos,r['gesture'])
        if geom in seen:continue
        seen.add(geom)
        a=r['anchors'];x,y=a['hip']
        wrists=tuple((a[k][0]-x,a[k][1]-y) for k in ('farGrip','nearGrip'))
        poses[pos].append(wrists)
        for target,(positive,negative) in path_tests(d.parts[i],r):
            result=actions[target]
            result['n']+=1; result['connected']+=int(positive);result['interrupted']+=int(negative)
        if pos not in first:
            first.add(pos)
            for j in (i,i+35):
                exact=d.rows[j]
                colors,parts,points=w.render(exact,direct=True)
                assert np.array_equal(colors,d.idx[j])
                assert np.array_equal(parts,d.parts[j])
                assert points==exact['anchors']
                controls+=1
                if exact['action']=='painting':
                    empty,layers,loc=w.render({**exact,'canvas':'empty'})
                    assert loc==points and np.array_equal(w.ROLES[layers],d.masks[j])
                    assert np.any(empty!=colors)
    matched=[]
    for (wizard,(wi,wp,wx)),(landscape,(li,lp,lx)) in w.canvas_pairs():
        assert wizard['id']==landscape['id'] and wizard['split']==landscape['split']=='train'
        assert wx==lx and np.array_equal(w.ROLES[wp],w.ROLES[lp])
        assert wizard['actor'] not in ('robot','toad')
        matched.append(int(np.count_nonzero(wi!=li)))
    assert len(matched)==560 and min(matched)>0
    for split in ('test_action','test_design','test_both','calibration'):
        q=next(w.examples(split))
        try:w.render_train(q)
        except ValueError:pass
        else:raise AssertionError(q)
    w.close()
    for pair in samples.values(): assert pair['wizard']==pair['landscape']
    distance=defaultdict(list);states=defaultdict(list)
    for (_,action),sequence in poses.items():
        assert len(sequence)==8
        states[action].append(len(set(sequence)))
        for a,b in itertools.combinations(sequence,2):
            ab=np.array(a,dtype=float)-np.array(b,dtype=float)
            distance[action].append(float(np.linalg.norm(ab,axis=1).mean()))
    movement={k:dict(uniqueWristStates=min(states[k]),meanPairwiseTravel=round(mean(d),5)) for k,d in distance.items()}
    out=dict(selection=w.FREEZE['selection'],hashes=d.manifest['hashes'],rawRedraws=controls,
        canonical=len(seen),bodyRelativeMotion=movement,connectedParts=dict(actions),painting=dict(samples),
        counterpartPairs=dict(n=len(matched),min=min(matched),max=max(matched)))
    print(json.dumps(out,indent=2))
    for target,res in actions.items():assert res['n']==res['connected']==res['interrupted'],target
    text=json.dumps(out,indent=2)+'\n'
    if '--check' in sys.argv:assert (root/'audit.json').read_text(encoding='utf8')==text
    else:(root/'audit.json').write_text(text,encoding='utf8',newline='\n')

if __name__=='__main__':verify()
