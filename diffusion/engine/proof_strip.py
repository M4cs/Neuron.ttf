"""Native script-free font test. One text node, one complete sampler run."""
from pathlib import Path
import sys,html,json,os,time,io
import numpy as np
from PIL import Image
here=Path(__file__).resolve().parent
sys.path.insert(1,str(here.parents[1]/'qa'))
from browser import browser
from stripcheck import shape,meta,tape,W,H
from reference import root
def proof(phrase,unit=3):
    n=len(meta['replay'])
    name=root.parent.name
    base=here.parent/'check'
    font=(root/'Neuron.ttf').relative_to(here.parent).as_posix()
    w,h=W*unit,H*unit
    line=html.escape(phrase+'|'+tape)
    source=f"""<!doctype html><html lang="en"><meta charset="utf-8">
    <style>@font-face{{font-family:N;src:url("../{font}")}}
    *{{margin:0;box-sizing:border-box}}body{{background:#d81f85}}
    pre{{width:{w}px;height:{h*n}px;color:#fc5238;font:{h}px/1 N,monospace;letter-spacing:0;white-space:pre;font-kerning:normal;font-feature-settings:"rlig" 1,"kern" 1;font-variation-settings:"PLAY" 17}}
    </style><pre translate="no">{line}</pre>"""
    file=base/(name+'-film.html')
    file.write_text(source,encoding='utf8')
    with browser({'java_script_enabled':False}) as (ctx,errors):
        tab=ctx.new_page();tab.set_default_timeout(180000)
        tab.set_viewport_size(dict(width=w,height=h*n))
        start=time.perf_counter()
        tab.goto(file.as_uri(),timeout=180000,wait_until='load')
        data=tab.screenshot(path=base/(name+'-film.png'))
        print('Captured',name,round(time.perf_counter()-start,3),'s incl font load, render, screenshot',flush=True)
        assert not errors,errors
    values=np.asarray(Image.open(io.BytesIO(data)).convert('RGB'))
    centers=values[unit//2::unit,unit//2::unit].reshape(n,H,W,3)
    colors=np.zeros((65536,3),np.uint8)
    for k,id in meta['colors'].items():colors[id]=list(bytes.fromhex(k[1:]))
    frame=shape(phrase)[0]
    match=(colors[frame].reshape(n,H,W,3)==centers).all(-1).sum(axis=(1,2))
    print('Match',match.sum(),'of',frame.size,match)
    assert match.sum()==frame.size
if __name__=='__main__':proof(sys.argv[1],int(sys.argv[2]))
