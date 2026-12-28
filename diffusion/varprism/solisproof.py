"""Validate Solis matching captions, colors, identical tables and playback states."""
from solis import *
from native import Iris,Font,TTFont,capture,hb,decode

def test():
    checks()
    model='solis'
    begin=time.monotonic()
    folder=BASE/model
    out=LAB
    proof=out/'native-picks'
    assert not proof.exists(),proof
    iris=Iris('lumen/'+model,False)
    assert iris.steps==16 and iris.mask==K and len(iris.palette)==ALPHA+1
    sources=[out/'small',folder,out/'large']
    fonts=[Font(sources[0]/'Latent.ttf'),iris.font,Font(sources[2]/'Latent.ttf')]
    tt=signature(folder/'Latent.ttf')
    assert all(tt.values())
    signatures=[];tables=[];times=[[],[],[]]
    for f,d,b in zip(fonts,sources,[1,2,4]):
        p=d/'Latent.ttf'
        assert all(digest(d/k)==digest(SRC/k)for k in CREDITS)
        assert signature(p)==tt and (f.W,f.H)==(W*b,H*b)
        assert f.meta['palette']==iris.meta['palette'] and f.meta['symbols']==iris.meta['symbols']
        spec=read(d/'codec.json')
        table=np.fromfile(d/'decoder.u16','<u2').reshape(K,b*b)
        assert sha(table)==spec['projection']
        table=np.vstack([table,np.full((1,b*b),ALPHA,'<u2')])
        assert np.array_equal(f.book,table)
        assert f.book.dtype==np.uint16
        with TTFont(p,lazy=True)as tf:
            assert tf['COLR'].version==0 and tf['maxp'].numGlyphs==f.meta['glyphs']
            layers=sum(len(x)for x in tf['COLR'].ColorLayers.values())
            assert layers<=65535
            assert len(tf['CPAL'].palettes[0])==4096
        if b!=2:assert read(TRAIN/d.name/'locked.json')['layers']==layers
        tables.append(table)
        signatures.append(dict(font=digest(p),bytes=p.stat().st_size,width=f.W,height=f.H,layers=layers,glyphs=f.meta['glyphs'],colors=4096,projection=spec['projection']))
    print(model,'all tables and glyph rectangles checked',flush=True)
    cards=read(folder/'cards.json')
    cases=[(c['prompt'],c['seed'])for c in cards]
    assert len(cases)==19 and cases[:6]==[('a dog',13),('a snowy mountain',2),('a cat',18),('a waterfall',2),('a red panda in a forest',3),('an airplane',1)]
    rows=[];inputs=[];rgb=[]
    for i,(prompt,seed)in enumerate(cases):
        line=iris.text(prompt,seed)
        inputs.append(line);trajectory=[]
        for step,(z,indices)in enumerate(iris.sample(line)):
            if i>=6 and step not in [1,8,16]:continue
            snaps=[capture(f,line,step)for f in fonts]
            assert len({s[3]for s in snaps})==1 and len({s[4]for s in snaps})==1
            assert np.array_equal(indices,snaps[1][1]),(prompt,seed,step)
            for j,((state,pixels,ms,glyph,pos),table)in enumerate(zip(snaps,tables)):
                assert np.array_equal(z,state)and np.array_equal(pixels,decode(z,table)),(prompt,seed,step,j)
                times[j].append(ms)
            trajectory.append(dict(step=step,ids=glyph,pos=pos,tokens=sha(z),masked=int((z==K).sum()),
                pixels=[sha(a[1])for a in snaps],ms=[a[2]for a in snaps]))
        assert trajectory[-1]['step']==16 and trajectory[-1]['masked']==0
        if i<6:assert len(trajectory)==17 and trajectory[0]['masked']==N
        rgb.append(np.stack([iris.palette[a[1]].repeat(scale,0).repeat(scale,1)for a,scale in zip(snaps,[4,2,1])]))
        rows.append(dict(prompt=prompt,seed=seed,choices=iris.choices,tape=sha(line.encode()),chars=len(line),trajectory=trajectory,
            changedFromRepeat=int((rgb[-1][1]!=rgb[-1][2]).any(2).sum())))
        print(model,prompt,seed,'exact',len(trajectory),'stages',flush=True)
    proof.mkdir()
    notices(proof,SRC)
    np.stack(rgb).tofile(proof/'compare.rgb')
    (proof/'inputs.txt').write_bytes(('\n'.join(inputs)+'\n').encode())
    report=dict(model=model,cards=digest(folder/'cards.json'),credits={k:digest(proof/k)for k in CREDITS},hb=hb.version_string(),fonts=signatures,tables=tt,inputs=digest(proof/'inputs.txt'),rgb=digest(proof/'compare.rgb'),
        shapeOnlyMs=[dict(median=float(np.median(t)),p95=float(np.percentile(t,95)))for t in times],
        sharedStages=len(times[0]),nativeCalls=sum(len(t)for t in times),sharedTokenChecks=len(times[0])*W*H,
        totalPixelChecks=len(times[0])*N*(1+4+16),rows=rows,seconds=time.monotonic()-begin)
    put(proof/'report.json',report)
    print({k:v for k,v in report.items()if k not in ['tables','rows']},flush=True)

if __name__=='__main__':test()
