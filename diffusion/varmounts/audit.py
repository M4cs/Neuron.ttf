"""Independent checks for the isolated animal layer and metadata alignment."""
from pathlib import Path
import hashlib,json,itertools,sys
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import varmounts as m
import numpy as np

def count_parts(mask):
    y,x=np.where(mask);rem=set((y*192+x).tolist());groups=[]
    while rem:
        queue=[rem.pop()];n=0
        while queue:
            i=queue.pop();n+=1
            for delta in (-193,-192,-191,-1,1,191,192,193):
                if (i+delta) in rem:
                    rem.remove(i+delta);queue.append(i+delta)
        groups.append(n)
    return sorted(groups,reverse=True)

def measure():
    rows,x=m.load(None)
    assert len(rows)==56 and x.dtype==np.uint8 and x.shape==(56,128,192) and np.max(x)==16
    assert {v for v in np.unique(x)}==set(range(17))
    assert all(len(a)==56 for a in [{r[k] for r in rows} for k in ('source','design','sha256')])
    assert m.IDS=={'horse':118,'unicorn':184,'pegasus':653,'camel':74,'elephant':94,'rhinoceros':156,
                    'tiger':178,'dog':87,'lion':126,'sauropod':159,'t-rex':177,'dragon':91,'whale':186,'dolphin':88}
    assert m.PLAN['anchors']=={'saddleBack':[96,70],'hand':[72,66],'foot':[92,94]}
    source=ROOT.parent/'legacyteacher/out/rows.jsonl'
    if source.is_file():
        vocab=[json.loads(s) for s in source.read_bytes().splitlines()]
        assert all(vocab[i]['name']==n for n,i in m.IDS.items())
    crop=np.zeros((128,192),bool);crop[32:128,24:168]=True
    rowsUsed=[];boxes=[];labels=[]
    for i,(r,pixels) in enumerate(zip(rows,x)):
        vis=pixels<16
        assert r['sha256']==hashlib.sha256(pixels).hexdigest()
        assert r['area']==int(vis.sum()) and not np.any(vis&~crop)
        y,z=np.where(vis)
        assert r['box']==[z.min(),y.min(),z.max()+1,y.max()+1]
        assert r['facing']=='left'
        assert all(x%2==y%2==0 for x,y in r['anchors'].values())
        assert all(vis[y,x] for x,y in m.PLAN['anchors'].values())
        X,Y=r['eye'];assert X<60 and vis[Y,X]
        parts=count_parts(vis)
        top=int(np.argmax(vis[:,96]))
        assert 67<=top<=69
        anchor_areas={k:int(vis[v-2:v+3,u-2:u+3].sum()) for k,(u,v) in m.PLAN['anchors'].items()}
        free=int(vis[:65,86:107].sum())
        labels.append(dict(id=i,name=r['name'],layout=r['layout'],split=r['split'],area=r['area'],top=top,
             colors=len(np.unique(pixels[vis])),occupied=anchor_areas,clearanceConflicts=free,components=parts))
        boxes.append(r['box'])
    profiles=[]
    for split,n in [('train',42),('test',14)]:
        rs,images=m.load(split)
        assert len(rs)==n and np.array_equal(images,x[[r['id'] for r in rs]])
        assert [r['id'] for r in rs]==[r['id'] for r in rows if r['split']==split]
        assert not set(r['id'] for r in rs)&set(rowsUsed)
        rowsUsed.extend(r['id'] for r in rs)
        for name in m.NAMES:assert [r['layout'] for r in rs if r['name']==name]==m.PLAN[split]
    assert set(rowsUsed)==set(range(len(rows)))
    for name in m.NAMES:
        samples=[r['id'] for r in rows if r['name']==name]
        for i,j in itertools.combinations(samples,2):
            a=x[i];b=x[j];va=a<16;vb=b<16
            u=(va|vb).sum();iou=(va&vb).sum()/u;change=(a!=b).sum()/u
            profiles.append(dict(name=name,first=rows[i]['layout'],second=rows[j]['layout'],held=rows[j]['split']=='test',
                silhouetteIoU=round(float(iou),6),changed=round(float(change),6),silhouetteXor=int((va^vb).sum())))
    assert all(p['silhouetteXor']>0 for p in profiles)
    def summarize(pp):
        def stats(tag):
            a=[v[tag] for v in pp]
            return [min(a),round(float(np.median(a)),6),max(a)]
        return dict(n=len(pp),silhouetteIoU=stats('silhouetteIoU'),changed=stats('changed'),xorPixels=stats('silhouetteXor'))
    summary=dict(n=len(rows),families=len(m.NAMES),train=42,test=14,totalAreas=[min(r['area'] for r in rows),max(r['area'] for r in rows)],
             differentImages=len(set(r['sha256'] for r in rows)),differentMasks=len({hashlib.sha256(v<16).hexdigest() for v in x}),
             maxComponents=max(len(q['components']) for q in labels),clearanceConflictRows=sum(q['clearanceConflicts']>0 for q in labels),
             saddleTops=sorted(set(q['top'] for q in labels)),
             minVisibleNeighborhood={k:min(q['occupied'][k] for q in labels) for k in m.PLAN['anchors']},
             trainComparisons=summarize([p for p in profiles if not p['held']]),heldToTrain=summarize([p for p in profiles if p['held']]))
    out=dict(summary=summary,labels=labels,pairs=profiles)
    print(json.dumps(summary))
    for q in labels:
        if len(q['components'])>1 or q['clearanceConflicts']:print(q['name'],q['layout'],q['components'],q['clearanceConflicts'])
    target=ROOT/'audit.json'
    if '--write' in sys.argv:target.write_bytes((json.dumps(out,indent=2,sort_keys=True)+'\n').encode())
    else:assert json.loads(target.read_bytes())==out
if __name__=='__main__':measure()
