"""Reject partials and multi-head proposals by class-specific shape and radial statistics."""
from identify import *
def centrality(image,alpha,row):
    c=row['category'];radius=row['radius'];key=row['key']
    q=maps(image)
    x=row['cx'];y=row['cy']
    m=alpha>127
    r=np.hypot(X-x,Y-y)/radius
    b=np.minimum(8,(r*8).astype('i4'));counts=np.bincount(b.ravel(),minlength=9).clip(1)
    radial=[np.bincount(b.ravel(),weights=f.ravel(),minlength=9)/counts for f in [m,q['gold'],q['rose'],q['ivory'],q['puff']]]
    core=m[r<.52].mean()
    # High boundary losses and bouquets often have several widely separated centers.
    sdf=nd.distance_transform_edt(m)
    peak=sdf.max()/radius
    v=int(max(7,round(.55*radius)))
    smooth=nd.gaussian_filter(sdf,1.3)
    peaks=(smooth>=nd.maximum_filter(smooth,2*v+1)-1e-5)&(smooth>radius*.26)
    redundant=nd.label(peaks,cross)[1]
    far=(r>1.24)&m
    cutoff=float(far.sum()/m.sum())
    ratio=float(m[r<.75].mean())
    blob=image[m].astype('f4')
    satclip=float(((blob.max(1)>250)&(blob.min(1)<6)).mean())
    f=np.abs(q['y']-nd.gaussian_filter(q['y'],1.0))
    focus=float(np.mean(f[m&(r<.85)]))
    texture=float(np.percentile(f[m],88))
    contrast=float(np.mean(f[m])/max(.25,np.mean(f[~m])))
    green=float(np.mean(blob[:,1]>np.maximum(blob[:,0],blob[:,2])+12))
    gap=float(((r<.5)&(q[key]<.12)).sum()/max(1,(r<.5).sum()))
    vivid=float(((blob[:,0]-blob[:,1]>35)&(blob[:,0]-blob[:,2]>30)).mean())
    feats=np.concatenate([np.asarray(radial).ravel(),[core,peak,ratio,cutoff,green]])
    return dict(core=float(core),mid=ratio,peak=float(peak),tail=cutoff,bright=satclip,innerSharp=focus,outerRatio=contrast,texture=texture,green=green,
                gap=gap,vivid=vivid,peaks=int(redundant)),feats
def eligible(r):
    c=r['category']
    if r['clip']>.29 or r['edge']>.43 or r['radius']>67:return 'cut'
    if r['text']>=5:return 'words'
    if r['mid']<.70 or r['core']<.9 or r['tail']>.032:return 'holes'
    if r['peaks']>1 and r['peak']<.61:return 'group'
    if r['peak']<.355 or r['green']>.15:return 'core'
    if r['texture']<1.5 or r['innerSharp']<.58:return 'texture'
    if r['solid']<.65 or r['radial']>.31:return 'outline'
    if c=='sunflowers' and (r['pollen']<.47 or r['disk']>.63):return 'disk'
    if c=='daisy' and (r['key']!='ivory' or r['disk']<.12):return 'daisy'
    if c=='dandelion' and (r['mid']<.82 or r['radial']>.215 or r['boundary']<.135):return 'dandelion'
    if c=='roses' and (r['vivid']<.35 or r['pollen']>.5 or r['solid']<.74 or r['gap']>.29):return 'rose'
    if c=='tulips' and (r['peak']<.41 or r['radial']>.29 or r['petal']<.45):return 'tulip'
    return None
def ranking(rows,features):
    # Robust radial appearance for each training-derived color family.
    for c in CATS:
        for k in groups[c]:
            subset=[r for r in rows if r['category']==c and r['key']==k]
            if not subset:continue
            train=[r for r in subset if not r['reject']][:50]
            if not train:continue
            x=np.stack([features[r['maskIndex']] for r in train])
            med=np.median(x,axis=0)
            scale=np.median(abs(x-med),axis=0)*1.4826+.095
            for r in subset:
                z=abs(features[r['maskIndex']]-med)/scale
                d=float((np.minimum(z,5)**2).mean())
                likeness=math.exp(-.57*d)
                roundness=math.exp(-3*max(0,r['radial']-.08))
                sharp=min(1,r['innerSharp']/4.3)**.30
                clean=math.exp(-3.4*r['clip']-5*r['tail']-3*r['green'])
                confidence=r['score']**.71 *(.34+.66*likeness)*(.62+.38*roundness)*sharp*clean
                if r['peaks']>1:confidence*=.60
                if c=='roses':confidence*=.28+.72*r['vivid']
                if c=='tulips':confidence*=min(1,r['solid']/.94)
                r.update(radialFit=likeness,score=float(confidence))
def prepare(folder='clean'):
    train,data=source()
    p=dst/'first'
    rows=list(map(json.loads,(p/'ranked.jsonl').read_bytes().splitlines()))
    alphas=np.load(p/'alpha.npy',mmap_mode='r')
    feat={}
    for r in rows:
        assert r['index'] in train
        info,features=centrality(data[r['index']],alphas[r['maskIndex']],r)
        r.update(info)
        feat[r['maskIndex']]=features
        r['reject']=eligible(r)
    ranking(rows,feat)
    target=dst/folder;target.mkdir(exist_ok=True)
    full=[];selection=[];credit=[]
    for c in CATS:
        pool=sorted([r for r in rows if r['category']==c and not r['reject']],key=lambda r:-r['score'])
        print(c,len(pool),collections.Counter(r['reject'] for r in rows if r['category']==c),[round(pool[i]['score'],2)for i in [0,10,20,30,40,50,70,100] if i<len(pool)],flush=True)
        for j,r in enumerate(pool):
            full.append(alphas[r['maskIndex']])
            a=train[r['index']]
            r.update(rank=j+1,maskIndex=len(selection),keySource=a['key'],credit=a['credit'],originalSHA=a['sha256'],pixelsSHA=a['resized'],license=a['license'])
            selection.append(r)
            credit.append(a['credit'])
    np.save(target/'alpha.npy',np.stack(full))
    (target/'ranked.jsonl').write_bytes(''.join(json.dumps(r)+'\n' for r in selection).encode('utf8'))
    (target/'credits.txt').write_bytes(('\n'.join(credit)+'\n').encode('utf8'))
    write(target/'filter.json',rows)
if __name__=='__main__':prepare()
