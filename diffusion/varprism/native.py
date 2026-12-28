"""Prove a common prompt-only token trajectory through the real TTFs."""
from prism import *
from project import signature
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'varphoto'))
os.environ['NEURON_STORE']=str(ROOT)
from numerical import Iris
from check import Font,decode,TTFont,hb

def capture(f,line,step):
    # Validate positions directly from HarfBuzz before interpreting any inks.
    buf=hb.Buffer();buf.add_str(line);buf.guess_segment_properties()
    f.hb.set_variations({'PLAY':step})
    start=time.perf_counter()
    hb.shape(f.hb,buf)
    ms=(time.perf_counter()-start)*1000
    ids=np.fromiter((x.codepoint for x in buf.glyph_infos),'i4')
    m=f.meta
    assert m['paired'] and len(ids)==3*H*W+1 and ids[-1]==m['end']
    run=ids[:-1].reshape(H,W,3)
    assert np.all(run[:,:,0]==np.array(m['xs'])[None,:])
    assert np.all(run[:,:,2]==np.array(m['ys'])[:,None])
    pos=np.array([(p.x_offset,p.y_offset,p.x_advance,p.y_advance)for p in buf.glyph_positions],'i4')
    assert np.array_equal(pos[-1],[0,0,f.W*f.scale,0])and not pos[:-1,2:].any()
    xy=pos[1:-1:3,:2].reshape(H,W,2)
    assert (xy[:,:,0]==np.arange(W)[None,:]*f.B*f.scale).all()
    assert (xy[:,:,1]==-np.arange(H)[:,None]*f.B*f.scale).all()
    z=run[:,:,1]-m['symbols'][0]
    assert z.min()>=0 and z.max()<=K
    return z,decode(z,f.book),ms,sha(ids),sha(pos)
def test(model,edition=None,extra=False):
    begin=time.monotonic()
    folder=BASE/model
    out=OUT/(edition or model)
    proof=out/('native-picks'if extra else'native')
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
    if extra:
        cases=read(folder/'picks.json')
    else:cases=[(prompt,(7+13*i)%32)for i,prompt in enumerate(iris.prior['prompts'])]
    rows=[];inputs=[];rgb=[]
    for i,(prompt,seed)in enumerate(cases):
        line=iris.text(prompt,seed)
        inputs.append(line);trajectory=[]
        for step,(z,indices)in enumerate(iris.sample(line)):
            if extra and i not in [0,1,2,3,4,12] and step not in [1,8,16]:continue
            snaps=[capture(f,line,step)for f in fonts]
            assert len({s[3]for s in snaps})==1 and len({s[4]for s in snaps})==1
            assert np.array_equal(indices,snaps[1][1]),(prompt,seed,step)
            for j,((state,pixels,ms,glyph,pos),table)in enumerate(zip(snaps,tables)):
                assert np.array_equal(z,state)and np.array_equal(pixels,decode(z,table)),(prompt,seed,step,j)
                times[j].append(ms)
            trajectory.append(dict(step=step,ids=glyph,pos=pos,tokens=sha(z),masked=int((z==K).sum()),
                pixels=[sha(a[1])for a in snaps],ms=[a[2]for a in snaps]))
        assert trajectory[-1]['step']==16 and trajectory[-1]['masked']==0
        if not extra:assert len(trajectory)==17 and trajectory[0]['masked']==N
        rgb.append(np.stack([iris.palette[a[1]].repeat(scale,0).repeat(scale,1)for a,scale in zip(snaps,[4,2,1])]))
        rows.append(dict(prompt=prompt,seed=seed,choices=iris.choices,tape=sha(line.encode()),chars=len(line),trajectory=trajectory,
            changedFromRepeat=int((rgb[-1][1]!=rgb[-1][2]).any(2).sum())))
        print(model,prompt,seed,'exact',len(trajectory),'stages',flush=True)
    proof.mkdir()
    notices(proof)
    np.stack(rgb).tofile(proof/'compare.rgb')
    (proof/'inputs.txt').write_bytes(('\n'.join(inputs)+'\n').encode())
    report=dict(model=model,hb=hb.version_string(),fonts=signatures,tables=tt,inputs=digest(proof/'inputs.txt'),rgb=digest(proof/'compare.rgb'),
        shapeOnlyMs=[dict(median=float(np.median(t)),p95=float(np.percentile(t,95)))for t in times],
        sharedStages=len(times[0]),nativeCalls=sum(len(t)for t in times),sharedTokenChecks=len(times[0])*W*H,
        totalPixelChecks=len(times[0])*N*(1+4+16),rows=rows,seconds=time.monotonic()-begin)
    put(proof/'report.json',report)
    print({k:v for k,v in report.items()if k not in ['tables','rows']},flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('model',nargs='+',type=label);p.add_argument('--edition',type=label)
    p.add_argument('--picks',action='store_true',help='Run additional checks for the current model picks.json')
    a=p.parse_args()
    assert not a.edition or len(a.model)==1
    for m in a.model:test(m,a.edition,a.picks)
