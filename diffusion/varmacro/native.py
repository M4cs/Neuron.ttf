"""Prove a common prompt-only token trajectory through the real TTFs."""
from local import *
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
def test():
    begin=time.monotonic()
    assert filehash(BASE/'Latent.ttf')==TTF
    lock=read(OUT/'locked.json')
    assert lock['codec']==filehash(OUT/'codec.json') and lock['projection']==filehash(OUT/'decoder.u8')
    ttf={}
    with TTFont(BASE/'Latent.ttf',lazy=True)as a,TTFont(OUT/'Latent.ttf',lazy=True)as b:
        for tag in ('GSUB','GPOS','GDEF','fvar','cmap','CPAL'):
            x=a.getTableData(tag);y=b.getTableData(tag)
            assert x==y,tag
            ttf[tag]=dict(sha=sha(x),size=len(x))
        assert a['COLR'].version==b['COLR'].version==0
        layers=sum(len(x)for x in b['COLR'].ColorLayers.values())
        assert layers==lock['layers']<=65535
    model=Iris('lens',False);macro=Font(OUT/'Latent.ttf')
    assert model.font.meta['palette']==macro.meta['palette'] and len(model.palette)==256
    table=np.fromfile(OUT/'decoder.u8','u1').reshape(K,16)
    table=np.vstack([table,np.full((1,16),255,'u1')])
    assert np.array_equal(macro.book,table)
    assert (macro.W,macro.H,model.font.W,model.font.H)==(384,256,192,128)
    assert model.steps==16 and model.mask==K
    assert macro.meta['symbols']==model.font.meta['symbols']
    seeds=[21,7,5,1,16]
    cases=list(zip(model.prior['prompts'],seeds))+[
        ('a sunflower in the garden',9),('a white daisy',3),('a dandelion against the sky',27),
        ('a red rose',0),('a pink tulip',2)]
    rows=[];proof=[];texts=[];times=[[],[]]
    for i,(prompt,seed)in enumerate(cases):
        line=model.text(prompt,seed);texts.append(line)
        steps=[]
        for step,(z,indices) in enumerate(model.sample(line)):
            low,actual,t0,ids0,pos0=capture(model.font,line,step)
            high,pixels,t1,ids1,pos1=capture(macro,line,step)
            assert ids0==ids1 and pos0==pos1
            assert np.array_equal(z,low) and np.array_equal(z,high)
            assert np.array_equal(actual,indices)and np.array_equal(pixels,decode(z,table))
            times[0].append(t0);times[1].append(t1)
            steps.append(dict(step=step,ids=ids0,pos=pos0,tokens=sha(z),masked=int((z==K).sum()),
                  lens=sha(actual),macro=sha(pixels),ms=[t0,t1]))
        assert len(steps)==17 and steps[0]['masked']==H*W and steps[-1]['masked']==0
        assert np.array_equal(model.font.shape(line,16),actual)and np.array_equal(macro.shape(line,16),pixels)
        a=model.palette[actual]
        naive=a.repeat(2,0).repeat(2,1)
        cubic=np.asarray(Image.fromarray(a).resize((384,256),Image.Resampling.BICUBIC))
        m=model.palette[pixels]
        proof.append(np.stack([naive,cubic,m]))
        rows.append(dict(prompt=prompt,seed=seed,choices=model.choices,tape=sha(line.encode()),chars=len(line),trajectory=steps,
                    pixelsChangedFromRepeat=int((naive!=m).any(-1).sum())))
        print(prompt,seed,'all steps exact',round(t1,1),'ms',flush=True)
    np.stack(proof).tofile(OUT/'native.rgb')
    (OUT/'inputs.txt').write_bytes(('\n'.join(texts)+'\n').encode())
    size=(OUT/'Latent.ttf').stat().st_size
    report=dict(hb=hb.version_string(),original=TTF,font=filehash(OUT/'Latent.ttf'),fontBytes=size,
          extraBytes=size-(BASE/'Latent.ttf').stat().st_size,unchangedTables=ttf,decoder=lock['projection'],
          glyphs=macro.meta['glyphs'],layers=layers,inputs=filehash(OUT/'inputs.txt'),rgb=filehash(OUT/'native.rgb'),
          shapeOnlyMs=dict(zip(['lens','macro'],[dict(median=float(np.median(tt)),p95=float(np.percentile(tt,95)))for tt in times])),
          steps=len(times[0]),tokens=len(times[0])*W*H,pixels=len(times[0])*384*256,elapsed=time.monotonic()-begin,rows=rows)
    put(OUT/'native.json',report)
    print({k:v for k,v in report.items()if k!='rows'},flush=True)
if __name__=='__main__':test()
