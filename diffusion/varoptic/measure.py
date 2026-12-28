"""Numerical ceilings and direct encodings, proven against actual font glyphs."""
from fit import *
import math
from PIL import Image
from scipy.ndimage import gaussian_filter
sys.path.insert(0,str(BASE/'latent'))
from check import Font
FONTS=['Fine','Photo2Small','Photo2','Photo4']
def rider_batch():
    root=RIDER/'out'/'simple'
    items=[json.loads(line) for line in (root/'rows.jsonl').read_text(encoding='utf-8-sig').splitlines()]
    assert len(items)==4
    mask=np.fromfile(root/'masks.u8',np.uint8).reshape(4,128,192)
    assert np.unique(mask).tolist()==[0,1,2]
    pins=read(RIDER/'pins.json')
    images=[]
    for i,r in enumerate(items):
        assert i==r['index'] and r['split']=='eval_only'
        name=r['page'].strip('/').split('/')[-1]+'.jpg'
        p=RIDER/'cache'/name
        assert sha(p.read_bytes())==pins[name]
        with Image.open(p) as img:
            c=r['crop']
            l,t=c['left'],c['top']
            ref=img.convert('RGB').crop((l,t,l+c['width'],t+c['height'])).resize((192,128),Image.Resampling.LANCZOS)
            images.append(np.asarray(ref))
        r['original_sha256']=pins[name]
        r['reference_sha256']=sha(images[-1])
    return np.stack(images),items,mask
def sample(rows,test):
    # Balanced evaluation, preselected by image SHA, 25 distinct held photographers.
    selected=[]
    seen=set()
    for group in sorted({r['category'] for r in rows}):
        left=5
        for i in sorted(test,key=lambda j:rows[j]['sha256']):
            if rows[i]['category']!=group or rows[i]['owner'] in seen: continue
            selected.append(i)
            seen.add(rows[i]['owner'])
            left-=1
            if left==0: break
        assert left==0
    return selected
def patches(x,b):
    return x.reshape(len(x),128//b,b,192//b,b,3).transpose(0,1,3,2,4,5).reshape(-1,b*b*3)
def score(one,two,mask=None):
    rgb=one.astype(np.float64)
    rec=two.astype(np.float64)
    err=rec-rgb
    x,y=[q@np.array([.299,.587,.114]) for q in (rgb,rec)]
    smooth=lambda f:gaussian_filter(f,1.5,mode='reflect',radius=5)
    a,b=smooth(x),smooth(y)
    c1,c2=2.55**2,7.65**2
    ssim=((2*a*b+c1)*(2*(smooth(x*y)-a*b)+c2))/((a*a+b*b+c1)*(smooth(x*x)+smooth(y*y)-a*a-b*b+c2))
    grad=lambda f:np.r_[np.diff(f,axis=0).ravel(),np.diff(f,axis=1).ravel()]
    g,h=grad(x),grad(y)
    mse=(err**2).mean()
    r=dict(psnr=10.*np.log10(65025/mse),mse=mse,mae=np.abs(err).mean(),ssim_y=ssim.mean(),
        gradient_mae=np.abs(g-h).mean(),gradient_rms_ratio=np.sqrt((h@h)/(g@g)),
        strong_edge_mae=np.abs(g-h)[np.abs(g)>=20].mean())
    for step in (2,4):
        seam=np.r_[np.broadcast_to((np.arange(1,128)%step==0)[:,None],(127,192)).ravel(),
                   np.broadcast_to((np.arange(1,192)%step==0)[None,:],(128,191)).ravel()]
        r[f'boundary_penalty_{step}']=np.abs(g-h)[seam].mean()-np.abs(g-h)[~seam].mean()
    if mask is not None:
        for label,value in [('rider',1),('gear',2)]:
            r[label+'_rmse']=np.sqrt((err[mask==value]**2).mean())
    return r
def report(ref,rec,masks):
    scorelist=[score(a,b,masks[i] if i<len(masks) else None) for i,(a,b) in enumerate(zip(ref,rec))]
    def avg(s):
        r={key:float(np.mean([a[key] for a in s])) for key in s[0]}
        r['pooled_psnr']=10.*np.log10(65025/r['mse'])
        return r
    return dict(cyclists=avg(scorelist[:4]),flowers=avg(scorelist[4:]),each=scorelist)
def native(name,ref,agg):
    d=OUT/name
    font=Font(d/'Decode.ttf')
    m=font.meta
    b=m['block']
    pal=np.array(m['palette'],np.uint8)
    code=np.fromfile(d/'decoder.u8',np.uint8).reshape(m['codes'],b*b)
    assert sha(code)==m['projection']
    if 'layers' in m: assert np.array_equal(font.book,code)
    ids=encode(patches(ref,b),pal[code].reshape(len(code),-1)).reshape(len(ref),128//b,192//b)
    target=code[ids].reshape(len(ref),128//b,192//b,b,b).transpose(0,1,3,2,4).reshape(len(ref),128,192)
    lines=[font.line(i) for i in ids]
    shaped=np.stack([font.test(line,t) for line,t in zip(lines,target)])
    assert np.array_equal(shaped,target)
    (d/'cyclists.txt').write_bytes(('\n'.join(lines[:4])+'\n').encode())
    np.save(d/'cyclists.npy',pal[shaped[:4]])
    stats={k:m[k] for k in ('bytes','GSUB','GPOS','glyphs','passes','block','codes','projection')}
    stats.update(ttf_sha256=sha((d/'Decode.ttf').read_bytes()),palette_entries=len(pal),
        tile_slots_per_picture=ids[0].size,utf8_bytes_per_picture=len(lines[0].encode()),
        code_width_bits=math.ceil(math.log2(m['codes'])),occupied_codes=len(np.unique(ids)),
        occupied_codes_cyclists=len(np.unique(ids[:4])),
        hb_exact_pixels=int(target.size),hb_lines=len(lines),hb_median_ms=float(np.median(font.times)),
        hb_p95_ms=float(np.percentile(font.times,95)),line_hashes=[sha(z.encode()) for z in lines])
    agg['native'][name]=stats
    return pal[shaped]
def main():
    ref,labels,mask=rider_batch()
    flowers,rows,train,test=source()
    sel=sample(rows,test)
    np.save(OUT/'reference.npy',ref)
    ref=np.concatenate([ref,flowers[sel]])
    save(OUT/'sources.json',dict(cyclists=labels,flowers=[rows[i] for i in sel],
            annotations_sha256=sha(mask),flower_cache=read(CACHE/'index.json')))
    agg=dict(n_cyclists=4,n_flowers=len(sel),native={},metrics={})
    def log(name,rec):
        stats=report(ref,rec,mask)
        agg['metrics'][name]=stats
        print(name,' '.join('%s %.2fdB %.4f SSIM %.2f grad'%(k,stats[k]['pooled_psnr'],stats[k]['ssim_y'],stats[k]['gradient_mae']) for k in ('cyclists','flowers')),flush=True)
    for name,bank in [('Color16','Fine'),('Color255','Photo2')]:
        pal=np.array(read(OUT/bank/'codec.json')['palette'],np.uint8)
        rec=pal[cKDTree(pal).query(ref.reshape(-1,3))[1]].reshape(ref.shape)
        np.save(OUT/(name+'.npy'),rec[:4])
        log(name,rec)
    for name in FONTS:
        log(name,native(name,ref,agg))
        print('HB median %.2f ms'%agg['native'][name]['hb_median_ms'],flush=True)
        save(OUT/'metrics.json',agg)
if __name__=='__main__': main()

