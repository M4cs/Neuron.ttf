"""Detached, offline Harbor ZIP QA. No home page or resolution variants.

With the same local setup as README.md, run in this directory:
    python -B vista.py harbor
    python -B packageproof.py harbor
    python -B verify.py harbor --mode full
    python -B audit.py harbor --mode full
    python -B editor.py harbor
    python -B harbor.py

The last command checks or writes a new archive. The four-line probe for
alternate inputs is created in a temporary extracted copy and excluded from
the archive. Its CSS-only measurements use exact integer scaling. Screens in
the interactive editor can be fractionally sized, so those measurements also
compare against the other seed at the same displayed size.
"""
import os,time,json,tempfile
from pathlib import Path
from html import escape
os.environ['NEURON_KIT']='harbor'
from privatekit import (D,P,CHECKS,STEM,ZIP,RECEIPT,memberhashes,archive,verify_zip,sources,
                        get,save,digest,np,Image,sha256,KEY,HARBOR)
from vista import Iris,hb
from kit_check import (interactive,launch,click,framebox,capture,visit,wait,offline,oneframe,read,
                       block_external,open_link)
assert HARBOR and KEY=='harbor'
FONT='674a652ccf9e766bdfe66b0328d7ed2bf2133d007e337fc07d35c92da6fb78b6'
NOTICES='005fbc9b94b59091de91c6395062d0d69cb87540d6aa3b13a0a909ef5ad58baa'
PAIRS=(('dog',13,77,'p7'),('cat',18,82,'p6'))
def pet_controls(items,m,lines,images):
    model=Iris('lumen/harbor',True)
    tests={};results={}
    for subject,first,other,id_ in PAIRS:
        prompt='a '+subject
        j=next(j for j,c in enumerate(m['cases']) if c['id']==id_)
        assert [prompt,first]==get(D/'picks.json')[j]
        pair=[];controls=[]
        for seed in (first,other):
            line=model.text(prompt,seed)
            hashes=[]
            for step,(grid,ref) in enumerate(model.sample(line)):
                b=hb.Buffer();b.add_str(line);b.guess_segment_properties()
                model.trace.set_variations({'PLAY':step});hb.shape(model.trace,b)
                codes=np.array([c.codepoint for c in b.glyph_infos],np.int32)
                assert codes[-1]==model.meta['end'] and np.array_equal(codes[:-1],model.symbols[grid.ravel()])
                pic=model.font.shape(line,step)
                assert np.array_equal(pic,ref)
                rgb=model.palette[pic]
                hashes.append(sha256(rgb).hexdigest())
                if seed==first:
                    assert line==lines[j] and np.array_equal(images[j,step],rgb)
            target='plain/inputs/'+id_+'.txt' if seed==first else f'compare/{subject}-{seed}.txt'
            if seed==other:
                path=CHECKS/(subject+'-'+str(seed)+'.txt')
                path.write_bytes(line.encode('ascii'))
                items[target]=path
            assert items[target].read_bytes()==line.encode('ascii')
            pair.append((line,rgb))
            controls.append(dict(prompt=prompt,seed=seed,textHash=sha256(line.encode()).hexdigest(),
                                 rgbSHA256=hashes,choices=model.choices,path=target))
        u,v=(t['choices'] for t in controls)
        assert u['label']==v['label'] and u['style']==v['style'] and u['background']==v['background']
        assert len(u['states'])==6 and all(x!=y for x,y in zip(u['states'],v['states'],strict=True))
        assert pair[0][0].split('|')[1][0]==pair[1][0].split('|')[1][0]
        changed=int(np.count_nonzero(np.any(pair[0][1]!=pair[1][1],axis=2)))
        assert changed>0
        tests[subject]=pair
        results[subject]=dict(controls=controls,changedPixels=changed,matchedStyle=True,distinctRegions=6)
        print(subject,first,other,'style',u['style'],'changed pixels',changed,flush=True)
    return results,tests
def package():
    items,m,lines,images=sources()
    assert digest(D/'Latent.ttf')==m['inputs']['Latent.ttf']==FONT
    assert digest(P/'COMMONS-CREDITS.txt')==NOTICES
    assert len(get(D/'picks.json'))==19 and get(D/'picks.json')==get(D/'demo.json')['spec']['examples']
    assert 'two learned pet looks' in (P/'index.html').read_text(encoding='utf-8')
    controls,tests=pet_controls(items,m,lines,images)
    result=archive(items)
    assert result['entries']==30 and result['checksums']==29
    record=dict(zip=result,members=memberhashes(items),controls=controls)
    save(RECEIPT,record)
    print('Package ready',result,flush=True)
    return record,tests,m,lines,images

def specimen(folder,cases):
    # Test-only CSS specimen. Links to the single extracted TTF. Kept outside the ZIP.
    html="""<!doctype html><html lang="en"><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none';font-src 'self' file:;style-src 'unsafe-inline';script-src 'none'">
<style>@font-face{font-family:Harbor;src:url("./plain/Harbor.ttf") format("truetype")}
html,body{margin:0;padding:0;width:768px;display:grid;grid-template-columns:384px 384px}
pre{font:256px/1 Harbor;display:block;margin:0;padding:0;width:384px;height:256px;overflow:hidden;
font-variant-ligatures:normal;font-feature-settings:"rlig" 1,"kern" 1;font-variation-settings:"PLAY" 16;
letter-spacing:0;word-spacing:0;font-synthesis:none;white-space:pre}</style><body>"""
    for line,rgb in cases:html+='<pre dir="ltr">'+escape(line)+'</pre>'
    out=folder/'pair-check.html'
    with out.open('xb') as f:f.write((html+'</body></html>').encode('utf-8'))
    return out
def plain(engine,folder,fixture,cases,m,lines,images):
    from live import status
    with launch(engine,CHECKS,(folder/'plain/index.html').as_uri()) as (d,version):
        if engine=='chrome':block_external(d)
        offline(d)
        assert read(d,'[...document.querySelectorAll("pre")].map(t=>t.textContent)')==lines
        frames=0
        for j,c in enumerate(m['cases']):
            name=c['id']
            click(d,'#pick-'+name,.085)
            node=d.node('#'+name+' pre')
            for step in ((0,8,16) if name in ('p7','p6') else (16,)):
                click(d,'#step-'+str(step))
                s=status(d)
                assert s['name']==name and int(s['step'])==step and s['visible']==1
                oneframe(d,images[j,step]);frames+=1
            click(d,'#raw')
            assert status(d)['mode'] and d.node('#'+name+' pre')==node
            click(d,'#raw')
            assert not status(d)['mode'] and d.node('#'+name+' pre')==node
        print(engine,'detached proof',frames,'exact frames',flush=True)
        visit(d,fixture)
        offline(d)
        assert d.js("matchMedia('(scripting:none)').matches&&document.scripts.length===0")
        assert read(d,'Array.from(document.querySelectorAll("pre"),p=>p.textContent)')==[r[0] for r in cases]
        assert d.js("[...document.fonts].every(f=>f.status==='loaded')")
        for i,(line,rgb) in enumerate(cases):
            box=dict(x=384*(i%2),y=256*(i//2),width=384,height=256)
            expected=rgb.repeat(2,0).repeat(2,1)
            wait(lambda:np.array_equal(capture(d,box),expected),4)
        Image.fromarray(capture(d,dict(x=0,y=0,width=768,height=512))).save(CHECKS/(engine+'-comparison.png'))
        print(engine,'exact original and alternate pet pixels, CSS only',flush=True)
        return dict(version=version,frames=frames,subjects=19,scriptFree=True,scriptFreePetFrames=4,
                    pixels=frames*768*512+4*384*256,mismatch=0)
def scroll(d,selector):
    d.js('document.querySelector('+json.dumps(selector)+').scrollIntoView({block:"center",behavior:"instant"})')
    time.sleep(.08)
def press(d,selector):
    scroll(d,selector)
    click(d,selector,.12)
def replay(d):
    scroll(d,'#replay')
    click(d,'#replay',.03)
    seen=[]
    deadline=time.monotonic()+18
    while time.monotonic()<deadline:
        s=int(d.js("document.getElementById('stage').value"))
        if not seen or seen[-1]!=s:seen.append(s)
        if s==16 and len(seen)>1:break
        time.sleep(.045)
    assert seen[0]==0 and seen[-1]==16 and sorted(set(seen))==seen and len(seen)>=14,seen
    return seen
def comparison(d,engine,w,name,test):
    scroll(d,'.pair')
    time.sleep(.18)
    boxes=read(d,"[...document.querySelectorAll('.pair .paper')].map(t=>t.getBoundingClientRect().toJSON())")
    assert len(boxes)==2
    shot=d.capture()
    shot.save(CHECKS/(engine+'-'+name+'-'+str(w)+'.png'))
    screen=np.asarray(shot)
    out=[]
    for i,b in enumerate(boxes):
        x,y=b['x'],b['y'];w1,h1=b['width'],b['height']
        assert x>=0 and y>=0 and x+w1<=shot.width+1 and y+h1<=shot.height+1
        l,t,r,u=map(round,(x,y,x+w1,y+h1))
        actual=screen[t:u,l:r].astype('i2')
        def mae(rgb):
            frame=Image.fromarray(rgb).resize((768,512),Image.Resampling.NEAREST).resize((r-l,u-t),Image.Resampling.BILINEAR)
            return round(float(np.abs(actual-np.asarray(frame)).mean()),4)
        own=mae(test[i][1]);swap=mae(test[1-i][1])
        assert own<13 and own<swap*.55,(engine,w,name,i,own,swap)
        out.append(dict(width=r-l,height=u-t,meanAbsoluteRGB=own,otherSeedError=swap))
    return out
def enabled(engine,folder,tests):
    results=[]
    with interactive(engine) as d:
        d.view(1440,1140)
        visit(d,folder/'demo.html')
        wait(lambda:d.js("document.querySelector('#status').textContent")== 'Running offline')
        assert d.js("matchMedia('(scripting:enabled)').matches")
        offline(d)
        node=d.node('#art')
        for w,h in ((1440,1140),(390,1170)):
            d.view(w,h);time.sleep(.18)
            for subject,first,other,id_ in PAIRS:
                example=get(D/'picks.json').index(['a '+subject,first])
                press(d,'.example[data-index="'+str(example)+'"]')
                test=tests[subject]
                wait(lambda:d.js("document.querySelector('#art').textContent")==test[0][0])
                seen=replay(d)
                assert d.node('#art')==node and d.js("document.querySelector('#art').textContent")==test[0][0]
                press(d,'#inspect > summary')
                wait(lambda:d.js("document.querySelector('#right').textContent")==test[1][0])
                assert d.js("document.querySelector('#left').textContent")==test[0][0]
                assert d.js("document.querySelector('#original').textContent")=='Seed '+str(first)
                assert d.js("document.querySelector('#alternate').value")==str(other)
                assert d.js("document.documentElement.scrollWidth<=innerWidth")
                scores=comparison(d,engine,w,subject,test)
                press(d,'#inspect > summary')
                assert not d.js("document.querySelector('#inspect').open")
                results.append(dict(width=w,prompt='a '+subject,seeds=[first,other],observedSteps=seen,compare=scores))
                print(engine,w,subject,len(seen),'steps, pair errors',scores,flush=True)
        offline(d)
        open_link(d,'footer a[href="plain/index.html"]',folder/'plain/index.html')
        wait(lambda:d.js("document.querySelector('article pre').textContent")==tests['dog'][0][0])
        offline(d)
    return results
def run():
    profiles=CHECKS/'profiles'
    profiles.mkdir(parents=True,exist_ok=True)
    for k in ('VARPLAIN_PROFILES','TEMP','TMP','TMPDIR'):os.environ[k]=str(profiles)
    tempfile.tempdir=str(profiles)
    receipt,tests,m,lines,images=package()
    report=dict(zip=receipt['zip'],ttf=FONT,credits=m['inputs']['COMMONS-CREDITS.txt'])
    with tempfile.TemporaryDirectory(prefix='offline copy ',dir=CHECKS) as t:
        folder=Path(t)/STEM
        assert verify_zip(ZIP,receipt['members'],folder)==receipt['zip']
        cases=[(line,rgb) for name,_,_,_ in PAIRS for line,rgb in tests[name]]
        assert [line for line,_ in cases]==[(folder/r['path']).read_text(encoding='ascii') for name,_,_,_ in PAIRS for r in receipt['controls'][name]['controls']]
        fixture=specimen(folder,cases)
        for engine in ('chrome','firefox'):
            measured=plain(engine,folder,fixture,cases,m,lines,images)
            measured['editor']=enabled(engine,folder,tests)
            report[engine]=measured
            save(CHECKS/(engine+'.json'),measured)
    assert digest(ZIP)==report['zip']['sha256'] and digest(D/'demo.html')==receipt['members']['demo.html']
    save(CHECKS/'verified.json',report)
    print('Detached proof, editor, replay and control pairs verified',report['zip'],flush=True)
if __name__=='__main__':run()
