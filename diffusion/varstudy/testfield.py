"""Offline native text specimen, device center samples and UI checks."""
from transport import *
import io,numpy as np
from PIL import Image
sys.path[:0]=[str(LAT.parent),str(LAT.parents[2]/'qa')]
from browser import browser,goto,resize
from infer import Sampler
def checkfield(name):
    d=OUT/(name+'.html')
    stamp=get(d.with_suffix('.json'))
    ref=np.load(OUT/(name+'-frames.npz'))['a']
    folder=LAT/stamp['font']['name']
    sam=Sampler(folder,folder,trace=False)
    assert stamp['page']==h(d.read_bytes())
    issues=[];n=0
    for scripts in (False,True):
        with browser({'java_script_enabled':scripts}) as (ctx,errors):
            p=ctx.new_page();print("opened",scripts,flush=True)
            resize(p,1440,1010);goto(p,d.as_uri());print("fonts ready",flush=True)
            assert p.locator('img,video,canvas,svg,iframe').count()==0
            if scripts:
                p.screenshot(path=OUT/(name+'.png'))
                for w in (1440,1024,870,790,390,320):
                    resize(p,w,860)
                    assert p.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),(w,p.evaluate('Array.from(document.querySelectorAll("body *")).filter(e=>e.getBoundingClientRect().right>innerWidth).map(e=>[e.tagName,e.id,e.getBoundingClientRect().right]).slice(0,6)'))
                    if w==390:p.screenshot(path=OUT/(name+'-mobile.png'))
                resize(p,1440,1010)
            # Force integral CSS geometry for exact color comparisons.
            p.evaluate("""()=>{document.querySelector('#screen').style.cssText='width:576px!important;height:384px!important;position:fixed!important;inset:0 auto auto 0!important;z-index:100;pointer-events:none'}""")
            for j,(prompt,seed) in enumerate(stamp['samples']):
                if j:
                    if not scripts:break
                    p.locator('#examples button').nth(j).click(force=True)
                x=p.locator('#art')
                assert x.text_content()==sam.text(prompt,seed),j
                p.wait_for_timeout(90)
                b=np.asarray(Image.open(io.BytesIO(p.screenshot(clip=dict(x=0,y=0,width=576,height=384)))).convert('RGB'))
                diff=np.any(b[1::3,1::3]!=ref[j],axis=2)
                n+=int(diff.size)
                if diff.any():issues.append((j,int(diff.sum())))
            if scripts:
                p.evaluate("document.querySelector('#screen').removeAttribute('style')")
                old=p.locator('#art').text_content()
                p.locator('#toggle').click(force=True)
                assert p.locator('#art.plain').text_content()==old
                p.locator('#toggle').click(force=True)
                assert p.locator('#art').text_content()==old
                p.locator('#prompt').fill('xyzzy blorf foobar')
                p.locator('#run').click(force=True)
                assert p.locator('#hint.bad').count()==1
                if 'loose' in get(folder/'prior.json')['composition']:
                    assert p.locator('#art').text_content().startswith('xyzzy blorf foobar|')
                    p.locator('#prompt').fill('Can you please DRAW me a lime green toad steering a shiny car in the city?!')
                    p.locator('#run').click(force=True)
                    assert p.locator('#art').text_content().startswith('can you please draw me a lime green toad steering a shiny car in the city|')
                    assert 'green toad driving' in p.locator('#hint').text_content(),p.locator('#hint').text_content()
                else:assert p.locator('#art').text_content()==old
                p.locator('#search').fill('tiger')
                p.locator('#list button').first.click(force=True)
                assert old!=p.locator('#art').text_content()
                p.locator('#next').click(force=True)
                p.locator('#replay').click(force=True)
                p.wait_for_timeout(600+sam.steps*250)
                assert p.locator('#stage').input_value()==str(sam.steps)
            assert not errors,errors
            print('scripts',scripts,'tested',n,'locations',issues,flush=True)
    assert not issues
    save(OUT/(name+'-check.json'),dict(maxMismatch=0,pixelCenters=n,sha256=stamp['page'],script=False,editorAlsoChecked=True,widths=[1440,1024,870,790,390,320]))
if __name__=='__main__':checkfield(sys.argv[1])
