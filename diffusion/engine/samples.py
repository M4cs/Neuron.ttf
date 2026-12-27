"""Capture native font text across builds with JavaScript disabled."""
from pathlib import Path
import sys,html,json,os,argparse
here=Path(__file__).resolve().parent
sys.path.insert(1,str(here.parents[1]/'qa'))
from browser import browser
def proof(fonts,prompts,target,unit=6,steps=None,cols=0):
    root=here.parent
    base=root/'check'
    base.mkdir(exist_ok=True)
    defs=[]
    for i,pair in enumerate(fonts):
        name,_,caption=pair.partition(':')
        location=root/name/'out'
        cfg=json.loads((location/'Neuron.json').read_bytes())
        noise=(location/'noise.txt').read_text().strip()
        defs.append((name,caption or name,cfg,noise))
    size=max(g['w'] for _,_,g,_ in defs)
    w=size*unit;h=w*2//3
    n=cols or len(defs)
    lines=[]
    for p in prompts:
        for j,(key,caption,model,noise) in enumerate(defs):
            for k in steps if steps else [model['steps']]:
                title=caption if len(defs)>1 else p if steps is None else str(k).zfill(2)+' / '+str(model['steps'])
                line=html.escape(p+'|'+noise)
                lines.append(f'<div><pre style="font-family:n{j};font-variation-settings:&quot;PLAY&quot; {k}" translate="no">{line}</pre><span>{html.escape(title)}</span></div>')
    faces=''.join(f'@font-face{{font-family:n{i};src:url("../{key}/out/Neuron.ttf")}}' for i,(key,*_) in enumerate(defs))
    height=(len(lines)+n-1)//n*(h+29)
    source=f"""<!doctype html><html lang="en"><meta charset="utf-8">
    <style>{faces}
    *{{margin:0;box-sizing:border-box}}body{{display:grid;grid-template-columns:repeat({n},{w}px);background:#101322}}
    div{{width:{w}px;height:{h+29}px;overflow:hidden}}
    pre{{width:{w}px;height:{h}px;overflow:hidden;color:#fc5238;font:{h}px/1 monospace;letter-spacing:0;white-space:pre;font-kerning:normal;font-feature-settings:"rlig" 1,"kern" 1}}
    span{{display:block;overflow:hidden;white-space:nowrap;text-overflow:ellipsis;padding:0 12px;color:white;font:14px/29px Consolas,monospace}}
    </style>{''.join(lines)}"""
    file=base/(target+'.html')
    file.write_text(source,encoding='utf8')
    with browser({'java_script_enabled':False}) as (ctx,errors):
        tab=ctx.new_page();tab.set_default_timeout(180000)
        tab.set_viewport_size(dict(width=n*w,height=height))
        tab.goto(file.as_uri(),timeout=180000,wait_until='load')
        tab.screenshot(path=base/(target+'.png'))
        assert not errors,errors
        print('Captured',len(lines),target,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('target')
    p.add_argument('--models',required=True,nargs='+')
    p.add_argument('--prompts',required=True,nargs='+')
    p.add_argument('--steps',type=int,nargs='+')
    p.add_argument('--unit',type=int,default=6)
    p.add_argument('--cols',type=int,default=0)
    args=p.parse_args()
    proof(args.models,args.prompts,args.target,args.unit,args.steps,args.cols)
