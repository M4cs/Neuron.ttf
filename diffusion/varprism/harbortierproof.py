"""Check each of 21 inputs at every native PLAY step in all three Harbor tiers."""
from harbortiers import *
from native import Iris,Font,TTFont,capture,hb,decode
PROOF=LAB/'native-picks'
EXTRA=[['a dog',77],['a cat',82]]

def load(iris):
    assert iris.steps==16 and iris.mask==K and len(iris.palette)==ALPHA+1
    tableSig=signature(SRC/'Latent.ttf')
    fonts=[];meta=[];decoders=[]
    for b,d in [(1,LAB/'small'),(2,SRC),(4,LAB/'large')]:
        p=d/'Latent.ttf';f=iris.font if b==2 else Font(p)
        assert signature(p)==tableSig and all(digest(SRC/k)==digest(d/k)for k in CREDITS)
        assert (f.W,f.H,f.B)==(W*b,H*b,b)
        assert f.meta['palette']==iris.meta['palette']and f.meta['symbols']==iris.meta['symbols']
        table=np.fromfile(d/'decoder.u16','<u2').reshape(K,b*b)
        projection=sha(table)
        assert projection==read(d/'codec.json')['projection']==(BOOK if b==2 else DECODE[d.name])
        table=np.vstack([table,np.full((1,b*b),ALPHA,'<u2')])
        assert f.book.dtype==np.uint16 and np.array_equal(f.book,table)
        with TTFont(p,lazy=True)as tt:
            layers=sum(map(len,tt['COLR'].ColorLayers.values()))
            assert tt['COLR'].version==0 and layers<=65535 and len(tt['CPAL'].palettes[0])==4096
            assert tt['maxp'].numGlyphs==f.meta['glyphs']
            if b!=2:assert layers==read(TRAIN/d.name/'locked.json')['layers']
        fonts.append(f);decoders.append(table)
        meta.append(dict(width=f.W,height=f.H,font=digest(p),glyphs=f.meta['glyphs'],layers=layers,
                         projection=projection,bytes=p.stat().st_size,colors=4096))
    return fonts,decoders,meta,tableSig

def run():
    assert not PROOF.exists()
    start=time.monotonic()
    picks=checks()
    iris=Iris('lumen/harbor',False)
    fonts,tables,meta,tt=load(iris)
    rows=[];inputs=[];rgb=[];last=[];times=[[],[],[]]
    for prompt,seed in picks+EXTRA:
        line=iris.text(prompt,seed)
        inputs.append(line);trajectory=[]
        for step,(z,indices)in enumerate(iris.sample(line)):
            snaps=[capture(f,line,step)for f in fonts]
            assert len({v[3:]for v in snaps})==1 and np.array_equal(indices,snaps[1][1])
            for j,(state,pixels,ms,glyph,pos)in enumerate(snaps):
                assert np.array_equal(z,state) and np.array_equal(decode(z,tables[j]),pixels),(prompt,seed,step,j)
                times[j].append(ms)
            trajectory.append(dict(step=step,ids=glyph,pos=pos,tokens=sha(z),masked=int((z==K).sum()),
                                   pixels=[sha(v[1])for v in snaps],ms=[v[2]for v in snaps]))
        assert len(trajectory)==17 and trajectory[0]['masked']==N and trajectory[-1]['masked']==0
        last.append(z.copy())
        rgb.append(np.stack([iris.palette[v[1]].repeat(scale,0).repeat(scale,1)for v,scale in zip(snaps,[4,2,1])]))
        rows.append(dict(prompt=prompt,seed=seed,choices=iris.choices,tape=sha(line.encode()),chars=len(line),
                         trajectory=trajectory,changedFromRepeat=int((rgb[-1][1]!=rgb[-1][2]).any(2).sum())))
        print(prompt,seed,'17 exact',iris.choices['states'],flush=True)
    pairs=[]
    for j,k in [(0,19),(2,20)]:
        a,b=rows[j],rows[k];u,v=a['choices'],b['choices']
        assert a['prompt']==b['prompt'] and b['seed']==a['seed']+64 and u['style']==v['style']
        assert all(i!=j for i,j in zip(u['states'],v['states']))
        pairs.append(dict(prompt=a['prompt'],seeds=[a['seed'],b['seed']],style=u['style'],states=[u['states'],v['states']],
            changedTokens=int((last[j]!=last[k]).sum()),changedPixels=[int(x.any(2).sum())//(sc*sc)for x,sc in zip(rgb[j]!=rgb[k],[4,2,1])]))
    PROOF.mkdir();notices(PROOF,SRC)
    np.stack(rgb).tofile(PROOF/'compare.rgb')
    (PROOF/'inputs.txt').write_bytes(('\n'.join(inputs)+'\n').encode())
    report=dict(model='harbor',picks=digest(SRC/'picks.json'),credits={k:digest(PROOF/k)for k in CREDITS},hb=hb.version_string(),
        fonts=meta,tables=tt,inputs=digest(PROOF/'inputs.txt'),rgb=digest(PROOF/'compare.rgb'),pairs=pairs,rows=rows,
        shapeOnlyMs=[dict(median=float(np.median(t)),p95=float(np.percentile(t,95)))for t in times],
        sharedStages=len(times[0]),nativeCalls=sum(map(len,times)),sharedTokenChecks=len(times[0])*N,
        totalPixelChecks=len(times[0])*N*21,seconds=time.monotonic()-start)
    put(PROOF/'report.json',report)
    print({k:v for k,v in report.items()if k not in ['tables','rows']},flush=True)

if __name__=='__main__':run()
