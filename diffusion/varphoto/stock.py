"""Learn an expanded photographic ink palette and a multi-domain tile decoder.
The labels for this codebook are nearest color statistics on training crops.
"""
from encode import *
def dedup(centers,observations,k):
    c=np.unique(centers,axis=0)
    assert len(c)<=k
    if len(c)<k:
        raw,count=np.unique(observations,axis=0,return_counts=True)
        pack=lambda p:np.ascontiguousarray(p).view(np.dtype((np.void,p.itemsize*p.shape[1]))).ravel()
        ids=np.where(~np.isin(pack(raw),pack(c)))[0]
        order=np.argsort(-count[ids],kind='stable')
        c=np.concatenate((c,raw[ids[order[:k-len(c)]]]))
    assert len(c)==k
    return c
def learn(colors=4095,n=128,seed=920015):
    assert PROFILE and not (QROOT/'codec.json').exists()
    init(seed)
    tic=time.perf_counter()
    QROOT.mkdir(exist_ok=True)
    records,x=dataset()
    rng=np.random.default_rng(seed)
    # Each unique photo contributes a fixed number of random training patches.
    y=x.reshape(len(x),64,2,96,2,3).transpose(0,1,3,2,4,5)
    indices=np.array([rng.choice(6144,n,replace=False) for _ in x])
    patches=np.ascontiguousarray(y[np.arange(len(x))[:,None],indices//96,indices%96].reshape(-1,12))
    print('Dictionary',colors,'colors',len(records),'photos',len(patches),'sites',flush=True)
    del y,x
    samples=torch.tensor(patches,device='cuda',dtype=torch.float32)
    # Centering avoids loss of precision near white.
    points=samples.view(-1,3)[::5].contiguous()-128.
    candidate=clusters(points,colors,18)
    palette=dedup((candidate+128).round().clamp(0,255).byte().cpu().numpy(),patches[::3].reshape(-1,3),colors)
    # Keep the final mask color unique for numerical verification.
    if np.any(np.all(palette==[53,46,74],axis=1)):
        i=np.where(np.all(palette==[53,46,74],axis=1))[0][0]
        for v in patches[:8192,:3]:
            if not np.any(np.all(palette==v,axis=1)):palette[i]=v;break
    print('Palette ready',round(time.perf_counter()-tic,2),'s',flush=True)
    # Learned centers include real edge structure. Reserve neutral entries for
    # flat tones so a sampled single color need not invent a micro-pattern.
    learned=clusters(samples[::2].contiguous()-128.,K-colors,24)
    table=torch.tensor(palette.astype('f')-128,device='cuda')
    torch.backends.cuda.matmul.allow_tf32=False
    patchInk=nearest(learned.reshape(-1,3),table).cpu().numpy().astype('<u2').reshape(-1,4)
    solid=np.repeat(np.arange(colors,dtype='<u2')[:,None],4,axis=1)
    proto=np.concatenate((solid,patchInk))
    raw=nearest(samples[::5].contiguous().reshape(-1,3)-128.,table).cpu().numpy().astype('<u2').reshape(-1,4)
    decoder=dedup(proto,raw,K).astype('<u2')
    assert colors>255 and colors<=65534
    decoder.tofile(QROOT/'decoder.u16')
    meta=dict(width=192,height=128,block=2,codes=K,palette=palette.tolist(),inkBits=16,seed=seed,train_count=len(records),
         n_patches=len(samples),samples_sha256=sha(patches),train_sha256=sha('\n'.join(r['resized'] for r in records).encode()),
         projection=sha(decoder),restored=K-len(np.unique(proto,axis=0)),method='Shared RGB and 2x2 k-means, hard color projection and empirical rare-pattern replacement',
         credits=[[0,'Neuron.ttf by Max Bridgland. Experimental photographic diffusion in OpenType.'],
             [13,'TF Flowers CC BY 2.0 and PD12M Commons CC0. Training crops resized, filtered and quantized. See TF-FLOWERS-CREDITS.txt and COMMONS-CREDITS.txt.'],
             [14,'https://creativecommons.org/licenses/by/2.0/']])
    put(QROOT/'codec.json',meta)
    for src,dst in [(CACHE/'LICENSE.txt','TF-FLOWERS-CREDITS.txt'),(MIX/'CREDITS.txt','COMMONS-CREDITS.txt'),(MIX/'LICENSE-Metadata.txt','LICENSE-Metadata.txt')]:
        shutil.copyfile(src,QROOT/dst)
    print('Finished',meta['projection'],'restored',meta['restored'],round(time.perf_counter()-tic,2),'seconds',flush=True)
if __name__=='__main__':learn()
