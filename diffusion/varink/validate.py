"""Independent double-precision 11x11 Gaussian SSIM check plus source and rendering integrity."""
from fixed import *
import csv
from scipy.ndimage import gaussian_filter
def alt(y,v):
    blur=lambda x:gaussian_filter(x,1.5,mode='reflect',radius=5)
    a,b=blur(y),blur(v)
    c1,c2=2.55**2,7.65**2
    score=(2*a*b+c1)*(2*(blur(y*v)-a*b)+c2)/((a*a+b*b+c1)*(blur(y*y)+blur(v*v)-a*a-b*b+c2))
    return float(score.mean())
def check():
    _,held,photos=sources()
    cfg=read(OUT/'fixed.json')
    assert digest(OUT/'held.json')==cfg['metadata']
    controls=read(OUT/'results.json')
    assert digest(OUT/'measurements.jsonl')==controls['data']
    records=[json.loads(line)for line in (OUT/'measurements.jsonl').read_bytes().splitlines()]
    assert len(records)==len(held)==1212
    for name in CREDITS:assert digest(OUT/name)==cfg['credits'][name]==digest(B/name)
    _,colors,books,d=tables()
    assert cfg['dictionary']==d
    maps=np.load(OUT/'ids.npy',mmap_mode='r')
    assert sha(maps)==read(OUT/'encoding.json')['ids']and maps.max()<K
    y=np.array([.299,.587,.114])
    vals=[]
    for i,(r,h) in enumerate(zip(records,held)):
        assert r['slot']==i and all(r[k]==v for k,v in h.items())
        x=photos[r['collection']][r['index']].astype('f8')
        independent=[]
        for j,m in enumerate(GRID[:2]):
            b=books[m][maps[i,j]].reshape(64,96,4,3)
            # Reconstruct each of the four phases without the evaluation reshape code.
            image=np.empty_like(x)
            for k in range(4):image[k//2::2,k%2::2]=b[:,:,k]
            expected=r['measured'][m]['metrics']
            assert abs(np.square(image-x).mean()-expected['mse'])<1e-8
            assert abs(np.abs(image-x).mean()-expected['mae'])<1e-8
            independent.append(alt(x@y,image@y))
        vals.append(independent)
    vals=np.array(vals)
    results={}
    for name,sl in [('all',slice(None)),('flowers',slice(None,527)),('commons',slice(527,None))]:
        s=vals[sl]
        results[name]=dict(n=len(s),means=dict(zip(GRID[:2],s.mean(0).tolist())),delta=float((s[:,1]-s[:,0]).mean()),
                           wins=int((s[:,1]>s[:,0]).sum()))
    put(OUT/'validation.json',dict(images=len(vals),pixels=len(vals)*H*W*2,gaussianSSIM=results,
            method='Independent phased tile reconstruction, RGB MSE and MAE exact. Extra luma SSIM sensitivity uses radius five Gaussian sigma 1.5 with reflected borders.'))
    print(results)
    with (OUT/'categories.csv').open('w',encoding='utf8',newline='')as f:
        names=['psnr','ssim','mae','gradientMAE','edgeF1','highPassRMSE','flat','colors']
        w=csv.writer(f)
        w.writerow(['group','photos','groups','psnrWins']+[m+'_'+k for k in names for m in ['Photo2','Lumen']])
        for kind in ['sources','categories']:
            for label,stats in controls[kind].items():
                w.writerow([label,stats['n'],stats['groups'],stats['pairs']['Lumen-Photo2']['psnr']['wins']]+
                       [round(stats['means'][m][k],6)for k in names for m in ['Photo2','Lumen']])
if __name__=='__main__':check()
