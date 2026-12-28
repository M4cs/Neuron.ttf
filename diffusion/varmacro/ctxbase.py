"""CPU-only neighborhood workbench. The only accessible image arrays are TRAIN rows."""
from local import *
from scipy.spatial import cKDTree
CTX=OUT/'context'
CTX.mkdir(exist_ok=True)
assert not RUN
def source():
    records=[r for r in read(SRC/'rows.json')if r['split']=='train']
    assert len(records)==3125 and all(int(sha(('flower-07/'+r['owner']).encode())[:5],16)%8!=0 for r in records)
    stats=read(OUT/'training.json')
    assert stats['trainMetadata']==filehash(OUT/'train-rows.json')
    split={r['index']:r for r in read(OUT/'train-rows.json')}
    assert len(split)==len(records)
    fit=np.array([split[r['index']]['subset']=='fit'for r in records])
    assert fit.sum()==2604 and len(fit)-fit.sum()==521
    assert not {r['owner']for r,ok in zip(records,fit)if ok}&{r['owner']for r,ok in zip(records,fit)if not ok}
    z=np.load(CAM/'tokens.npy',mmap_mode='r')
    assert sha(z)==stats['tokenSHA']and z.shape==(3125,64,96)
    code=np.fromfile(BASE/'decoder.u8','u1').reshape(K,4)
    palette=np.array(read(BASE/'codec.json')['palette'],'u1')
    assert sha(code)==read(OUT/'locked.json')['original']
    return z,code,palette,fit,records,split
def train():
    z,code,palette,fit,_,_=source()
    y=np.load(CTX/'train.npy',mmap_mode='r')
    assert y.shape==(3125,H,W,48) and sha(y)==read(CTX/'cache.json')['high']
    return z,code,palette,fit,y
def cache():
    z,_,_,fit,records,split=source()
    assert not (CTX/'cache.json').exists()
    assert filehash(SRC/'flowers.tgz')==ARCHIVE
    y=np.lib.format.open_memmap(CTX/'train.npy','w+','u1',(3125,H,W,48))
    begin=time.monotonic()
    for j,(i,r,x,pic,size) in enumerate(images(records,'train')):
        a=split[r['index']]
        assert sha(pic)==a['high'] and sha(z[i])==a['token']
        y[i]=blocks(pic,4).reshape(H,W,48)
        if j%500==499:print(j+1,round(time.monotonic()-begin,1),flush=True)
    y.flush()
    put(CTX/'cache.json',dict(split='train',high=sha(y),ids=sha(z),fit=sha(fit)))
    print('Cached training references',time.monotonic()-begin,flush=True)
if __name__=='__main__':cache()
