"""Static paired browser proof. The page contains two fonts and the original
prompt/tape text. Browser JavaScript is disabled and no network is allowed."""
import base64, html,sys
from data import *
from shape import location,Sampler
sys.path.insert(0,str(LAT.parents[1]/'qa'))
from browser import browser
from PIL import Image

STYLE="""
*{box-sizing:border-box;margin:0}
body{background:#f4f0e7;color:#161820;font-family:Arial,sans-serif;width:1640px;height:1072px;padding:24px 32px}
header{display:flex;align-items:center;justify-content:space-between;height:60px;border-bottom:2px solid #171820}
h1{font-size:34px;letter-spacing:-1.7px;line-height:46px}
h1 b{color:#e34c25}
small{font:14px/20px Consolas,monospace;letter-spacing:.4px}
main{display:grid;grid-template-columns:776px 776px;gap:8px 24px}
section{width:776px;height:311px}
h2{display:flex;align-items:center;font-size:19px;font-weight:600;letter-spacing:-.4px;height:55px}
h2 b{color:#db4326;font:15px Consolas,monospace;margin-right:12px;letter-spacing:0}
div{display:flex;gap:8px}
pre{font-size:256px;line-height:256px;height:256px;width:384px;overflow:hidden;white-space:pre;
letter-spacing:0;font-feature-settings:"rlig" 1,"kern" 1;font-kerning:normal;color:#fe305a}
footer{font:14px/37px Consolas,monospace;color:#484d57}
"""
def main(seed=0):
    made=read(ROOT/'shaped.json')
    targets=rows(ROOT/'shaped.jsonl')
    fonts={};faces=[];fallback={}
    for s in (1,2):
        folder=location(s)
        info=made['scales'][str(s)]
        path=folder/'Latent.ttf'
        assert digest(path)==info['font']
        fonts[s]=Sampler(folder,folder,trace=False)
        raw=base64.b64encode(path.read_bytes()).decode()
        faces.append('@font-face{font-family:ink'+str(s)+';src:url("data:font/ttf;base64,'+raw+'") format("truetype")}')
        fallback[s]=np.memmap(ROOT/f'shaped-{s}.u8',dtype=np.uint8,mode='r',shape=tuple(info['shape']))
    panels=[];areas=[]
    issues=seed<0
    order=[(0,1),(0,16),(1,8),(1,11),(2,1),(5,2)] if issues else [(idx,seed) for idx in range(6)]
    for idx,(case,slot) in enumerate(order):
        i=case*32+slot
        record=targets[i]
        prompt=record['prompt']
        line=fonts[1].text(prompt,slot)
        assert line==fonts[2].text(prompt,slot)
        assert record['text_sha256']==hashlib.sha256(line.encode()).hexdigest()
        title=f'<h2><b>{idx+1:02d}</b>{html.escape(prompt)}</h2>'
        if issues:title=title.replace('</h2>',f' &nbsp; / &nbsp; seed {slot}</h2>')
        cards=[]
        for s in (1,2):
            axis=fonts[s].steps
            cards.append(f'<pre style="font-family:ink{s};font-variation-settings:&apos;PLAY&apos; {axis}">{html.escape(line)}</pre>')
            areas.append((i,s,32+(idx%2)*800+(s-1)*392,24+60+319*(idx//2)+55))
        panels.append('<section>'+title+'<div>'+''.join(cards)+'</div></section>')
    page='''<!doctype html><html lang="en"><meta charset="utf-8">
    <title>Neuron.ttf &middot; Six held-out actions</title>
    <style>'''+''.join(faces)+STYLE+'''</style>
    <header><h1>Neuron<b>.ttf</b> &nbsp; Six held-out actions</h1>
    <small>LEFT &nbsp; 96 &times; 64 &nbsp;&nbsp;&nbsp; RIGHT &nbsp; 192 &times; 128</small></header>
    <main>'''+''.join(panels)+f'''</main>
    <footer>Seed {seed} &nbsp; / &nbsp; Same input text and latent states at both resolutions &nbsp; / &nbsp; Two OpenType fonts</footer></html>'''
    if issues:
        page=page.replace('Six held-out actions','Examples flagged for review').replace('Seed -1','Exploratory selection')
    name=ROOT/('issues' if issues else 'comparison' if seed==0 else f'comparison-{seed}')
    name.with_suffix('.html').write_bytes(page.encode())
    with browser({'java_script_enabled':False}) as (context,errors):
        tab=context.new_page()
        tab.set_default_timeout(180000)
        tab.set_viewport_size(dict(width=1640,height=1072))
        tab.goto(name.with_suffix('.html').as_uri(),wait_until='load')
        tab.screenshot(path=name.with_suffix('.png'))
        assert not errors,errors
    seen=np.asarray(Image.open(name.with_suffix('.png')).convert('RGB'))
    palette=np.array(read(SOURCE/'out/palette.json'))
    cells=0
    for i,s,x,y in areas:
        step=4//s
        got=seen[y+step//2:y+256:step,x+step//2:x+384:step]
        wanted=palette[fallback[s][i]]
        assert np.array_equal(got,wanted),(i,s,np.sum(np.any(got!=wanted,axis=-1)))
        cells+=wanted.shape[0]*wanted.shape[1]
    info=dict(areas=areas,seed=seed,cells=cells,exact=True,javascript=False,
              source=digest(ROOT/'shaped.json'),screenshot=digest(name.with_suffix('.png')))
    store(name.with_suffix('.manifest.json'),info)
    print('Verified',cells,'sample centers on',len(areas),'text panels, scripts disabled.')
if __name__=='__main__':main(*map(int,sys.argv[1:]))
