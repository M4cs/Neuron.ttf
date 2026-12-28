"""Frozen, common-ID held photo reconstruction. No fitting or model updates."""
from local import *
from scipy.spatial import cKDTree
from scipy.ndimage import uniform_filter
import scipy

MODES=['repeat','bicubic','bicubic255','continuous','macro']
LUMA=np.array([.299,.587,.114],'f4')
def encode(x,tree):
    q=blocks(x,2).reshape(-1,12)
    d,id2=tree.query(q,k=2,workers=1)
    tie=np.flatnonzero(d[:,0]==d[:,1])
    if len(tie):
        ids=tree.query_ball_point(q[tie],d[tie,0]+1e-7,workers=1)
        id2[tie,0]=[min(g)for g in ids]
    return id2[:,0].reshape(H,W).astype('<u2'),len(tie)
def gradients(x):
    return [np.diff(x,axis=1),np.diff(x,axis=0).T]
def avg(x):return float(x.mean(dtype='f8'))
def score(x,truth):
    rgb,luma,g,a,va=truth
    x=x.astype('f4',copy=False)
    err=x-rgb
    mse=avg(err**2);mae=avg(np.abs(err))
    y=x@LUMA
    b=uniform_filter(y,7)
    vb=uniform_filter(y*y,7)-b*b
    co=uniform_filter(luma*y,7)-a*b
    ssim=avg((((2*a*b+6.5025)/(a*a+b*b+6.5025))*((2*co+58.5225)/(va+vb+58.5225)))[3:-3,3:-3])
    gg=gradients(y)
    errors=[np.abs(p-q)for p,q in zip(gg,g)]
    edge=.5*sum(avg(t[:,3::4]) for t in errors)
    inner=.5*sum(avg(t[:,np.arange(t.shape[1])%4!=3]) for t in errors)
    return dict(psnr=10*math.log10(255**2/mse),mse=mse,mae=mae,ssim=ssim,
                gradientMAE=.5*sum(avg(t)for t in errors),boundaryMAE=edge,innerMAE=inner,
                absGradient=.5*sum(avg(np.abs(t))for t in gg))
def target(x):
    rgb=x.astype('f4');y=rgb@LUMA;a=uniform_filter(y,7)
    return rgb,y,gradients(y),a,uniform_filter(y*y,7)-a*a
def bicubic(x):
    return np.asarray(Image.fromarray(x).resize((384,256),Image.Resampling.BICUBIC))
class Quantizer:
    def __init__(self,palette):
        self.table=np.full(2**24,255,'u1')
        self.pal=palette
        self.tree=cKDTree(palette)
    def __call__(self,x):
        pix=x.reshape(-1,3)
        q=pix.astype('i4')
        keys=(q[:,0]<<16)+(q[:,1]<<8)+q[:,2]
        missing=self.table[keys]==255
        self.table[keys[missing]]=self.tree.query(pix[missing],workers=1)[1].astype('u1')
        return self.pal[self.table[keys]].reshape(x.shape)
def summary(rows):
    scores=rows[0]['metrics']
    values={mode:{key:np.array([r['metrics'][mode][key]for r in rows])for key in scores[mode]}for mode in MODES}
    means={mode:{key:avg(v)for key,v in d.items()}for mode,d in values.items()}
    owner,inv=np.unique([r['owner']for r in rows],return_inverse=True)
    rng=np.random.default_rng(621404)
    draw=rng.integers(0,len(owner),(4096,len(owner)),dtype='i4')
    count=np.bincount(inv)[draw].sum(1)
    delta={}
    for mode in MODES[:-1]:
        bymetric={}
        for metric in ['psnr','mse','mae','ssim','gradientMAE','innerMAE','boundaryMAE']:
            d=values['macro'][metric]-values[mode][metric]
            dist=np.bincount(inv,weights=d)[draw].sum(1)/count
            bymetric[metric]=dict(mean=avg(d),median=float(np.median(d)),CI95=np.quantile(dist,[.025,.975]).tolist(),
                     wins=int((d>0 if metric in ['psnr','ssim']else d<0).sum()),ties=int((d==0).sum()))
        delta[mode]=bymetric
    return dict(n=len(rows),owners=len(owner),mean=means,macroMinus=delta,
                referenceGradient=float(np.mean([r['referenceGradient']for r in rows])))
def report():
    begin=time.monotonic()
    train,held,spec,book,pal=load()
    lock=read(OUT/'locked.json')
    assert lock['codec']==filehash(OUT/'codec.json')and lock['meanSHA']==filehash(OUT/'mean.npy')
    assert lock['training']==filehash(OUT/'training.json')
    quant=Quantizer(pal)
    table=np.fromfile(OUT/'decoder.u8','u1').reshape(K,16)
    assert sha(table)==lock['projection']
    colors=pal[table];orig=pal[book]
    continuous=np.load(OUT/'mean.npy')
    tree=cKDTree(orig.reshape(K,12))
    old=np.load(CAM/'tokens.npy',mmap_mode='r')
    assert sha(old)==read(CAM/'corpus.json')['tokens']
    rgb=np.load(SRC/'pixels.npy',mmap_mode='r')
    control=[]
    for n in range(0,len(train),179):
        r=train[n];assert r['split']=='train'
        x=rgb[r['index']]
        assert sha(x)==r['resized']
        ids,ties=encode(x,tree)
        assert np.array_equal(ids,old[n]),(n,(old[n]!=ids).sum())
        control.append(dict(index=r['index'],ids=sha(ids),ties=ties))
    print('TRAIN ID calibration',len(control)*W*H,'exact',flush=True)
    choices=[min([r for r in held if r['category']==c],key=lambda r:r['sha256'])['index']
             for c in sorted({r['category']for r in held})]
    samples={}
    rows=[None]*len(held)
    allIds=np.empty((len(held),H,W),'<u2')
    for j,(k,r,low,hi,size) in enumerate(images(held,'test')):
        ids,ties=encode(low,tree)
        allIds[k]=ids
        small=render(orig,ids)
        naive=small.repeat(2,0).repeat(2,1)
        cubic=bicubic(small)
        fixed=quant(cubic)
        pred=render(continuous,ids)
        macro=render(colors,ids)
        ref=target(hi)
        scores={m:score(xs,ref) for m,xs in zip(MODES,[naive,cubic,fixed,pred,macro])}
        rows[k]=dict(index=r['index'],owner=r['owner'],category=r['category'],size=size,credit=r['credit'],
                original=r['sha256'],low=sha(low),target=sha(hi),tokens=sha(ids),ties=ties,macro=sha(macro),
                sourceSizedOrLarger=min(size[0]/384,size[1]/256)>=1,metrics=scores,
                referenceGradient=.5*sum(avg(np.abs(t))for t in ref[2]))
        if r['index']in choices:samples[r['index']]=np.stack([hi,naive,cubic,fixed,macro])
        if j%100==99:print(j+1,'held',round(time.monotonic()-begin,2),'s',flush=True)
    np.save(OUT/'held-tokens.npy',allIds)
    (OUT/'held.jsonl').write_bytes(('\n'.join(json.dumps(r,ensure_ascii=False,allow_nan=False)for r in rows)+'\n').encode())
    np.stack([samples[n]for n in choices]).tofile(OUT/'held.rgb')
    result=dict(locked=filehash(OUT/'locked.json'),decoder=sha(table),lens=TTF,macro=filehash(OUT/'Latent.ttf'),
        records=filehash(OUT/'held.jsonl'),tokens=sha(allIds),tieCount=sum(r['ties']for r in rows),
        sites=int(allIds.size),distinct=int(len(np.unique(allIds))),calibration=control,
        bootstrap='4096 paired resamples of whole held photographers per stratum, mean over resampled photos, seed 621404',
        pillow=PIL.__version__,scipy=scipy.__version__,numpy=np.__version__,categories={},elapsed=time.monotonic()-begin,
        samples=dict(data=filehash(OUT/'held.rgb'),indices=choices,selection='smallest source SHA-256 per held class',
                     order=['target','repeat','bicubic','bicubic255','macro']))
    for group,subset in [('all',rows),('fullSize',[r for r in rows if r['sourceSizedOrLarger']]),
                         ('upsampled',[r for r in rows if not r['sourceSizedOrLarger']])]:
        s=result[group]=summary(subset)
        print(group,s['n'],{m:round(stats['psnr'],4) for m,stats in s['mean'].items()},flush=True)
        for m,v in s['macroMinus'].items():print(m,v['psnr'],flush=True)
    for key in sorted({r['category']for r in rows}):
        result['categories'][key]=summary([r for r in rows if r['category']==key])
    put(OUT/'evaluation.json',result)
if __name__=='__main__':report()
