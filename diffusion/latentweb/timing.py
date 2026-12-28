"""Local proof page timing, including font load and frame scheduling.

The test driver uses browser diagnostics only. The proof page itself ships
without JavaScript. These are display timings, including the refresh boundary,
and should be kept separate from raw HarfBuzz shaping times.
"""
import json, os, statistics
import numpy as np
from audit import arguments, config, here
from tape import line
from verify import browser, local
import firecheck

def inspect_frames(js,expected):
    # Check after two refresh boundaries to allow one paint after each change.
    ready=js('''(async()=>{
      await document.fonts.ready
      await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))
      return performance.now()
    })()''')
    assert js('document.scripts.length')==0
    assert js('document.querySelector("#art").textContent')==expected
    assert js('document.fonts.check("256px Latent")')
    data=json.loads(js('''(async()=>{
      const samples=[]
      for(let round=0;round<3;round++){
        for(let step=0;step<=8;step++){
          const target=document.querySelector('#s'+step)
          const start=performance.now()
          target.click()
          await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))
          samples.push({round,step,ms:performance.now()-start})
          if(+getComputedStyle(document.querySelector('#art')).getPropertyValue('--pass')!==step)
            throw Error('The playhead did not move')
        }
      }
      return JSON.stringify(samples)
    })()'''))
    return ready,data

def run(args):
    root,font,m=config(args)
    out=here/'check'/root.name
    out.mkdir(exist_ok=True,parents=True)
    text=line(m['first'],m['seed'],m['structural'])
    with local(root/'site') as base:
        url=base+'proof.html'
        if args.browser=='firefox':
            firecheck.out=out
            with firecheck.session() as f:
                version=f.info['capabilities']['browserVersion']
                f.view(1440,920,1)
                f.load(url)
                ready,samples=inspect_frames(f.js,text)
        else:
            os.environ['QA_BROWSER']=args.browser
            with browser() as (ctx,errors):
                p=ctx.new_page()
                p.set_viewport_size(dict(width=1440,height=920))
                version=ctx.browser.version
                p.goto(url,wait_until='load')
                ready,samples=inspect_frames(p.evaluate,text)
                assert not errors, errors
    raw=[]
    for _ in range(3):
        for n in range(9):
            font.shape(text,n)
            raw.append(font.times[-1])
    def stats(values):
        return dict(median=round(statistics.median(values),3),p95=round(float(np.percentile(values,95)),3))
    result=dict(source=m['source'],transport=m['web'],width=font.W,height=font.H,browser=args.browser,
                version=version,viewport=[1440,920],dpr=1,readyMs=round(ready,3),
                frameMs=stats([i['ms'] for i in samples]),harfbuzzMs=stats(raw),samples=samples,shaping=raw)
    (out/f'{args.browser}-timing.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print(args.browser,version,root.name,'local ready',result['readyMs'],'ms, two-refresh frames',
          result['frameMs'],'ms, HarfBuzz',result['harfbuzzMs'],'ms')

if __name__=='__main__':run(arguments())
