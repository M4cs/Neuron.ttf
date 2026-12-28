"""Make a self-contained comparison with real text in both fonts. No script."""
import argparse, base64, io, os
from html import escape
from hashlib import sha256
from types import SimpleNamespace
import numpy as np
from PIL import Image
from audit import config, here
from tape import line
from verify import browser, goto, inspect

def face(name,path,extra=''):
    data=base64.b64encode(path.read_bytes()).decode('ascii')
    return '@font-face{font-family:'+name+';src:url(data:font/woff2;base64,'+data+') format("woff2");'+extra+'}'

def make(args):
    baseline=SimpleNamespace(out=args.baseline,model=args.baseline_model)
    candidates=[config(baseline),config(args)]
    dest=here/'check'/candidates[1][0].name
    dest.mkdir(exist_ok=True,parents=True)
    assert candidates[0][2]['structural']==candidates[1][2]['structural']
    assert candidates[0][2]['composition']==candidates[1][2]['composition']
    phrases=[candidates[0][1].meta['prompts'][k] for k in (0,1,4)]
    lines=[line(p,args.seed,candidates[0][2]['structural']) for p in phrases]
    fonts=face('Grotesk',here.parent/'web/grotesk.woff2','font-weight:300 700')+face('Plex',here.parent/'web/mono.woff2')
    samples=''
    for i,(root,font,m) in enumerate(candidates):
        assert all(phrase in font.meta['prompts'] for phrase in phrases)
        source=root/'site/Neuron-Latent.woff2'
        assert sha256(source.read_bytes()).hexdigest()==m['web']
        name='Frame'+str(i)
        fonts+=face(name,source)
        samples+=f'<h2>{font.W} × {font.H} px <small>{font.B} × {font.B} decoder</small></h2><section>'
        for phrase,text in zip(phrases,lines):
            samples+=f'<div class="shot" style="--face:{name}"><pre aria-label="{escape(phrase)}">{escape(text)}</pre></div>'
        samples+='</section>'
    captions='<section class="captions">'+''.join(f'<div><b>0{i+1}</b> {escape(p)}</div>' for i,p in enumerate(phrases))+'</section>'
    switches=''.join(f'<label><input type="radio" name="play" value="{n}" id="s{n}"'+(' checked' if n==8 else '')+f'>{n}</label>' for n in range(9))
    passes=''.join(f'body:has(#s{n}:checked){{--step:{n}}}' for n in range(9))
    css=(here/'gallery.css').read_text(encoding='utf8')
    html=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; font-src data:; style-src 'unsafe-inline'; script-src 'none'">
<title>Neuron.ttf · Latent decoder study</title><style>{fonts}{css}{passes}</style></head>
<body><header><h1>Neuron<em>.ttf</em></h1><p>Latent diffusion <small>Same prompts and seed {args.seed} in both fonts</small></p>
<nav aria-label="Diffusion step">Step {switches}</nav>
<label class="text"><input type="checkbox" id="raw">Show text</label></header>
{captions}{samples}
<footer>Each pair uses the same line of text. Choose a step to change the PLAY axis in both fonts. <strong>48 × 32 latent grid</strong></footer>
</body></html>'''
    file=dest/'gallery.html'
    file.write_text(html,encoding='utf8',newline='\n')
    print(file,flush=True)
    os.environ['QA_BROWSER']=args.browser
    with browser({'java_script_enabled':False}) as (ctx,errors):
        p=ctx.new_page()
        p.set_viewport_size(dict(width=1296,height=880))
        goto(p,file.as_uri())
        assert p.locator('script,canvas,img,video,iframe').count()==0
        assert p.locator('.shot').count()==6
        assert p.evaluate('document.body.scrollHeight')<=880
        for n in [8,4,0]:
            p.locator('#s'+str(n)).check()
            p.wait_for_timeout(100)
            shot=Image.open(io.BytesIO(p.screenshot(path=dest/f'gallery-{n}.png')))
            for i,(_,font,m) in enumerate(candidates):
                for j,text in enumerate(lines):
                    item=p.locator('.shot').nth(i*3+j)
                    assert item.text_content()==text
                    target=np.array(font.meta['palette'],np.int16)[font.shape(text,n)]
                    inspect(shot,item.bounding_box(),1,target,f'font {i} example {j} step {n}')
        p.locator('#raw').check()
        assert 'Plex' in p.locator('pre').first.evaluate('el=>getComputedStyle(el).fontFamily')
        assert not errors,errors
    print('Six native font renders verified on steps 0, 4 and 8 with JavaScript disabled.')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--model',default='../latent/detail/modal')
    p.add_argument('--out',default='lab192')
    p.add_argument('--baseline-model',default='../latent/design/fit/split')
    p.add_argument('--baseline',default='lab96')
    p.add_argument('--browser',default='chrome')
    p.add_argument('--seed',type=int,default=0)
    make(p.parse_args())
