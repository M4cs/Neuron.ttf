"""TRAIN-only descriptive ceiling. No model writes and no held data."""
from local import *
from evaluate import bicubic,Quantizer
from projection import metrics,layers

def control():
    train,_,_,book,pal=load()
    orig=pal[book]
    t=read(OUT/'training.json')
    assert filehash(OUT/'train-rows.json')==t['trainMetadata']
    rows={r['index']:r for r in read(OUT/'train-rows.json')if r['subset']=='calibrate'}
    selected=[r for r in train if r['index']in rows]
    order={r['index']:i for i,r in enumerate(train)}
    shape=len(selected)*W*H*16*3
    assert len(selected)==t['calibration']
    with np.load(OUT/'training.npz')as data:
        assert sha(data['sums'])==t['sums'] and sha(data['count'])==t['count']
        assert t['squares']==data['squares'].tolist()
        c,total,sq=data['count'][1],data['sums'][1],data['squares'][1]
    den=c[:,None,None].clip(min=1)
    oracle=total/den
    quant=Quantizer(pal)
    ids=quant.tree.query(oracle.reshape(-1,3),workers=1)[1].reshape(K,16).astype('u1')
    controls={'tileOracle':metrics(oracle,c,total,sq),'tileOracle255':metrics(pal[ids],c,total,sq),
              'repeat':metrics(pal[repeated(book)],c,total,sq)}
    array=np.load(CAM/'tokens.npy',mmap_mode='r')
    assert sha(array)==t['tokenSHA']
    assert abs(controls['repeat']['mse']-read(OUT/'locked.json')['baseCalibration']['mse'])<1e-6
    sse={'bicubic':0,'bicubic255':0}
    for k,r,x,y,size in images(selected,'train'):
        z=array[order[r['index']]]
        assert sha(z)==rows[r['index']]['token'] and sha(y)==rows[r['index']]['high']
        smooth=bicubic(render(orig,z))
        for key,im in [('bicubic',smooth),('bicubic255',quant(smooth))]:
            sse[key]+=int(np.square(im.astype('i4')-y).sum(dtype='i8'))
    for key,n in sse.items():
        mse=n/shape
        controls[key]=dict(mse=mse,psnr=10*math.log10(255**2/mse))
    result=dict(split='TRAIN calibration shared for bound and scores. No test photos.',
        bound='Per-ID, per-channel conditional means use the calibration answers themselves. Exact minimum pooled squared error for a one-token lookup decoder on these examples. Exploratory only.',
        colors='Nearest RGB among all 255 Lens colors for each tile pixel. Missing codes fill with one palette entry. Font layer constraint relaxed.',
        scores=controls,layersIfProjected=layers(ids),trainRecords=len(selected),trainPhotographers=len({r['owner']for r in selected}),
        positions=int(c.sum()),unused=int((c==0).sum()),aggregation='10 log10 of 255 squared divided by pooled MSE, distinct from main mean per-image PSNR')
    put(OUT/'ceiling.json',result)
    print(result,flush=True)
if __name__=='__main__':control()
