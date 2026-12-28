"""Offline numerical audit of authored labels. Nothing in this file is a font runtime."""
from pathlib import Path
from hashlib import sha256
import json
import numpy as np
try:
    from . import load, verify, ALL_GROUPS, PARTS, TRANSPARENT
except ImportError:
    from __init__ import load, verify, ALL_GROUPS, PARTS, TRANSPARENT

HERE=Path(__file__).resolve().parent
def digest(x):
    return sha256(x.tobytes()).hexdigest()

def components(mask):
    points=set(map(tuple,np.argwhere(mask)))
    areas=[]
    while points:
        queue=[points.pop()]
        size=0
        while queue:
            y,x=queue.pop()
            size+=1
            for a in range(y-1,y+2):
                for b in range(x-1,x+2):
                    if (a,b) in points:
                        points.remove((a,b))
                        queue.append((a,b))
        areas.append(size)
    return areas

def measure(x,rows,width):
    # Center samples of output cells, keeping indices and never sampling outside the source.
    i=((2*np.arange(width)+1)*48)//(2*width)
    z=x[:,i][:,:,i]
    mask=z!=TRANSPARENT
    n=np.flatnonzero([r['split']=='train' for r in rows])
    t=np.flatnonzero([r['split']=='test_design' for r in rows])
    train=z[n];vis=mask[n]
    results={}
    for metric in ['silhouette','palette']:
        errors=[];matches=[];ties=0
        for k in t:
            positive=(mask[k]&vis)
            if metric=='palette':positive&=(train==z[k])
            denom=np.count_nonzero(mask[k]|vis,axis=(1,2))
            scores=np.count_nonzero(positive,axis=(1,2))/denom
            best=int(np.argmax(scores))
            candidates=sorted(set(rows[n[q]]['noun'] for q in np.flatnonzero(scores==scores[best])))
            label=rows[k]['noun']
            ties+=int(len(candidates)>1)
            if candidates!=[label]:errors.append([label,candidates])
            matches.append(float(scores[best]))
        results[metric]={'uniqueTop1Correct':len(t)-len(errors),'queries':len(t),'crossNounTies':ties,
                         'meanTop1Score':round(float(np.mean(matches)),6),'confusions':errors}
    return {'sampleWidth':width,'uniquePaletteDrawings':len({digest(tile) for tile in z}),
            'uniqueMasks':len({digest(tile) for tile in mask}),
            'multipleComponents':[r['source'] for r,m in zip(rows,mask) if len(components(m))>1],
            'retrieval':results}

def main():
    if not __debug__:raise RuntimeError('Checks require assertion-enabled Python')
    manifests={k:verify(bank=k) for k in ['food','props','extras','ramen']}
    rows,x,p=load(None,extended=True,parts=True)
    assert x.dtype==p.dtype==np.uint8 and x.shape==p.shape==(312,48,48)
    assert np.max(x)<=16 and np.max(p)<len(PARTS)
    assert np.array_equal(x==16,p==0)
    assert len({r['source'] for r in rows})==312
    assert len({r['legacyId'] for r in rows})==78
    assert len({r['noun'] for r in rows})==78
    assert len({r['objectSHA'] for r in rows})==312
    assert len({r['shapeSHA'] for r in rows})==312
    assert len({r['sourceId'] for r in rows if r['sourceId'] is not None})==76
    counts={}
    for split,expected in [('train',234),('test_design',78)]:
        got,labels,parts=load(split,extended=True,parts=True)
        ix=[r['id'] for r in got]
        assert len(ix)==expected
        assert np.array_equal(x[ix],labels) and np.array_equal(p[ix],parts)
        assert all(r['split']==split for r in got)
        counts[split]=len(ix)
    widths=[];gaps=[]
    for k,(r,tile,parts) in enumerate(zip(rows,x,p)):
        assert r['id']==k and r['object']==k//4 and r['layout']==k%4
        assert r['split']==('test_design' if k%4==3 else 'train')
        assert r['objectOnly']==r['new']==(r['sourceId'] is None)
        assert r['new']==(r['legacyId'] in (1091,1092))
        if r['new']:assert r['noun']=={1091:'bone',1092:'sword'}[r['legacyId']]
        assert r['prompt'] in r['aliases']
        g=ALL_GROUPS[k//4]
        assert r['noun']==g['noun'] and r['sourceId']==g['sourceId']
        mask=tile!=16
        assert digest(tile)==r['objectSHA'] and digest(parts)==r['partSHA']
        assert digest(~mask)==r['shapeSHA']
        assert len(components(mask))==1,r['source']
        y,xs=np.where(mask)
        a,b,c,d=int(xs.min()),int(y.min()),int(xs.max()+1),int(y.max()+1)
        assert [a,b,c,d]==r['bbox']
        assert min(a,b,48-c,48-d)>=4
        assert 47<=a+c<=48 and 47<=b+d<=48
        assert 33<=max(c-a,d-b)<=40
        widths.append(max(c-a,d-b))
        assert r['anchors']['center']==[23.5,23.5]
        for name,(u,v) in r['anchors'].items():
            if name=='center':continue
            assert mask[v,u]
            assert parts[v,u]==PARTS['outline']
        if not mask[24,24]:gaps.append(r['source'])
    audit={'method':'Center nearest-neighbor label sampling at fixed square tile sizes. Held designs vs every training example. Cross-noun ties count as errors.',
           'sourceShape':list(x.shape),'sourcePayloadSHA':digest(x),'sourcePartsSHA':digest(p),
           'sourceCounts':counts,'longestSideRange':[min(widths),max(widths)],'transparentPivot':gaps,
           'approvedNouns':76,'newObjectOnlyNouns':['bone','sword'],
           'registries':{k:{'selection':m['selection'],'hashes':m['hashes']} for k,m in manifests.items()},
           'scaled':[measure(x,rows,w) for w in [48,32,24,16,12]]}
    dst=HERE/'audit.json'
    if dst.exists():
        if json.loads(dst.read_bytes())!=audit:raise ValueError('Different results from retained audit')
    else:dst.write_bytes((json.dumps(audit,indent=2)+'\n').encode('utf8'))
    print('Checked',x.shape,'ids, masks, contact pixels and splits. Transparent center pixel',len(gaps))
    for a in audit['scaled']:
        print('width',a['sampleWidth'],'distinct',a['uniquePaletteDrawings'],'masks',a['uniqueMasks'],
              'disconnected',len(a['multipleComponents']),'silhouette / palette unique top1',
              *[e['uniqueTop1Correct'] for e in a['retrieval'].values()])
if __name__=='__main__':main()
