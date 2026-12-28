"""Control comparisons. All exact frame comparisons are percentages of unlike labels."""
from native import *
from scipy.ndimage import label
def rows(x):return x.reshape(len(x),-1)
def count(x):return len(np.unique(rows(x),axis=0))
def frac(x):return 100.*float(np.mean(x))
def variance(x):
    """Balanced two-factor decomposition of sum of squares around a per-prompt mean."""
    def one(z):
        g=z.mean((0,1),dtype=np.float64)
        row=z.mean(1,dtype=np.float64);col=z.mean(0,dtype=np.float64)
        sq=np.mean(z) if z.dtype==np.bool_ else np.mean(np.square(z.astype('f8')))
        return np.array([sq-np.mean(g*g),np.mean((row-g)**2),np.mean((col-g)**2)])
    if x.dtype==np.uint8:
        v=sum(one(x==i) for i in range(16))
    else:v=one(x)
    all_,h,t=v
    return dict(total=float(all_),header=100.*h/all_,tape=100.*t/all_,
                interaction=100.*(all_-h-t)/all_,residualAfterHeader=100.*(all_-h)/all_)
def coarse(x,pal):
    return pal[x].reshape(*x.shape[:-2],16,8,24,8,3).mean((-4,-2),dtype=np.float32)
def biggest(binary):
    idx,num=label(binary,np.ones((3,3),bool))
    return int(np.bincount(idx.ravel(),minlength=2)[1:].max())
def compare(y,x,u,v,b=None,cc=False):
    # y and u are integer latent IDs and output labels for one side of the comparison.
    # x and v are the corresponding other side. Broadcast scalars as necessary.
    same=y==x
    unlike=u!=v
    d=np.abs(coarse(u,pal)-coarse(v,pal))
    strong=d.mean(-1)>=24.
    result=dict(latent=frac(~same),pixels=frac(unlike),rgb8MAE=float(d.mean()),strongCells=frac(strong))
    if cc:
        largest=[biggest(z) for z in strong]
        result.update(largestMean=float(np.mean(largest)),largestMax=max(largest),
                      medianCells=float(np.median(strong.sum((-2,-1)))))
    if b is not None:
        for key,mask in [('opaque',b<12480),('mixed',b>12480),('world',b==12480)]:
            if np.any(mask):result[key]=frac(unlike[:,mask.repeat(4,0).repeat(4,1)])
    return result
def classify(real,mode):
    # Predict the selected field from the closest deterministic control, with no tape released.
    # Distinct expected outputs define classes so a repeated layout is scored once.
    m=rows(coarse(mode,pal))
    templates,idx=np.unique(m,axis=0,return_inverse=True)
    mat=coarse(real,pal).reshape(N*N,-1)
    dist=np.stack([np.square(mat-t).mean(-1) for t in templates],-1)
    ok=dist.argmin(-1).reshape(N,N)==idx.reshape(-1,1)
    return dict(classes=len(templates),accuracy=frac(ok),classBalanced=100.*np.mean([ok[idx.reshape(-1)==j].mean() for j in range(len(templates))]),
                uniform=100./len(templates))
def evaluate(name,j):
    global pal
    path=OUT/name;book=np.fromfile(path/'decoder.u8','u1').reshape(-1,16)
    pal=np.asarray(get(path/'codec.json')['palette'][:16],dtype='u1')
    with np.load(ROOT/(name+str(j)+'.npz')) as file:q=dict(file)
    cell=q['actors'][0]
    full=q['full'];pix=decode(full,book);modes=decode(q['mode'],book)
    d=np.arange(N)
    sample=dict(natural=full[d,d],fixed=full[0],headerOnly=full[:,0],
                hist=q['hist'][0],noNeighbor=q['masked'][0],timingOnly=q['timingOnly'],
                rollOnly=q['rollOnly'],greedy=q['greedy'])
    pred=dict(naturalMode=q['mode'],naturalMaskedMode=q['maskedMode'],naturalNoNeighbor=q['masked'][d,d],
              naturalPrior=q['hist'][d,d],fixedMode=np.broadcast_to(q['mode'][0],full[0].shape),
              fixedMaskedMode=np.broadcast_to(q['maskedMode'][0],full[0].shape),**{k:v for k,v in sample.items() if k not in ('natural','fixed','headerOnly')})
    fixed=full[0];vary=full[d,d]
    ii,jj=np.triu_indices(N,1)
    spread={};paired={}
    for key,y in sample.items():
        p=decode(y,book)
        b=cell if key not in ('natural','headerOnly') else None
        result=compare(y[ii],y[jj],p[ii],p[jj],b,cc=key in ('natural','fixed','headerOnly'))
        spread[key]=dict(unique=count(p),**result)
    for key,y in pred.items():
        n=key.startswith('natural')
        y0=vary if n else fixed
        paired[key]=compare(y0,y,decode(y0,book),decode(y,book),None if n else cell)
    # Random tape at matched header, all headers equally represented.
    # Pairwise divergence in a 16x16 grid can be computed by weighting exact label frequencies.
    var=variance(pix);low=variance(coarse(pix,pal))
    disp=dict(fixedHeader=var['total']*var['residualAfterHeader']*N/(N-1),
              fixedTape=var['total']*(100-var['tape'])*N/(N-1))
    exposure=dict(uniqueActor=count(q['actors']),uniqueBackground=count(q['worlds']),uniqueConditions=count(q['r']),
                  variableConditionalSites=frac((q['r']!=q['r'][:1]).any(0)),variableSampledSites=frac((fixed!=fixed[:1]).any(0)))
    return dict(prompt=PROMPTS[j],spread=spread,paired=paired,variance=dict(labels=var,rgb8=low),crossedSpread=disp,scope=exposure,classification=classify(pix,modes))
def reduce(data):
    if isinstance(data[0],dict):return {k:reduce([x[k] for x in data]) for k in data[0] if k!='prompt' and all(k in a for a in data)}
    return float(np.mean(data))
def tidy(x):
    if isinstance(x,dict):return {k:tidy(v) for k,v in x.items()}
    if isinstance(x,list):return [tidy(i) for i in x]
    if isinstance(x,(np.floating,float)):return round(float(x),6)
    if isinstance(x,np.integer):return int(x)
    return x
def run_metrics():
    out={}
    for name in FONTS:
        results=[]
        for j in range(len(PROMPTS)):
            q=evaluate(name,j)
            print(name,j,'variation',*[round(q['spread'][k]['pixels'],3) for k in ('natural','fixed')],
                'selector',round(q['variance']['labels']['header'],3),'coarse',round(q['variance']['rgb8']['header'],3),
                'neighbors',round(q['paired']['noNeighbor']['pixels'],3),'class',q['classification']['accuracy'],flush=True)
            results.append(q)
        out[name]=dict(prompts=results,average=reduce(results))
    save('stats.json',tidy(out))
if __name__=='__main__':run_metrics()

