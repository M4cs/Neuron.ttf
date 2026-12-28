"""2x2 VQ and supervision for the dense 96x64 experiment. No validation labels."""
from varstudent import *
from varbank import historical
SITE=OUT/'varfinebank'
K=4096; R=2304; MIX=14*16
def patches2(x):
    return x.reshape(-1,64,2,96,2).transpose(0,1,3,2,4).reshape(-1,64,96,4)
def packed(x):
    return x[...,0].astype('u2')+(x[...,1].astype('u2')<<4)+(x[...,2].astype('u2')<<8)+(x[...,3].astype('u2')<<12)
def unpacked(x):
    return ((np.asarray(x)[...,None]>>np.arange(0,16,4))&15).astype('u1')
def mode2(x,dist):
    # Categorical medoid, deterministic earliest-position tie.
    cost=sum(dist[x[...,i,None],x] for i in range(4))
    return np.take_along_axis(x,cost.argmin(-1)[...,None],axis=-1)[...,0]
def scenes():
    _,_,old,_=historical(0)
    assert len(old)==3456
    running=sha256()
    for i in range(0,len(old),320):
        t=old[i:i+320];running.update(t);yield t
    rows,a,w=open_mix('joint50')
    for i in range(0,len(rows),320):
        j=slice(i,i+320)
        t=np.where(a[j]<16,a[j],w[j]);running.update(t);yield t
    assert running.hexdigest()==get(OUT/'varjoint50bank/codec.json')['inputScenes']
    rows,x=corpus('train')
    assert len(rows)==8424
    for i in range(0,len(rows),320):yield x[i:i+320]
def nearest(book,dist):
    mats=torch.as_tensor(dist,dtype=torch.float32,device=DEVICE)
    old=torch.as_tensor(book,dtype=torch.long,device=DEVICE)
    out=[]
    for j in range(0,65536,2048):
        v=torch.as_tensor(unpacked(np.arange(j,j+2048)),device=DEVICE).long()
        d=sum(mats[v[:,q,None],old[None,:,q]] for q in range(4))
        out.append(d.argmin(1).cpu().numpy())
    return np.concatenate(out).astype('<u2')
def make():
    SITE.mkdir(exist_ok=True)
    torch.set_num_threads(1)
    if (SITE/'codec.json').exists():
        assert digest(SITE/'codes.u16')==get(SITE/'codec.json')['codesDigest']
        return
    # Count all patterns directly. One histogram, one data split.
    ti=time.perf_counter()
    c=get(PREVIOUS/'codec.json')
    d=distances(c['palette'])
    ledger=dict(base=digest(OUT/'varjoint50bank/split.json'),added=digest(ART/'train.json'),split='train',trainingRows=58424)
    put(SITE/'split.json',ledger)
    h=np.zeros(65536,'i8')
    whole=sha256()
    ptr=np.memmap(SITE/'codes.u16',mode='w+',dtype='<u2',shape=(58424,64,96))
    z=0
    for x in scenes():
        assert x.max()<16
        whole.update(x)
        v=packed(patches2(x));h+=np.bincount(v.ravel(),minlength=65536)
        ptr[z:z+len(x)]=v;z+=len(x)
    assert z==58424
    # Learn the dictionary from training patch frequencies. The encoder
    # assigns uncommon motifs by summed palette metric, without a target at runtime.
    ids=np.argsort(-h,kind='stable')
    book=unpacked(ids[:K])
    assert (h[ids[:K]]>0).all()
    print('Distinct training motifs',np.count_nonzero(h),'direct coverage',h[ids[:K]].sum()/h.sum(),'count for conditioning',h[ids[:R]].sum()/h.sum(),flush=True)
    a=nearest(book,d)
    assert np.array_equal(a[ids[:K]],np.arange(K))
    for i in range(0,len(ptr),320):
        v=ptr[i:i+320]
        v[:]=a[v]
    ptr.flush();del ptr
    np.savez_compressed(SITE/'motifs.npz',counts=h,nearest=a,conditions=nearest(book[:R],d))
    book.tofile(SITE/'decoder.u8')
    mode2(book,d).tofile(SITE/'small.u8')
    palette=np.array(c['palette'])
    lum=palette[book].mean(1)@np.array([.299,.587,.114])
    classes=np.where(lum<127,1,2).astype('u1')
    np.savez_compressed(SITE/'classes.npz',classes=classes)
    info=dict(width=192,height=128,codes=K,block=2,codeBits=12,trainingImages=z,trainPatches=int(np.count_nonzero(h)),
      latentsPerImage=6144,method='Empirical categorical VQ, top 4096 on training set with nearest prototype encoding',inputRows=digest(SITE/'split.json'),
      inputScenes=whole.hexdigest(),credits=c['credits'],edition='Neuron Fine',palette=c['palette'],projection=digest(SITE/'decoder.u8'),
      small=digest(SITE/'small.u8'),codesDigest=digest(SITE/'codes.u16'),coverage=h[ids[:K]].sum()/h.sum(),seconds=time.perf_counter()-ti)
    print('2x2 training targets',info['trainingImages'],'seconds',info['seconds'],flush=True)
    put(SITE/'codec.json',info)
if __name__=='__main__':make()
