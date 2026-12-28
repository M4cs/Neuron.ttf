"""Frozen diagnostics for the two dictionaries and six controls. No fitting."""
from pixel import *
from scipy.ndimage import gaussian_filter,uniform_filter
L=np.array([.299,.587,.114],'f4')
def avg(x):return float(np.mean(x,dtype='f8'))
def deltas(y):
    return np.diff(y,axis=1),np.diff(y,axis=0).T
def attributes(x):
    y=x.astype('f4')@L
    g=deltas(y)
    mu=uniform_filter(y,7)
    var=uniform_filter(y*y,7)-mu*mu
    hp=y-gaussian_filter(y,1.2)
    tile=blocks(x).reshape(N,4,3)
    span=np.ptp((tile.astype('f4')@L),axis=1)
    edges=[np.abs(v)>=24 for v in g]
    edgeN=sum(int(e.sum())for e in edges)
    return dict(y=y,g=g,mu=mu,var=var,hp=hp,span=span,edge=edges,nedge=edgeN)
def scores(a,b,ref,bands,colors):
    u=a.astype('i4')-b
    square=np.square(u)
    mse=avg(square)
    cur=attributes(b)
    v=cur['mu'];w=ref['mu'];cov=uniform_filter(cur['y']*ref['y'],7)-v*w
    s=((2*w*v+6.5025)/(w*w+v*v+6.5025)*(2*cov+58.5225)/(cur['var']+ref['var']+58.5225))
    ge=[np.abs(l-r)for l,r in zip(cur['g'],ref['g'])]
    touch=sum(int(np.count_nonzero(l&r))for l,r in zip(cur['edge'],ref['edge']))
    total=cur['nedge']+ref['nedge']
    tiles=blocks(b).reshape(N,4,3)
    flat=(tiles==tiles[:,:1]).all((1,2))
    cnt=np.bincount(bands,minlength=4)
    err=np.bincount(bands,weights=blocks(square).sum(1),minlength=4)
    empty=np.bincount(bands,weights=flat,minlength=4)
    metrics=dict(psnr=10*math.log10(255**2/mse),mse=mse,mae=avg(np.abs(u)),ssim=avg(s[3:-3,3:-3]),
        gradientMAE=.5*sum(avg(t)for t in ge),interiorMAE=.5*sum(avg(t[:,::2])for t in ge),
        boundaryMAE=.5*sum(avg(t[:,1::2])for t in ge),gradient=.5*sum(avg(np.abs(t))for t in cur['g']),
        highPassRMSE=math.sqrt(avg(np.square(cur['hp']-ref['hp']))),detailRMS=math.sqrt(avg(np.square(cur['hp']))),
        edgeF1=2*touch/total if total else 1.,flat=avg(flat),colors=int(colors))
    return dict(metrics=metrics,edge=[touch,cur['nedge'],ref['nedge']],bands=dict(count=cnt.tolist(),sse=err.tolist(),flat=empty.tolist()))
def setup():
    cfg=read(OUT/'fixed.json')
    _,held,photos=sources()
    _,pal,books,d=tables()
    assert d==cfg['dictionary'] and held==read(OUT/'held.json')
    pix=read(OUT/'pixel.json');idx=read(OUT/'encoding.json')
    assert pix['control']==idx['metadata']==digest(OUT/'fixed.json')
    assert digest(OUT/'pixel.npz')==pix['index']
    px=np.load(OUT/'pixel.npz')
    lookup={}
    for k in pal:
        buf=np.zeros(2**24,px[k].dtype)
        buf[px['key']]=px[k];lookup[k]=buf
    ids=np.load(OUT/'ids.npy',mmap_mode='r')
    assert sha(ids)==idx['ids'] and idx['encoding']==GRID
    return held,photos,books,pal,lookup,ids
def getrow(k,r,photos,books,pal,lookup,ids):
    x=photos[r['collection']][r['index']]
    assert sha(x)==r['hash']
    a,b,c=ids[k]
    key=pack(x)
    values=dict(Photo2=image(books['Photo2'][a]),Lumen=image(books['Lumen'][b]),
                contractFixed=image(books['contractSearch'][b]),contractSearch=image(books['contractSearch'][c]),
                nestedFixed=image(books['nestedFixed'][b]))
    for model,name in [('pixelPhoto2','Photo2'),('pixelNested','nested'),('pixelLumen','Lumen')]:
        values[model]=pal[name][lookup[name][key]]
    assert list(values)==MODELS
    return x,values
def run():
    begin=time.monotonic()
    held,photos,books,pal,lookup,ids=setup()
    rows=[];samples=[]
    chosen=[min((r for r in held if r['category']==cat),key=lambda r:r['hash'])['hash']for cat in sorted({r['category']for r in held})]
    print('Fixed examples',len(chosen),flush=True)
    for k,r in enumerate(held):
        x,values=getrow(k,r,photos,books,pal,lookup,ids)
        ref=attributes(x)
        bands=np.digitize(ref['span'],[4.,16.,48.])
        metrics={name:scores(x,v,ref,bands,len(np.unique(pack(v))))for name,v in values.items()}
        mse=lambda mode:metrics[mode]['metrics']['mse']
        assert mse('contractFixed')>=mse('contractSearch')>=mse('pixelPhoto2')
        assert mse('Photo2')>=mse('pixelPhoto2') and mse('nestedFixed')>=mse('pixelNested')>=mse('pixelLumen')
        assert mse('Lumen')>=mse('pixelLumen')
        expected=dict(gradient=.5*sum(avg(np.abs(g))for g in ref['g']),detailRMS=math.sqrt(avg(ref['hp']**2)),
                      colors=len(np.unique(pack(x))),nedge=ref['nedge'])
        rec=dict(slot=k,reference=expected,measured=metrics,**r)
        rows.append(rec)
        if r['hash']in chosen:samples.append((k,np.stack([x,*values.values()])))
        if k+1 in [100,300,527,800,1000,1212]:print(k+1,round(time.monotonic()-begin,2),'s',flush=True)
    for m,name in enumerate(GRID):
        assert abs(np.mean([r['measured'][name]['metrics']['psnr']for r in rows])-read(OUT/'encoding.json')['checkPSNR'][m])<1e-7
    (OUT/'measurements.jsonl').write_bytes(('\n'.join(json.dumps(r,ensure_ascii=False,allow_nan=False)for r in rows)+'\n').encode())
    np.stack([b for k,b in samples]).tofile(OUT/'samples.rgb')
    put(OUT/'samples.json',dict(measurements=digest(OUT/'measurements.jsonl'),rgb=digest(OUT/'samples.rgb'),
          slots=[k for k,b in samples],modes=['reference',*MODELS],elapsed=time.monotonic()-begin))
if __name__=='__main__':run()
