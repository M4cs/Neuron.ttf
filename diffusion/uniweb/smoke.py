"""Quick Unified layout checks before the full parity run."""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'qa'))
from browser import browser,local,goto,resize,assertFit
root=(here/sys.argv[1]).resolve()
assert root.is_relative_to(here)
out=here/'check'/root.name
out.mkdir(exist_ok=True,parents=True)
with local(root/'site') as site,browser() as (c,errors):
    p=c.new_page()
    p.set_default_timeout(30000)
    p.set_viewport_size(dict(width=1440,height=900))
    goto(p,site)
    p.locator('#loader').wait_for(state='hidden')
    p.screenshot(path=out/'desktop.png')
    print('Art',p.locator('#art').evaluate("el=>[getComputedStyle(el).font,getComputedStyle(el).transform,el.textContent.slice(0,40)]"),flush=True)
    p.locator('#lo').check()
    p.locator('#loader').wait_for(state='hidden')
    p.screenshot(path=out/'desktop96.png')
    p.locator('#hi').check()
    p.locator('#loader').wait_for(state='hidden')
    for w,h in [(1366,768),(1280,720),(1024,768),(850,1080),(768,1024),(430,932),(390,844),(360,800),(320,568)]:
        resize(p,w,h)
        p.screenshot(path=out/f'layout-{w}.png')
        view=p.locator('.viewer').bounding_box()
        print(w,assertFit(p),view['y']+view['height'],h,flush=True)
    resize(p,1440,900)
    p.locator('#browse').click()
    p.screenshot(path=out/'dialog.png')
    p.locator('#close').click()
    p.locator('.allScenes').click()
    p.wait_for_url('**/gallery.html')
    assert p.locator('pre').count()==8 and p.locator('script').count()==0
    p.locator('a.dark').click()
    p.locator('#loader').wait_for(state='hidden')
    p.locator('#readout a').click()
    assert p.locator('#transfer').evaluate('el=>el.open')
    goto(p,site+'proof.html')
    p.screenshot(path=out/'proof.png')
    goto(p,(root/'Neuron-Unified.html').as_uri())
    p.locator('#loader').wait_for(state='hidden')
    p.screenshot(path=out/'offline.png')
    assert not errors,errors
