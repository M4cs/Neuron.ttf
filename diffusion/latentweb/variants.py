"""Measure painted pixels against native HarfBuzz, with and without compositing.

Legacy 96px builds have corner clipping suppressed to sample every pixel.
The 192px build always renders every corner, so its default CSS is unchanged.
Control renders use the identical string, font and viewport. Reports and
unmodified browser screenshots stay in check/, outside the generated site.
"""
import io, json, os
from PIL import Image
import numpy as np
from audit import arguments, config, here
from tape import line
from verify import browser, local, goto, measure
import firecheck

VIEWS=[(1440,920,1),(1440,920,2),(1280,820,1.25),(390,844,1),(390,844,1.5),
       (390,844,2),(390,844,3),(320,568,1)]
CASES={'default':'','flat':'--raster:translateZ(0)'}
CORNERS='.viewer{border-radius:0!important}'

def run(args,views=VIEWS,cases=CASES,suffix='seams'):
    root,font,m=config(args)
    out=here/'check'/root.name
    out.mkdir(exist_ok=True,parents=True)
    text=line(m['first'],m['seed'],m['structural'])
    target=np.array(font.meta['palette'],np.int16)[font.shape(text,8)]
    rows=[]
    def record(version,view,actual,case,shot,pos):
        w,h,dpr=view
        assert abs(actual-dpr)<1e-4,(view,actual)
        result=measure(shot,pos,actual,target)
        rows.append(dict(browser=version,viewport=[w,h],dpr=dpr,case=case,bounds=pos,**result))
        if suffix=='seams' and (w,dpr) in [(390,2),(1440,1)]:
            shot.save(out/f'{args.browser}-{w}-{dpr}x-{case}.png')
        print(version,w,dpr,case,'gaps',result['gaps'],'/',result['flat'],
              'peak',result['flatPeak'],'center errors',result['centerErrors'],'/',result['centers'],flush=True)
    with local(root/'site') as base:
        if args.browser=='firefox':
            firecheck.out=out
            with firecheck.session() as f:
                version=f.info['capabilities']['browserVersion']
                f.view(*views[0])
                f.load(base+'proof.html')
                f.ready()
                print('Firefox',version,'proof loaded',flush=True)
                assert f.js('document.querySelectorAll("script").length')==0
                assert f.js('document.getElementById("art").textContent')==text
                for view in views:
                    f.view(*view)
                    for case,css in cases.items():
                        f.styles((CORNERS if font.B==2 else '')+'#art{'+css+'}')
                        shot=f.capture()
                        dpr=shot.width/f.js('window.innerWidth')
                        record(version,view,dpr,case,shot,f.region('.stage'))
        else:
            os.environ['QA_BROWSER']=args.browser
            for view in views:
                w,h,dpr=view
                with browser({'device_scale_factor':dpr,'java_script_enabled':False}) as (ctx,errors):
                    p=ctx.new_page()
                    p.set_viewport_size(dict(width=w,height=h))
                    goto(p,base+'proof.html')
                    assert p.locator('script').count()==0
                    assert p.locator('#art').text_content()==text
                    if font.B==2:p.locator('.viewer').evaluate("el=>el.style.borderRadius='0'")
                    for case,css in cases.items():
                        p.locator('#art').evaluate('(el,css)=>el.style.cssText=css',css)
                        p.wait_for_timeout(80)
                        shot=Image.open(io.BytesIO(p.screenshot()))
                        record(ctx.browser.version,view,shot.width/w,case,shot,p.locator('.stage').bounding_box())
                    assert not errors,errors
    report=dict(source=m['source'],transport=m['web'],width=font.W,height=font.H,step=8,
                prompt=m['first'],seed=m['seed'],browser=args.browser,cases=cases,results=rows)
    (out/f'{args.browser}-{suffix}.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    default=[r for r in rows if r['case']=='default']
    assert len(default)==len(views)
    assert not any(r['gaps'] for r in default), 'Grid seams in a solid region'
    assert not any(r['different'] for r in default), 'A center color differs from the native result'

if __name__=='__main__':run(arguments())
