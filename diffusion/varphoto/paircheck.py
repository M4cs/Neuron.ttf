"""Native two-font comparison, disabling page scripts at browser launch."""
from compare_fonts import *
import sys,base64,io
sys.path.insert(0,str(ROOT.parent/'varoptic/vistaproof'))
from verify import launch,click
def js(d,v):return json.loads(d.js('JSON.stringify('+v+')'))
def run(engine,trial):
    out=folder/'browser';out.mkdir(exist_ok=True)
    path=PH/'compare.html'
    record=read(folder/'pair-proof.json')
    assert sha(path.read_bytes())==record['sha']
    sets=[snapshot(k) for k in models]
    model=[Iris('lumen/'+k,False) for k in models]
    results=[];layouts=[]
    with launch(engine,out,path.as_uri()) as (d,version):
        assert d.js("document.scripts.length===0 && document.images.length===0 && matchMedia('(scripting: none)').matches")
        assert not js(d,"performance.getEntriesByType('resource').filter(a=>/^https?:/.test(a.name))")
        for w in (320,390,768,1024,1440):
            d.view(w,1480);time.sleep(.16)
            q=js(d,"[innerWidth,document.documentElement.scrollWidth,Array.from(document.querySelectorAll('.set')).filter(t=>t.offsetHeight>0).length]")
            assert q[0]==w and 0<q[1]<=w and q[2]==1 and d.js('document.documentElement.scrollWidth<=document.documentElement.clientWidth'),q
            layouts.append(q)
            if w in [1440,390]:
                d.capture().save(out/(engine+'-'+str(w)+'.png'))
        def locate():
            return js(d,"Array.from(document.querySelectorAll('pre')).filter(t=>t.offsetHeight>0).map(t=>{let b=t.parentNode.getBoundingClientRect(); return [b.x,b.y,b.width,b.height,getComputedStyle(t).fontFamily,getComputedStyle(t).fontVariationSettings]})")
        def texts():return js(d,"Array.from(document.querySelectorAll('pre')).filter(t=>t.offsetHeight>0).map(t=>t.textContent)")
        def cap():
            if not hasattr(d,'cdp'):return np.asarray(d.capture().convert('RGB'))
            a=d.cdp.send('Page.captureScreenshot',dict(format='png',optimizeForSpeed=True))
            return np.asarray(Image.open(io.BytesIO(base64.b64decode(a['data']))).convert('RGB'))
        work=[(0,13),(1,18),(1,1),(0,0)]
        if trial=='all':work=[(i,n) for i in range(2) for n in range(32)]
        for w in (1440,422):
            d.view(w,1480);time.sleep(.18)
            gutter=d.js("innerWidth-document.documentElement.clientWidth")
            if w==422 and gutter:
                d.view(w+gutter,1480);time.sleep(.18)
                assert d.js("document.documentElement.clientWidth")==422
            for i,n in (work if w>500 else [(0,13),(1,18),(0,0),(1,31)]):
                if not d.js(f"document.querySelector('#pet{i}').checked"):
                    click(d,f'label[for="pet{i}"]',.03)
                click(d,f'label[for="start{n}"]',.1)
                batch=[model[j].text(prompts[i],n+64*s) for j in (0,1) for s in (0,1)]
                assert texts()==batch,(w,i,n)
                assert all(sets[j][1][prompts[i],n+64*s]['text']==sha(batch[2*j+s].encode()) for j in (0,1) for s in (0,1))
                if n in (13,18):
                    click(d,'label[for="raw"]')
                    assert texts()==batch and all('Solis' not in t[4] and 'Harbor' not in t[4] for t in locate())
                    click(d,'label[for="raw"]',.1)
                    assert texts()==batch
                for t in (levels if n in (13,18) else [16]):
                    if not d.js(f"document.querySelector('#play{t}').checked"):
                        click(d,f'label[for="play{t}"]',.10)
                    def reference(j,s):
                        line=batch[j*2+s];x=model[j]
                        if t==16:return sets[j][2][1-i,n,s*2]
                        return x.palette[list(x.sample(line))[t][1]]
                    referencePixels=[reference(j,s) for j in (0,1) for s in (0,1)]
                    boxes=locate()
                    assert len(boxes)==4
                    for attempt in range(4):
                        mismatches=[];count=0
                        frame=cap()
                        for j,(x,y,W,H,font,setting) in enumerate(boxes):
                            assert font.lower()==models[j//2] and 'PLAY' in setting and str(t) in setting,(font,setting)
                            k=round(W/192)
                            assert k in (1,3) and abs(W-192*k)<.01 and abs(H-128*k)<.01,(w,W,H)
                            # Inspect native pixel centers except rounded corners.
                            y0,x0=round(y)+k//2,round(x)+k//2
                            actual=frame[y0:y0+k*128:k,x0:x0+k*192:k]
                            mask=np.ones((128,192),dtype=bool)
                            pad=10//k+1
                            mask[:pad,:pad]=mask[:pad,-pad:]=mask[-pad:,:pad]=mask[-pad:,-pad:]=False
                            mismatches.append(int((actual[mask]!=referencePixels[j][mask]).any(-1).sum()))
                            count+=int(mask.sum())
                        if not sum(mismatches):break
                        time.sleep(.45)
                    assert not sum(mismatches),(engine,w,i,n,t,mismatches,boxes)
                    results.append(dict(w=w,prompt=prompts[i],seed=n,step=t,retries=attempt,pixels=count))
                if n%8==7:print(engine,w,prompts[i],n,'complete',flush=True)
            print(engine,w,'shapes',4*len(results),flush=True)
        links=js(d,"Array.from(document.links,l=>l.getAttribute('href'))")
        absent=[p for p in links if not (PH/p).is_file()]
        if trial=='all':assert not absent,absent
    put(out/(engine+'-'+trial+'.json'),dict(input=record,test=trial,browser=version,offline=True,scripts=False,
        layouts=layouts,runs=results,shapes=4*len(results),pixels=sum(q['pixels'] for q in results),missing=absent))
if __name__=='__main__':run(*sys.argv[1:])
