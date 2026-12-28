"""Geometry and repetition metrics. Masks are field diagnostics, never inputs."""
from sample import *
from itertools import combinations
from functools import lru_cache

PAIRS=list(combinations(SEEDS,2))
THRESHOLDS=(.85,.90,.95)
W,H=192,128
BAND=76 # fixed before candidate evaluation, zero-based. This band includes both bike and lower rider.
def count(a):return int(np.count_nonzero(a))
def iou(a,b):
    n=count(a|b)
    return count(a&b)/n if n else 1.
def eq(a,b):return count(a==b)/a.size
def changed(a,b):return 1.-eq(a,b)
def uniq(parts):return len({v.tobytes() for v in parts})
def stats(seq):
    v=np.array(list(seq),float)
    if len(v)==0:return None
    return {k:round(float(x),6) for k,x in [('mean',v.mean()),('median',np.median(v)),('min',v.min()),('max',v.max())]}
def qmean(seq):
    v=list(seq)
    return round(float(np.mean(v)),6) if v else None
def dilation(e):
    a=np.pad(e,((0,0),(1,1),(1,1)),mode='constant')
    x=(a[:,:,:-2]|a[:,:,1:-1]|a[:,:,2:])
    return x[:,:-2]|x[:,1:-1]|x[:,2:]
def edges(pix,region=None):
    # The pair of Boolean color inequalities stays invariant to any
    # one-to-one reassignment of pigment IDs, even at equal brightness.
    x=pix[:,:,1:]!=pix[:,:,:-1];y=pix[:,1:]!=pix[:,:-1]
    if region is not None:
        x&=region[:,:,1:]&region[:,:,:-1]
        y&=region[:,1:]&region[:,:-1]
    e=np.zeros_like(pix,bool)
    e[:,:,:-1]|=x;e[:,:-1]|=y
    return e
def f1(a,b,ad,bd):
    # Boundary F1 with one output-pixel tolerance in either axis.
    n=count(a);m=count(b)
    if n==0 or m==0:return float(n==m)
    u=count(a&bd)/n;v=count(b&ad)/m
    return 2*u*v/(u+v) if (u+v) else 0.
def f1matrix(pix,region=None):
    e=edges(pix,region);d=dilation(e)
    return np.array([f1(e[i],e[j],d[i],d[j]) for i,j in PAIRS])
def overlap(mask):return np.array([iou(mask[i],mask[j]) for i,j in PAIRS])
def spread(mask):
    # Remove integer translations of the center of area, on padded grids.
    out=np.zeros((len(mask),2*mask.shape[1],2*mask.shape[2]),bool)
    points=[]
    for ix,s in enumerate(mask):
        yy,xx=np.where(s)
        if not yy.size:continue
        cy,cx=yy.mean(),xx.mean()
        points.append([cx,cy])
        out[ix,yy+mask.shape[1]-round(cy),xx+mask.shape[2]-round(cx)]=True
    p=np.array(points)
    return out,None if len(p)==0 else np.round(np.ptp(p,axis=0),2).tolist()
def edge_stability(one,two):
    a,b=edges(one),edges(two)
    u,v=dilation(a),dilation(b)
    return [f1(x,y,i,j) for x,y,i,j in zip(a,b,u,v)]
def packed(flags):
    # Exact maximum group in which no pair meets the near-duplicate rule.
    # This is a thresholded packing statistic, not a learned design count.
    masks=[1<<i for i in SEEDS]
    for (i,j),same in zip(PAIRS,flags):
        if same:masks[i]|=1<<j;masks[j]|=1<<i
    @lru_cache(None)
    def visit(live):
        if not live:return ()
        first=(live&-live).bit_length()-1
        return max((first,*visit(live&~masks[first])),visit(live&~(1<<first)),key=len)
    return list(visit((1<<len(SEEDS))-1))
def similar(m,e):
    result={}
    for t in THRESHOLDS:
        alike=(m>=t)&(e>=t)
        sample=packed(alike)
        result[f'{t:.2f}']=dict(pairs=int(alike.sum()),of=len(PAIRS),maxSeparated=len(sample),exampleSeeds=sample)
    return result
def labels(routes,layer,field):
    values=[r.get(layer,{}).get(field) for r in routes]
    if all(x is None for x in values):return None
    return sorted({str(v) for v in values})
def anchor_ranges(routes):
    pts=[r.get('actor',{}).get('anchors',{}) for r in routes]
    keys=set.intersection(*(set(x) for x in pts))
    result={}
    for k in sorted(keys):
        u=np.array([x[k] for x in pts])
        if u.shape!=(16,2):continue
        result[k]=dict(unique=uniq(u),range=np.ptp(u,axis=0).tolist(),minimum=u.min(axis=0).tolist(),maximum=u.max(axis=0).tolist())
    return result
def metrics(x,info,bike=False):
    keys=info['controls'];a=x['alpha']>=128
    am=overlap(a);centered,travel=spread(a)
    bg=~a
    # Signatures of rendered pigment boundaries and of foreground field masks
    # are independent evidence. Pixel deltas respond to both color and noise.
    actual=x['pixels'];fixed=x['actorOnly'];world=x['emptyWorld']
    obs=actual!=x['counterfactual']
    changed_pixels=np.array([[changed(t[i],t[j]) for i,j in PAIRS] for t in [
        actual,x['noise0'],x['layout0'],fixed,x['worldOnly'],x['emptyWorld']]])
    f1fg=f1matrix(fixed,a)
    world_change=np.array([keys[i]['worldRow']!=keys[j]['worldRow'] for i,j in PAIRS])
    achange=np.array([keys[i]['actorRow']!=keys[j]['actorRow'] for i,j in PAIRS])
    wf=f1matrix(world)
    world_rows=sorted({k['worldRow'] for k in keys})
    fg_rows=sorted({k['actorRow'] for k in keys})
    pair_tables=dict(pair=PAIRS,actorIoU=am,backgroundVisibleIoU=overlap(bg),centeredActorIoU=overlap(centered),
        visibleCounterfactualIoU=overlap(obs),
        actorEdgeF1=f1fg,worldEdgeF1=wf,fullEdgeF1=f1matrix(actual),
        worldChanged=world_change,actorChanged=achange,
        **dict(zip(['natural','fixedNoise','noiseOnly','actorOnly','worldOnly','emptyWorld'],changed_pixels)))
    row={
        'controlLabels':{f:labels(keys,'actor',f) for f in ['view','facing','design','profile','gesture','pose','bike','bikeDesign','vehicleDesign']},
        'backgroundViews':labels(keys,'world','view'),
        'foregroundRows':len(fg_rows),'backgroundRows':len(world_rows),'anchors':anchor_ranges(keys),
        'unique':dict(pixels=uniq(actual),actorAtFixedNoiseAndWorld=uniq(fixed),worldAtFixedNoise=uniq(world),
           visibleCounterfactualMasks=uniq(obs),actorMasks=uniq(a),visibleBackgroundMasks=uniq(bg),actorEdges=uniq(edges(fixed,a))),
        'noise':dict(changedPixelsAtFixedLayout=stats(changed_pixels[2]),
            resampleAtEveryLayout=stats(changed(v,s) for v,s in zip(actual,x['noiseShift'])),
            resampleEdgeF1=stats(edge_stability(actual,x['noiseShift']))),
        'geometry':dict(fieldAreaFraction=stats(v.mean() for v in a),centroidRangePixels=travel,
           renderedChangeArea=stats(v.mean() for v in obs),
           overlapWithRenderedChange=stats(iou(x,y) for x,y in zip(a,obs))),
        'nearDuplicates':similar(am,f1fg),
        'acrossForegroundRows':dict(maskIoU=stats(am[achange]),edgeF1=stats(f1fg[achange]),pixelChange=stats(changed_pixels[3][achange])),
        'acrossBackgroundRows':dict(pairs=count(world_change),worldOnlyEdgeF1=stats(wf[world_change]),
            worldOnlyChange=stats(changed_pixels[-1][world_change]),withActorChange=stats(changed_pixels[4][world_change])),
    }
    if bike:
        lower=a[:,BAND:];upper=a[:,:BAND]
        low_i=overlap(lower);high_i=overlap(upper)
        low_e=f1matrix(fixed[:,BAND:],lower);high_e=f1matrix(fixed[:,:BAND],upper)
        pair_tables.update(lowerMaskIoU=low_i,lowerEdgeF1=low_e,upperMaskIoU=high_i,upperEdgeF1=high_e)
        row['bikeBand']={'startY':BAND,'uniqueLowerMasks':uniq(lower),'nearDuplicates':similar(low_i,low_e),
            'lowerAtDistinctActorRows':dict(maskIoU=stats(low_i[achange]),edgeF1=stats(low_e[achange])),
            'upperAtDistinctActorRows':dict(maskIoU=stats(high_i[achange]),edgeF1=stats(high_e[achange]))}
    row['pairs']={k:stats(v) for k,v in pair_tables.items() if k not in ['pair','worldChanged','actorChanged']}
    row['sameBackground']={'pairs':count(~world_change),'fullChange':stats(changed_pixels[0][~world_change]),'actorIoU':stats(am[~world_change])}
    return row,pair_tables

def loadrun(folder,key):
    m=get(folder/'run.json')
    assert m['panel']==digest((HERE/'panel.json').read_bytes())
    data=folder/(key+'.npz')
    assert m['prompts'][key]['archive']==digest(data.read_bytes())
    with np.load(data) as f:return {k:f[k] for k in f.files},m['prompts'][key]
def pct(v):
    return '—' if v is None else f'{v*100:.1f}%'
def aggregate(folder):
    m=get(folder/'run.json')
    result=dict(panel=m['panel'],source=digest((folder/'run.json').read_bytes()),samplesPerPrompt=16,pairsPerPrompt=len(PAIRS),
        frame=m['render'],maskType=m['alpha'],thresholds=THRESHOLDS,summary={})
    for key in NAMES:
        x,info=loadrun(folder,key)
        row,pairs=metrics(x,info,key in ['robot','rabbit'])
        result['summary'][key]=row
        np.savez_compressed(folder/(key+'-pairs.npz'),**pairs)
        p=row['pairs']
        print(key,'field IoU',pct(p['actorIoU']['mean']),'edge F1',pct(p['actorEdgeF1']['mean']),
            'Δ pixel natural/controls/noise',*[pct(p[k]['mean']) for k in ['natural','fixedNoise','noiseOnly']],
            'near',row['nearDuplicates']['0.90']['pairs'],'separated',row['nearDuplicates']['0.90']['maxSeparated'],
            'lower band',pct(p['lowerMaskIoU']['mean']) if 'lowerMaskIoU' in p else '-',flush=True)
    save(folder/'metrics.json',result)
    return result
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('run',type=name)
    aggregate(HERE/a.parse_args().run)
