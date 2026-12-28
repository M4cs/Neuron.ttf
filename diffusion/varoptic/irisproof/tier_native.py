"""Single latent stream and three direct readouts. No changes to the frozen Lens export."""
from native import *
from check import Font,decode
from fontTools.ttLib import TTFont
import uharfbuzz as hb
from package import unchanged_copy
ART=PH/'tiers'
RUNS=ART/'checks'
SOURCE={96:PH/'lens96',192:PH/'lens',384:PH.parent/'macro'}
NAMES={w:f'Lens-{w}.ttf' for w in SOURCE}
LABELS={w:f'Lens{w}' for w in SOURCE}
SCRIPTS=['GSUB','GPOS','GDEF','cmap','fvar','CPAL']
get=lambda p:json.loads(p.read_bytes())
def cases():
    picks=get(PH/'lens'/'picks.json')
    return [(f'pick{i}',picks[i][0],picks[i][1]) for i in (0,3,6)]
def tables(file):
    with TTFont(file,lazy=True) as f:
        return {tag:sha256(f.getTableData(tag)).hexdigest() for tag in SCRIPTS}
def fingerprint():
    sources={}
    for w,d in SOURCE.items():
        m=get(d/'Latent.json')
        assert (m['width'],m['height'],m['block'],m['w'],m['h'],m['N'],m['T'],m['K'])==(w,2*w//3,w//96,96,64,6144,16,12288)
        ttf=d/'Latent.ttf'
        sources[str(w)]=dict(width=w,height=2*w//3,block=w//96,ttf=digest(ttf),file=NAMES[w],fontBytes=ttf.stat().st_size,
            tables=tables(ttf),meta=digest(d/'Latent.json'),decoder=digest(d/'decoder.u8'),
            credits=digest(d/'TF-FLOWERS-CREDITS.txt'),family=LABELS[w])
    for tag in SCRIPTS:
        assert len({s['tables'][tag] for s in sources.values()})==1,(tag,sources)
    assert len({s['credits'] for s in sources.values()})==1
    return sources
def solve():
    start=time.perf_counter()
    sources=fingerprint()
    sample=Iris('lens',trace=True)
    frames={}
    scene=[]
    lines=[]
    latent={}
    reference=sample.meta
    token_count=0
    for name,prompt,seed in cases():
        line=sample.text(prompt,seed)
        assert line==((PH/'lens'/'plain'/'inputs'/(name+'.txt')).read_bytes().decode('ascii'))
        lines.append(line)
        detail=dict(scene=name,caption=prompt,seed=seed,inputSHA256=sha256(line.encode()).hexdigest(),chars=len(line),latent=[],rgb={})
        for t,(grid,_) in enumerate(sample.sample(line)):
            # Verify internal state against the Lens trace font. All three full fonts share the same GSUB.
            buf=hb.Buffer();buf.add_str(line);buf.guess_segment_properties()
            sample.trace.set_variations({'PLAY':t})
            hb.shape(sample.trace,buf)
            ids=np.array([item.codepoint for item in buf.glyph_infos],np.int32)
            assert ids.shape==(sample.n+1,) and ids[-1]==sample.meta['end']
            assert np.array_equal(sample.symbols[grid.ravel()],ids[:-1]),(name,t,'latent trace')
            token_count+=grid.size
            latent[name,t]=grid
            detail['latent'].append(sha256(grid.astype('<u2')).hexdigest())
        assert len(set(detail['latent']))==17
        detail['choices']=sample.choices
        scene.append(detail)
    assert token_count==3*17*6144
    print('Lens trace matches CPU',token_count,'tokens. Shared table hashes verified.',flush=True)
    for w,d in SOURCE.items():
        font=sample.font if w==192 else Font(d/'Latent.ttf')
        m=font.meta
        for key in ('N','w','h','T','alphabet','prefix','symbols','palette','K'):
            assert m[key]==reference[key],(w,key)
        b=w//96
        external=np.fromfile(d/'decoder.u8',np.uint8).reshape(m['K'],b*b)
        book=np.vstack((external,np.full((1,b*b),len(m['palette'])-1,np.uint8)))
        assert np.array_equal(font.book,book),(w,'COLR is different from decoder')
        pal=np.array(m['palette'],np.uint8)
        for detail,line in zip(scene,lines):
            name=detail['scene']
            f=[]
            for t in range(17):
                intended=decode(latent[name,t],book)
                actual=font.test(line,intended,t)
                image=pal[actual]
                frames[w,name,t]=image
                f.append(sha256(image).hexdigest())
            assert len(set(f))==17
            detail['rgb'][str(w)]=f
        profile=sources[str(w)]
        profile.update(frames=51,matchedSites=51*w*(w*2//3),medianHarfBuzzMs=round(float(np.median(font.times)),3))
        print(w,'matched 51 native frames, median',profile['medianHarfBuzzMs'],'ms',flush=True)
    stamp=dict(model='lens',width=192,height=128,ttfBytes=sources['192']['fontBytes'],cases=scene,steps=16,
        noiseCharacters=2*sample.n+sample.meta['prefix'],input=sha256(('\n'.join(lines)+'\n').encode()).hexdigest(),
        tiers=sources,nativeFrames=len(frames),nativePixels=sum(item['matchedSites'] for item in sources.values()),
        traceTokens=token_count,trace=digest(PH/'lens'/'LatentTrace.ttf'),nativeSeconds=round(time.perf_counter()-start,3))
    assert (stamp['nativeFrames'],stamp['nativePixels'])==(153,6580224)
    save(RUNS/'native.json',stamp)
    return stamp,frames,lines
if __name__=='__main__': solve()

