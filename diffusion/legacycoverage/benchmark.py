"""Single-thread latency. PLAY 0/8/16 and an explicit two-cycle control."""
from cycle import *
import psutil,subprocess,gc
def report(v):
    return {label:round(float(fn(v)),3) for label,fn in [('median',np.median),('p95',lambda a:np.percentile(a,95)),('min',np.min),('max',np.max)]}
def run(tier):
    proc=psutil.Process();rss=lambda:int(proc.memory_info().rss)
    root=release(tier);info=read(root/'spec.json')
    dest=target(tier);dest.mkdir(exist_ok=True,parents=True)
    n=info['w']*info['h'];tape=(root/'noise.txt').read_text().strip()
    cases=[(p,SEEDS[j%10]) for j,p in enumerate(PROMPTS) if j%8 in (0,2,5)]
    assert len(cases)==24
    def shape(font,text,step):
        font.set_variations({'PLAY':step} if step<32 else {})
        b=text_buffer(text)
        start=time.perf_counter();hb.shape(font,b)
        duration=(time.perf_counter()-start)*1000
        assert len(b)==8*n+2
        return duration,b
    baseline=rss()
    start=time.perf_counter();f=font(root/'Neuron.ttf');load=(time.perf_counter()-start)*1000
    test=index(cases[0][0]['prompt'],cases[0][1])+'|'+tape
    cold,b=shape(f,test,16);warm=rss()
    raw=[dict(axis=a.tag,low=a.min_value,default=a.default_value,maximum=a.max_value) for a in f.face.axis_infos]
    assert raw[0]['maximum']==17
    # Memory figures above include only loading and shaping the actual font.
    f32,info32=cyclic(f.face)
    times={k:[] for k in [0,8,16,32]}
    for stage in times:shape(f if stage<32 else f32,test,stage)
    inputs=[]
    for j,(p,seed) in enumerate(cases):
        text=index(p['prompt'],seed)+'|'+tape
        row=dict(id=p['id'],seed=seed,inputSha256=digest(text.encode()),time={},order=[])
        order=list(times);order=order[j%4:]+order[:j%4]
        for stage in order:
            ms,b=shape(f if stage<32 else f32,text,stage)
            row['time'][stage]=round(ms,5);row['order'].append(stage)
            times[stage].append(ms)
        inputs.append(row)
        if (j+1)%8==0:print('timed',tier,j+1,flush=True)
    results={k:report(v) for k,v in times.items()}
    m=Release(tier);r=load_ref(tier)
    for i in (0,5,11,17,23):
        p,seed=cases[i]
        phrase=index(p['prompt'],seed);trace=m.projection(m.parse(phrase))
        for stage in times:
            _,buf=shape(f if stage<32 else f32,phrase+'|'+tape,stage)
            m.verify_geometry(buf)
            actual=np.fromiter((g.codepoint for g in buf.glyph_infos),np.int32)[1:-1].reshape(n,8)
            expected=expected32(m,r,trace) if stage==32 else expect(m,r,trace,stage)[0]
            assert np.array_equal(actual,expected),(tier,i,stage,np.sum(actual!=expected,axis=0))
    result=dict(tier=tier,source=sha(root/'Neuron.ttf'),suite=sha(SUITE),harfbuzz=hb.version_string(),
        ms=results,rawAxis=raw,control=info32,loadMs=round(load,3),cold16Ms=round(cold,3),
        rssBaseline=baseline,rssAfterFirst=warm,rssDelta=warm-baseline,nPerStage=len(inputs),
        parityPerStage=5,inputs=inputs)
    save(dest/'benchmark.json',result)
    print(tier,results,'rss',warm-baseline,flush=True)
if __name__=='__main__':
    if len(sys.argv)>1:run(sys.argv[1])
    else:
        for name in TIER:
            subprocess.run([sys.executable,'-B',str(ROOT/'benchmark.py'),name],check=True,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
