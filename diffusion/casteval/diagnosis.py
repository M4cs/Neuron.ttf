"""Contrast authored and reconstructed controls with paired real font samples.
No scripts run in the page. The checked PNGs are untouched Chrome captures.
"""
from data import *
import sys,subprocess,html,base64
sys.path.insert(0,str(LAT))
from infer import Sampler
sys.path.insert(0,str(LAT.parents[1]/'qa'))
from browser import browser
from PIL import Image

EXAMPLES=[(0,1),(1,6),(2,1),(5,2)]
CSS="""
*{box-sizing:border-box;margin:0}
body{color:#23202c;background:#f5f1e8;font-family:Arial,sans-serif;width:1640px;padding:20px 32px}
header{height:62px;display:flex;align-items:center;justify-content:space-between;border-bottom:2px solid #1d1c27}
h1{font-size:35px;letter-spacing:-1.8px}
small,footer{font:15px/24px Consolas,monospace}
b{color:#d94123}
nav,div{display:grid;grid-template-columns:repeat(4,384px);gap:12px}
nav{height:52px;align-items:center;font-weight:bold;letter-spacing:-.25px;font-size:19px}
h2{height:42px;line-height:42px;font-size:18px;letter-spacing:-.25px}
h2 em{font:14px/20px Consolas,monospace;margin-left:12px}
img{display:block;width:384px;height:256px;image-rendering:pixelated}
pre{white-space:pre;font-size:256px;line-height:256px;width:384px;height:256px;overflow:hidden;color:#fe305a;
font-feature-settings:"rlig" 1,"kern" 1;font-kerning:normal;letter-spacing:0}
footer{padding-top:17px}
"""
def capture(scale):
    versions=['cast-first','cast']
    indices=[32*i+k for i,k in EXAMPLES]
    replay=read(ROOT/'replay-summary.json')
    cases=rows(ROOT/'replay.jsonl')
    sources=json.loads(subprocess.check_output(['node','controlsheets.mjs',str(scale),*map(str,indices)],cwd=ROOT))
    expected=[];contents=[];marks=[];faces=[]
    for name in sources:
        f=ROOT/f'{name}-{scale}.u8'
        assert digest(f)==replay['scales'][str(scale)][name]
        expected.append(np.memmap(f,mode='r',dtype='uint8',shape=(384,64*scale,96*scale)))
    samplers=[];samples=[];checkpoints={}
    for j,version in enumerate(versions):
        folder=LAT/'detail'/(version+('96' if scale==1 else ''))
        model=read(ROOT/version/'shaped.json')
        assert model['plan']==replay['plan']
        binary=folder/'Latent.ttf'
        assert digest(binary)==model['scales'][str(scale)]['font']
        checkpoints[version]=digest(binary)
        blob=base64.b64encode(binary.read_bytes()).decode()
        faces.append('@font-face{font-family:Ink'+str(j)+';src:url("data:font/ttf;base64,'+blob+'") format("truetype")}')
        samplers.append(Sampler(folder,folder,trace=False))
        samples.append(rows(ROOT/version/'shaped.jsonl'))
        fields=ROOT/version/f'shaped-{scale}.u8'
        assert digest(fields)==model['scales'][str(scale)]['sha256']
        expected.append(np.memmap(fields,mode='r',dtype='uint8',shape=(384,64*scale,96*scale)))
    for n,i in enumerate(indices):
        row=samples[0][i]
        line=samplers[0].text(row['prompt'],row['seed'])
        assert line==samplers[1].text(row['prompt'],row['seed'])
        assert row['text_sha256']==samples[1][i]['text_sha256']==hashlib.sha256(line.encode()).hexdigest()
        assert row['seed']==cases[i]['tape']
        prompt=html.escape(row['prompt'])
        tag=html.escape(row['design']+' / '+row['color'])
        contents.append(f'<h2><b>{n+1:02d}</b> &nbsp; {prompt}<em>seed {row["seed"]} &nbsp; / &nbsp; {tag}</em></h2><div>')
        for name in sources:contents.append(f'<img alt="{name}" src="data:image/png;base64,{sources[name][n]}">')
        for j in range(2):
            style=f"font-family:Ink{j};font-variation-settings:'PLAY' {samplers[j].steps}"
            contents.append(f'<pre style="{style}">{html.escape(line)}</pre>')
        contents.append('</div>')
        for j in range(4):marks.append([i,j,32+396*j,20+62+52+n*298+42])
    page=f"""<!doctype html><html lang="en"><meta charset="utf-8">
    <title>Neuron.ttf · Matched controls</title><style>{CSS}{''.join(faces)}</style>
    <header><h1>Neuron<b>.ttf</b> &nbsp; Contact and color</h1><small>EXPLORATORY SAMPLE &nbsp; / &nbsp; {96*scale} × {64*scale}</small></header>
    <nav><span>Authored control</span><span>Control through the codec</span>
    <span>Midpoint font</span><span>Updated font</span></nav>
    {''.join(contents)}
    <footer>Left pair &nbsp; Independent artwork with the same control labels &nbsp; &nbsp; / &nbsp; &nbsp; Right pair &nbsp; The same text in two fonts, scripts disabled</footer></html>"""
    name=ROOT/f'diagnosis-{scale}'
    name.with_suffix('.html').write_bytes(page.encode())
    with browser({'java_script_enabled':False}) as (context,errors):
        p=context.new_page()
        p.set_default_timeout(180000)
        p.set_viewport_size(dict(width=1640,height=1386))
        p.goto(name.with_suffix('.html').as_uri(),wait_until='load')
        p.screenshot(path=name.with_suffix('.png'))
        assert not errors,errors
    scene=np.asarray(Image.open(name.with_suffix('.png')).convert('RGB'))
    pal=np.asarray(read(SOURCE/'out/palette.json'))
    step=4//scale
    count=0
    for i,j,x,y in marks:
        got=scene[y+step//2:y+256:step,x+step//2:x+384:step]
        wanted=pal[expected[j][i]]
        assert np.array_equal(got,wanted),(i,j,np.sum(np.any(got!=wanted,axis=2)))
        count+=96*64*scale**2
    store(name.with_suffix('.manifest.json'),dict(scale=scale,examples=EXAMPLES,checkpoint=checkpoints,
           javascript=False,exact=True,centers=count,markers=marks,controls=digest(ROOT/'replay-summary.json'),
           screenshot=digest(name.with_suffix('.png'))))
    print('Verified',count,'centers on',len(marks),'panels',flush=True)
if __name__=='__main__':
    for s in (list(map(int,sys.argv[1:])) or [2,1]):capture(s)
