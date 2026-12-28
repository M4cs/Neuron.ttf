"""Prompt-only generation audit. All images read from actual shaped font output.

847 captions, one seeded tape per caption, compared to all 3319 eligible
reference views, without searching for a similar image, matching the pose,
or choosing the best seed. Pixel similarity does not measure recognition.
"""
import sys, os, gc, time
from detail import *
from infer import Sampler
from check import decode
import uharfbuzz as hb
sys.path.insert(0,str(ROOT.parent/'latentablations'))
from study import Captions
from probe import reload,labels,LABELS
import torch
from quality import edge_f1
torch.set_num_threads(1)

def probe_input(x):
    # Palette medoid among each block's four children. Ties use raster order.
    pal=np.asarray(get(BANK/'codec.json')['palette'],dtype='int16')
    error=np.abs(pal[:,None]-pal[None,:]).sum(2).astype('int16')
    out=[]
    for i in range(0,len(x),96):
        v=x[i:i+96].reshape(-1,64,2,96,2).transpose(0,1,3,2,4).reshape(-1,64,96,4)
        d=sum(error[v,v[...,j:j+1]] for j in range(4))
        out.append(np.take_along_axis(v,d.argmin(axis=3,keepdims=True),axis=3)[...,0])
    return np.concatenate(out)

def texture(x):
    mid=x[:,1:-1,1:-1]
    a,b,c,d=x[:,:-2,1:-1],x[:,2:,1:-1],x[:,1:-1,:-2],x[:,1:-1,2:]
    iso=((mid!=a)&(mid!=b)&(mid!=c)&(mid!=d))
    uniform=iso&(a==b)&(a==c)&(a==d)
    result={'isolated4':iso.sum((1,2)),'uniformSpecks':uniform.sum((1,2))}
    for k,start,stride in [('patchBoundary',3,4),('innerMidline',1,4),('subpixel',0,2),('edges',0,1)]:
        rates=[]
        for axis in (1,2):
            a=np.moveaxis(x,axis,2)
            rates.append((a[:,:,start:-1:stride]!=a[:,:,start+1::stride]).mean((1,2)))
        result[k]=sum(rates)/2
    result['seamExcess']=result['patchBoundary']-result['innerMidline']
    return result

def ssim(x,y,luma):
    # Luminance SSIM averaged over non-overlapping 16x16 blocks.
    def group(x):return luma[x].reshape(-1,8,16,12,16).transpose(0,1,3,2,4).reshape(-1,96,256)
    a,b=group(x),group(y)
    u,v=a.mean(2),b.mean(2)
    var=(a*a).mean(2)+(b*b).mean(2)-u*u-v*v
    cov=(a*b).mean(2)-u*v
    q,r=(.01*255)**2,(.03*255)**2
    return ((2*u*v+q)*(2*cov+r)/(u*u+v*v+q)/(var+r)).mean(1)

def score(img,original,net,corpus,reference=False):
    idx=corpus.index if not reference else np.arange(len(img))
    pal=np.asarray(get(BANK/'codec.json')['palette'],dtype='float64')
    rgb=np.abs(pal[:,None]-pal[None,:]).mean(-1)
    luma=pal@[.299,.587,.114]
    truth=labels(corpus.rows)
    guess=net.predict(probe_input(img))[0][idx]
    m={'probeAll':(guess==truth).all(1)}
    m.update({'probe_'+k:guess[:,j]==truth[:,j] for j,k in enumerate(LABELS)})
    m.update({k:v[idx] for k,v in texture(img).items()})
    if not reference:
        blocks=[]
        for ii in batches(np.arange(len(idx)),80):
            x=img[idx[ii]];y=original[ii]
            blocks.append(np.array([(x==y).mean((1,2)),rgb[x,y].mean((1,2)),
                                    edge_f1(x,y),ssim(x,y,luma)]))
        m.update(dict(zip(('agreement','rgbMAE','edgeF1','ssim16'),np.hstack(blocks))))
    return {name:{k:float(np.mean(v[ids])) for k,v in m.items()} for name,ids in corpus.subsets()},m

def render(name,corpus):
    folder=OUT/name
    frozen=not (folder/'prior.json').exists()
    model=Sampler(folder,folder,source=MODEL if frozen else None)
    mask=model.mask
    frames=np.empty((len(corpus.lines),128,192),'u1')
    z=np.empty((len(frames),32,48),'<u2')
    for i,line in enumerate(corpus.lines):
        # This is the actual unmodified native input. The reference loop is
        # run only to compare the trace and the shape of the returned glyphs.
        if i<12:
            z[i],frames[i]=model.test(line)
        else:
            z[i],frames[i]=model.test(line,steps=[8])
        if not (folder/'field-change.json').exists():
            text,tape=line.split('|')
            assert np.array_equal(corpus.field[i],model.select(text,model.alphabet.index(tape[0])))
    timing=model.font.times[8:108:9]+model.font.times[108:]
    assert len(timing)==len(frames)
    assert z.max()<mask
    if frozen:
        if name=='nearest':np.save(OUT/'original.noise.npy',z)
        else:assert np.array_equal(z,np.load(OUT/'original.noise.npy'))
    meta=model.meta
    native=dict(ttf=digest(model.font.path),bytes=meta['bytes'],symbols=mask,glyphs=meta['glyphs'],
        passes=meta['passes'],lookups=meta['lookups'],ttfGSUB=meta['GSUB'],ttfGPOS=meta['GPOS'],
        labelsSampled=len(np.unique(z)),msMedian=float(np.median(timing)),msP95=float(np.percentile(timing,95)),
        matchedTrace=int((len(frames)+8*12)*1536),matchedPixels=int((len(frames)+8*12)*128*192),
        frames=digest_bytes(frames.tobytes()),codes=digest_bytes(z.tobytes()),harfbuzz=hb.version_string())
    frames.tofile(folder/'free.u8')
    z.tofile(folder/'free.u16')
    return frames,native

def digest_bytes(x):return sha256(x).hexdigest()

def run(names):
    import json
    corpus=Captions()
    net=reload()
    truth=np.memmap(HR/'scenes.u8',mode='r',dtype='u1',shape=(11520,128,192))[corpus.test]
    control,_=score(truth,truth,net,corpus,True)
    put(OUT/'reference.json',dict(inputs=corpus.manifest,scores=control))
    print('Reference',control['all'],flush=True)
    for k in names:
        t=time.perf_counter()
        images,native=render(k,corpus)
        scores,v=score(images,truth,net,corpus)
        np.savez_compressed(OUT/k/'free-scores.npz',ids=corpus.test,**v)
        put(OUT/k/'free.json',dict(inputs=corpus.manifest,scores=scores,native=native))
        print(k,'s',round(time.perf_counter()-t,1),'ms',round(native['msMedian'],3),'distinct labels',native['labelsSampled'],
              {q:round(val,5) for q,val in scores['all'].items() if q in ('probeAll','isolated4','uniformSpecks','seamExcess','subpixel','rgbMAE','edgeF1','ssim16')},flush=True)
        gc.collect()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    run(p.parse_args().names)
