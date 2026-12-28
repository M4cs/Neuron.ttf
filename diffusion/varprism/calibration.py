"""Diagnostic reconstruction of explicitly reserved TRAIN calibration groups only."""
from prism import *
import scipy,PIL
from PIL import Image
from scipy.ndimage import uniform_filter
MODES=['repeat','bicubic','bicubic4095','large']
LUMA=np.array([.299,.587,.114],'f4')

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
        self.table=np.full(2**24,65535,'<u2')
        self.pal=palette
        self.tree=cKDTree(palette)
    def __call__(self,x):
        pix=x.reshape(-1,3)
        q=pix.astype('i4')
        keys=(q[:,0]<<16)+(q[:,1]<<8)+q[:,2]
        missing=self.table[keys]==65535
        self.table[keys[missing]]=self.tree.query(pix[missing],workers=1)[1].astype('<u2')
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
            d=values['large'][metric]-values[mode][metric]
            dist=np.bincount(inv,weights=d)[draw].sum(1)/count
            bymetric[metric]=dict(mean=avg(d),median=float(np.median(d)),CI95=np.quantile(dist,[.025,.975]).tolist(),
                     wins=int((d>0 if metric in ['psnr','ssim']else d<0).sum()),ties=int((d==0).sum()))
        delta[mode]=bymetric
    return dict(n=len(rows),owners=len(owner),mean=means,largeMinus=delta,
                referenceGradient=float(np.mean([r['referenceGradient']for r in rows])))

def run():
    dst=TRAIN/'large';report=dst/'diagnostic.json'
    if report.exists():raise FileExistsError(report)
    lock=read(dst/'locked.json')
    pairs=TRAIN/'large-pairs.jsonl'
    assert lock['pairs']==digest(pairs)
    rows,_,_=batches()
    _,book,pal=loadcode()
    ids=np.load(TRAIN/'large-cal.npy',mmap_mode='r')
    tf=np.load(MASTER/'context/train.npy',mmap_mode='r')
    chosen=[d for d in items(pairs)if d['fold']==1]
    assert len(chosen)==len(ids)==802
    table=np.fromfile(dst/'calibration.u16','<u2').reshape(K,16)
    high,orig=pal[table],pal[book]
    quant=Quantizer(pal)
    scores=[];t0=time.perf_counter()
    for j,(d,z)in enumerate(zip(chosen,ids)):
        k=d['train'];r=rows[k]
        assert r['split']=='train' and subgroup(r)==(d['group'],1)and d['tokens']==sha(z)
        if d['source']=='pd':
            _,truth=fullcommons(r)
        else:
            truth=np.ascontiguousarray(tf[k].reshape(H,W,4,4,3).transpose(0,2,1,3,4)).reshape(256,384,3)
        assert sha(truth)==d['high']
        ref=target(truth)
        small=render(orig,z)
        repeat=small.repeat(2,0).repeat(2,1)
        cubic=bicubic(small)
        fixed=quant(cubic)
        native=render(high,z)
        metrics={m:score(x,ref)for m,x in zip(MODES,[repeat,cubic,fixed,native])}
        scores.append(dict(index=d['train'],owner=d['group'],method=d['method'],source=d['source'],referenceGradient=.5*sum(avg(np.abs(t))for t in ref[2]),metrics=metrics))
        if j%100==99:print(j+1,'samples',round(time.perf_counter()-t0,2),'s',flush=True)
    save(dst/'diagnostic.jsonl',scores)
    rep=dict(scope='TRAIN calibration. Fit readout excludes these groups, but dictionary sees all training rows and strength was selected using these targets.',calibration=sha(table),records=digest(dst/'diagnostic.jsonl'),locked=digest(dst/'locked.json'),numpy=np.__version__,scipy=scipy.__version__,pillow=PIL.__version__,groups={},bootstrap='4096 paired resamples of groups within each source stratum. Mean per-image score. Seed 621404.')
    for key,rs in [('all',scores),('flowers',[d for d in scores if d['source']=='tf']),('commons',[d for d in scores if d['source']=='pd']),('commonsOriginal',[d for d in scores if d['method']=='Commons original pair']),('commonsReencoded',[d for d in scores if d['method']=='Commons re-encoded pair'])]:
        s=rep['groups'][key]=summary(rs)
        s['pooledPSNR']={m:10*math.log10(255**2/s['mean'][m]['mse'])for m in MODES}
        if key in ['all','flowers','commons']:
            assert abs(s['mean']['large']['mse']-lock['calibration']['projected'][key]['mse'])<1e-5
            assert abs(s['mean']['repeat']['mse']-lock['calibration']['control'][key]['mse'])<1e-5
        print(key,s['n'],s['pooledPSNR'],s['largeMinus']['bicubic']['psnr'],flush=True)
    rep['seconds']=time.perf_counter()-t0
    put(report,rep)
if __name__=='__main__':run()
