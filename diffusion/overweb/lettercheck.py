"""Direct rendering of the twelve fixed-noise strings in script-free pages."""
from browsers import config,digest,Font,line,measure,firecheck,browser,local,goto,assertFit
from validate import Sampler
from pathlib import Path
import sys,io,json
import numpy as np
from PIL import Image

def run(name):
 root,out,meta,folders=config(name)
 sampler=Sampler(folders[192],folders[192])
 font=sampler.font
 base=line(meta['first'],meta['seed'],True)
 parts=base.split('|')
 strings=[parts[0]+'|'+c+parts[1][1:] for c in 'ABCDEFGHIJKU']
 assert len(set(strings))==12
 for text in strings:
    assert sum(a!=b for a,b in zip(strings[0],text))==int(text!=strings[0])
    sampler.test(text)
 final=[font.shape(text,8) for text in strings]
 diffs=[int((p!=final[0]).sum()) for p in final]
 assert all(x>0 for x in diffs[1:])
 assert len(set(digest(p.tobytes()) for p in final))==12
 samples=[]
 offline=(root/'Neuron-Overland-letters.html').as_uri()
 def inspect(img,stage,n,i,engine):
    target=np.asarray(font.meta['palette'],dtype=np.int16)[font.shape(strings[i],n)]
    values=measure(img,stage,1,target)
    samples.append(dict(engine=engine,frame=n,letter='ABCDEFGHIJKU'[i],**values))
    if values['different'] or values['gaps']:print(engine,n,i,stage,values,flush=True)
 with local(root/'site') as site:
    with browser({'java_script_enabled':False}) as (ctx,errors):
        p=ctx.new_page()
        p.set_viewport_size(dict(width=1500,height=1250))
        goto(p,offline)
        assert assertFit(p)
        assert p.locator('script,img,canvas,video,iframe').count()==0
        assert p.locator('pre').all_text_contents()==strings
        for n in (8,0,4):
            p.locator('#s'+str(n)).check()
            p.wait_for_timeout(180)
            raw=p.screenshot(path=out/f'letters-chrome-{n}.png')
            img=Image.open(io.BytesIO(raw))
            for i in range(12):
                inspect(img,p.locator('.stage').nth(i).bounding_box(),n,i,'chrome')
        p.locator('#raw').check()
        assert 'Plex' in p.locator('pre').first.evaluate('e=>getComputedStyle(e).fontFamily')
        assert p.locator('pre').all_text_contents()==strings
        p.screenshot(path=out/'letters-chrome-raw.png')
        goto(p,site+'letters.html')
        assert p.locator('script').count()==0
        assert p.locator('pre').all_text_contents()==strings
        for width in (1366,1024,768,390,320):
            p.set_viewport_size(dict(width=width,height=1100))
            p.wait_for_timeout(140)
            assert assertFit(p)
            if width==390:p.screenshot(path=out/'letters-chrome-mobile.png')
        assert not errors,errors
    firecheck.out=out
    with firecheck.session() as f:
        f.view(1500,1250,1)
        f.load(offline)
        f.ready()
        assert int(f.js('document.scripts.length'))==0
        for n in (8,0,4):
            f.js('document.getElementById("s'+str(n)+'").click()')
            f.ready()
            img=f.capture()
            img.save(out/f'letters-firefox-{n}.png')
            for i in range(12):
                element='figure:nth-child('+str(i+1)+')'
                assert f.js('document.querySelector("'+element+' pre").textContent')==strings[i]
                inspect(img,f.region(element+' .stage'),n,i,'firefox')
        f.js('document.querySelector("#raw").click()')
        f.ready()
        assert 'Plex' in f.js('getComputedStyle(document.querySelector("pre")).fontFamily')
 result={k:sum(v[k] for v in samples) for k in ('centers','different','flat','gaps')}
 result.update(source=meta['models']['192']['source'],letters='ABCDEFGHIJKU',changed=diffs,digests=[digest(s.encode()) for s in strings])
 print(result)
 result['samples']=samples
 (out/'letters.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
 assert not result['different'] and not result['gaps']
if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else 'overland')
