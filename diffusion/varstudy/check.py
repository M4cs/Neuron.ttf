"""Validate the actual static file from disk in a fresh, script-disabled Chrome context."""
import io,sys, numpy as np
from PIL import Image
from transport import *
sys.path.append(str(HERE.parents[1]/'qa'))
from browser import browser,goto,resize,assertFit
def check(file):
    d=OUT/(file+'.html')
    cfg=get(d.with_suffix('.json'))
    assert h(d.read_bytes())==cfg['page']
    panel=get(QA/'panel.json')
    with browser(dict(java_script_enabled=False)) as (ctx,errors):
        p=ctx.new_page();resize(p,1624,1024)
        p.set_default_timeout(26000)
        goto(p,d.as_uri())
        def pick(value):
            p.locator('label:has(#'+value+')').click()
            p.evaluate('document.fonts.ready')
            p.wait_for_timeout(135)
        assert p.locator('script').count()==0
        assert assertFit(p)
        p.screenshot(path=OUT/(file+'.png'))
        n=0;count=0;peak=0
        def compare(key,side,topic,ix=0):
            nonlocal n,count,peak
            with np.load(QA/key/(topic+'.npz')) as f:
                ref=f['palette'][f['pixels'][ix]].astype(int)
            sel=p.locator('#'+topic+' .side'+side+' .tile').nth(ix)
            shot=np.asarray(Image.open(io.BytesIO(sel.screenshot())).convert('RGB')).astype(int)
            assert shot.shape[1]==384
            # Avoid the rounded corners and sample two interior pixels per site.
            # A crop may span 257 px if its top line falls between device pixels.
            samples=[]
            for top in range(shot.shape[0]-255):
                crop=shot[top:top+256]
                diff=np.abs(crop[1::2,1::2]-ref).max(2)
                samples.append((diff[2:-2,2:-2]!=0).sum())
            best=int(min(samples))
            assert best==0,(key,side,topic,ix,best,shot.shape)
            peak=max(peak,best)
            n+=1
            count+=124*188
        def inputs(case):
            topic=case['name']
            active=p.locator('section:visible')
            assert active.count()==1 and active.get_attribute('id')==topic
            lines=active.locator('pre').all_text_contents()
            assert lines==[case['prompt']+'|'+t+'.' for t in panel['tapes'] for _ in [0,1]]
            return lines
        for case in panel['prompts']:
            key=case['name']
            pick('topic-'+key)
            inputs(case)
            compare(cfg['a'],'A',key)
            compare(cfg['b'],'B',key)
        pick('topic-robot')
        old=inputs(panel['prompts'][0])
        for i in (0,4,8):
            pick('phase-'+str(i))
            assert p.locator('#robot pre').first.evaluate('e=>getComputedStyle(e).fontVariationSettings')=='"PLAY" '+str(i)
        for m in cfg['models']:
            pick('A-'+m['name'])
            compare(m['name'],'A','robot',5)
        pick('text')
        assert inputs(panel['prompts'][0])==old
        assert p.locator('#robot pre').first.evaluate('e=>getComputedStyle(e).whiteSpace')=='pre-wrap'
        pick('text');pick('A-'+cfg['a']);pick('large')
        assert assertFit(p)
        for w in [1280,810,390,320]:
            resize(p,w,873);assert assertFit(p)
            if w==390:p.screenshot(path=OUT/(file+'-mobile.png'))
        assert not errors
        out=dict(sha256=cfg['page'],browser=ctx.browser.version,script=False,livePairs=80,fonts=len(cfg['models']),
                 sampled=n,centerPixelChecks=count,maxMismatch=peak,viewports=[1624,1280,810,390,320])
        save(OUT/(file+'-check.json'),out)
        print(out)
if __name__=='__main__':check(sys.argv[1])
