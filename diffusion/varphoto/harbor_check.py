"""Offline local portal test, including exact input switches and visual readback."""
from harbor_page import *
from paircheck import launch,click,js
def verify(engine):
    out=d/'harbor-home'
    out.mkdir(exist_ok=True)
    note=read(d/'portal.json')
    assert note['html']==sha(portal.read_bytes())
    pairs=read(digits/'pairs.json')['cases']
    home=Path.home()/'glyphs/outputs/Neuron-Photography/harbor.html'
    assert home.resolve()==portal.resolve()
    runs=[];layouts=[]
    import tempfile,shutil
    isolated=tempfile.TemporaryDirectory(prefix='standalone test ',dir=out)
    single=Path(isolated.name)/'one character.html'
    shutil.copyfile(PH/'downloads/Harbor-One-Character.html',single)
    assert sha(single.read_bytes())==note['standalone']
    for name,src in [('home',home),('store',portal),('standalone',single)]:
        with launch(engine,out,src.as_uri()) as (browser,ver):
            b=browser
            assert b.js("document.scripts.length===0 && document.images.length===0 && matchMedia('(scripting: none)').matches")
            assert not js(b,"performance.getEntriesByType('resource').filter(a=>/^https?:/.test(a.name))")
            if name=='standalone':
                assert b.js("document.links.length===3 && Array.from(document.links).every(a=>a.download && a.href.startsWith('data:text/plain;'))")
                assert len(list(single.parent.iterdir()))==1
            else:assert len(js(b,"Array.from(document.links,a=>a.href)"))>=10
            for width in ((320,390,768,861,1024,1440) if name=='home' else (1440,)):
                b.view(width,1800);time.sleep(.2)
                layout=js(b,"[innerWidth,document.documentElement.scrollWidth,document.documentElement.clientWidth,Array.from(document.querySelectorAll('pre')).filter(e=>e.offsetHeight).length]")
                assert layout[0]==width and layout[1]<=layout[2] and layout[3]==1,layout
                if name!='store':
                    layouts.append(layout)
                    if width in (390,861,1440):b.capture().save(out/f'{engine}-{width}.png' if name=='home' else out/f'{engine}-{name}-{width}.png')
            if name=='store':continue
            for width in (1440,390):
                b.view(width,1800);time.sleep(.16)
                for i,r in enumerate(pairs):
                    click(b,f'label[for="view{i}"]',.07)
                    for kind in ('base','edit'):
                        if kind=='edit':click(b,f'label[for="flip{i}"]',.08)
                        value=line(r,kind)
                        info=js(b,"Array.from(document.querySelectorAll('pre')).filter(e=>e.offsetHeight).map(e=>{let t=e.parentNode.getBoundingClientRect();return [e.textContent,getComputedStyle(e).fontFamily,t.x,t.y,t.width,t.height]})")
                        assert len(info)==1 and info[0][0]==value and info[0][1]=='Harbor'
                        x,y,w,h=info[0][2:]
                        rx=(x+(np.arange(192)+.5)*w/192).astype(int)
                        ry=(y+(np.arange(128)+.5)*h/128).astype(int)
                        def reference(which):
                            p=r[which]['rgb']['192'];raw=(digits/p['file']).read_bytes()
                            assert sha(raw)==p['sha256']
                            return np.frombuffer(raw,'u1').reshape(128,192,3)
                        wanted=reference(kind)
                        other=reference('edit' if kind=='base' else 'base')
                        for retry in range(4):
                            rgb=np.asarray(b.capture().convert('RGB'))
                            samples=rgb[ry[:,None],rx].astype('f')
                            a=float(abs(samples-wanted).mean());c=float(abs(samples-other).mean())
                            if a<12 and a<.5*c:break
                            time.sleep(.4)
                        assert a<12 and a<.5*c,(kind,i,width,a,c,x,y,w,h)
                        click(b,'label[for="raw"]',.07)
                        assert b.js("Array.from(document.querySelectorAll('pre')).find(e=>e.offsetHeight).textContent")==value
                        assert b.js("getComputedStyle(Array.from(document.querySelectorAll('pre')).find(e=>e.offsetHeight)).fontFamily")!='Harbor'
                        click(b,'label[for="raw"]',.07)
                        runs.append(dict(source=name,width=width,index=i,kind=kind,meanAbs=a,alternative=c,retry=retry))
                    click(b,f'label[for="flip{i}"]',.04)
                print(engine,width,'passed',len(runs),flush=True)
    isolated.cleanup()
    put(out/(engine+'.json'),dict(browser=ver,scriptFree=True,trials=runs,inputs=note,layouts=layouts,meanWorst=max(t['meanAbs'] for t in runs)))
if __name__=='__main__':verify(sys.argv[1])
