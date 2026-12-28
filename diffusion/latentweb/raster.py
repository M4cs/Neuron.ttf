"""Diagnostic sweep of intermediate raster size in local Firefox."""
import json, statistics
import numpy as np
from audit import arguments, config, here
from tape import line
from verify import local, measure
import firecheck

def score(shot,field,factor,target):
    x,y,w,h=(field[k]*factor for k in ['x','y','width','height'])
    pixels=np.asarray(shot.convert('RGB'),np.int16)
    # Compare the entire interior, including real color edges, to a nearest-
    # neighbor presentation at this physical scale. Exclude the crop boundary.
    cols=np.arange(int(np.ceil(x))+1,int(x+w)-1)
    rows=np.arange(int(np.ceil(y))+1,int(y+h)-1)
    xx=np.floor((cols+.5-x)*target.shape[1]/w).astype(int)
    yy=np.floor((rows+.5-y)*target.shape[0]/h).astype(int)
    error=np.abs(pixels[rows[:,None],cols]-target[yy[:,None],xx])
    return dict(mae=round(float(error.mean()),3),antialiasPct=round(100*float((error.max(axis=2)>4).mean()),3))

def run(args):
    root,font,m=config(args)
    out=here/'check'/root.name
    out.mkdir(exist_ok=True,parents=True)
    text=line(m['first'],m['seed'],m['structural'])
    target=np.array(font.meta['palette'],np.int16)[font.shape(text,8)]
    firecheck.out=out
    samples=[]
    cases={'default':'','1px':'--cell:1px','2px':'--cell:2px','4px':'--cell:4px',
           '4px-nearest':'--cell:4px;image-rendering:pixelated','4px-flat':'--cell:4px;--raster:translateZ(0)',
           '6px':'--cell:6px'}
    with local(root/'site') as base, firecheck.session() as f:
        f.view(1440,920,1)
        f.load(base+'proof.html')
        f.ready()
        assert f.js('document.querySelectorAll("script").length')==0
        assert f.js('document.querySelector("#art").textContent')==text
        for case,css in cases.items():
            f.styles('.viewer{border-radius:0!important}#art{'+css+'}')
            times=json.loads(f.js('''(async()=>{
              const samples=[]
              for(let n=0;n<=8;n++){
                const start=performance.now()
                document.querySelector('#s'+n).click()
                await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))
                samples.push(performance.now()-start)
              }
              return JSON.stringify(samples)
            })()'''))
            rect=f.region('.stage')
            shot=f.capture()
            shot.save(out/f'raster-{case}.png')
            result=dict(case=case,ms=statistics.median(times),**measure(shot,rect,1,target),**score(shot,rect,1,target))
            print(result,flush=True)
            samples.append(dict(**result,times=times))
    (out/'raster.json').write_text(json.dumps(dict(source=m['source'],cases=cases,samples=samples),indent=2)+'\n',encoding='utf8')

if __name__=='__main__':run(arguments())
