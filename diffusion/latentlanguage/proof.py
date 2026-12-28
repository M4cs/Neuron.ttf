"""Write and inspect an offline, script-free native language proof."""
import argparse, base64, io
from html import escape
from PIL import Image
from evaluate import HERE, BASE, Reference, Selector, read, write, digest, np
import sys
sys.path.insert(0,str(HERE.parent/'latentweb'))
from verify import browser, goto, inspect
from tape import line
from check import Font
import firecheck

SAMPLES=[
    ('a lonely robot snags a fish beneath a cherry blossom tree at sunset','snags','fishing',0),
    ('the purple fox levitates by a lake at night','levitates','flight',0),
    ('a blue toad peruses a book at the harbor at dawn','peruses','reading',8),
    ('a red robot thrums a guitar by the canal in daylight','thrums','guitar',4)
]

def face(name,path,details=''):
    data=base64.b64encode(path.read_bytes()).decode('ascii')
    return '@font-face{font-family:'+name+';src:url(data:font/woff2;base64,'+data+') format("woff2");'+details+'}'

def make(folder):
    t=read(folder/'transport.json')
    assert t['source']==digest(folder/'Latent.ttf') and t['transport']==digest(folder/'Latent.woff2')
    model,base=Selector(folder),Selector(BASE)
    ref=Reference(folder)
    fonts=face('Grotesk',HERE.parent/'web/grotesk.woff2','font-weight:300 700')
    fonts+=face('Plex',HERE.parent/'web/mono.woff2')+face('Latent',folder/'Latent.woff2')
    steps=''.join(f'<label><input type="radio" aria-label="Step {i}" name="step" id="s{i}"'+(' checked' if i==8 else '')+f'>{i}</label>' for i in range(9))
    vars=''.join(f'body:has(#s{i}:checked){{--pass:{i}}}' for i in range(9))
    cards=[]
    for p,v,caption,seed in SAMPLES:
        assert base(p,seed) is None
        expected=ref(p)
        assert expected is not None and model(p,seed)==expected,p
        assert model(ref.text(expected),seed)==expected
        title=escape(p).replace(v,'<strong>'+v+'</strong>')
        text=escape(line(p,seed,True))
        cards.append(f'''<article>
<div class="prompt"><h2>{title}</h2><small>{caption}<br>seed {seed}</small></div>
<div class="field"><pre dir="ltr" spellcheck="false" aria-label="Editable font text for {escape(p)}" autocapitalize="off" autocorrect="off" translate="no" contenteditable="plaintext-only">{text}</pre></div></article>''')
    css=(HERE/'proof.css').read_text(encoding='utf8')
    license=escape((HERE/'WordNet-LICENSE.txt').read_text(encoding='utf8'))
    page=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; font-src data:; style-src 'unsafe-inline'; script-src 'none'; connect-src 'none'">
<title>Neuron.ttf · New verbs</title><style>{fonts}{css}{vars}</style></head>
<body><header><h1>Neuron<em>.ttf</em></h1><h3>New verbs <small>Native text · 192 × 128</small></h3>
<nav aria-label="Diffusion step">Step {steps}</nav>
<label class="raw"><input id="raw" type="checkbox"><span>Show text</span><span>Show images</span></label></header>
<main>{''.join(cards)}</main>
<footer><p>The four highlighted verbs were held out of training labels. The font uses clues from WordNet and nearby words to select one of four actions.</p><b>No JavaScript</b></footer>
<details><summary>Try different wording</summary>
<p>Choose <b>Show text</b> and edit the words before the vertical bar. Keep all 3,073 random characters and the period. Choose <b>Show images</b> to see the result. The captions show the original prompts. Reload to reset.</p>
<p>Try “the green fox sails through the clouds by a lake at dawn” or “a purple toad studies a chapter at night”. Actors are limited to a robot, fox and toad. The four possible poses are fishing, flying, reading and playing guitar. The vocabulary and grammar are finite. Unknown phrases can leave an empty frame or suggest an unintended action.</p>
</details>
<details><summary>What did it learn?</summary>
<p>The experiment uses a classifier trained on 110 labeled verb roots and 74 labeled target roots with lexical features from WordNet. The compiler groups words that share the same decisions. OpenType substitutions read the words, combine verb and target clues and pass the result to the latent image model. The full unmodified input stays in each text element.</p>
<p>On 24 new verb families it selected 15 intended actions. Two of 24 controls also triggered pictures. It interpreted “ties a string” as guitar playing and “unhooks a fish” as fishing. These four cards are selected successes.</p></details>
<details><summary>WordNet attribution and license</summary><div class="license">{license}</div></details>
</body></html>'''
    file=folder/'Neuron-Predicates.html'
    file.write_text(page,encoding='utf8',newline='\n')
    return file

def verify_image(shot,rects,scale,folder,refs,n,name):
    count=flat=0
    for i,((text,original),field) in enumerate(zip(refs,rects)):
        target=np.array(original.meta['palette'],np.int16)[original.shape(text,n)]
        flat+=inspect(shot,field,scale,target,f'{name} step {n} panel {i}')
        count+=target.shape[0]*target.shape[1]
    return count,flat

def test(folder,engine):
    file=make(folder)
    base=Font(BASE/'Latent.ttf')
    ref=Reference(folder)
    refs=[(line(ref.text(ref(phrase)),seed,True),base) for phrase,_,_,seed in SAMPLES]
    pictures=folder/'browser'
    pictures.mkdir(exist_ok=True)
    results=[]
    if engine=='chrome':
        with browser({'java_script_enabled':False}) as (ctx,errors):
            p=ctx.new_page()
            p.set_viewport_size(dict(width=1120,height=1010))
            goto(p,file.as_uri())
            assert p.locator('script,canvas,img,video,iframe').count()==0
            for i,(phrase,_,_,seed) in enumerate(SAMPLES):
                assert p.locator('pre').nth(i).text_content()==line(phrase,seed,True)
            for n in [8,4,0]:
                p.locator('#s'+str(n)).check()
                p.wait_for_timeout(100)
                rects=[el.bounding_box() for el in p.locator('.field').all()]
                shot=Image.open(io.BytesIO(p.screenshot(path=pictures/f'chrome-{n}.png')))
                results.append(verify_image(shot,rects,1,folder,refs,n,'chrome'))
            p.locator('#raw').check()
            assert 'Plex' in p.locator('pre').first.evaluate('x=>getComputedStyle(x).fontFamily')
            phrase='a purple toad studies a chapter at night'
            p.locator('pre').first.fill(line(phrase,31,True))
            p.locator('#raw').uncheck()
            p.locator('#s8').check()
            p.wait_for_timeout(100)
            shot=Image.open(io.BytesIO(p.screenshot()))
            text=line(ref.text(ref(phrase)),31,True)
            results.append(verify_image(shot,rects[:1],1,folder,[(text,base)],8,'edited'))
            p.set_viewport_size(dict(width=390,height=844))
            p.reload()
            p.evaluate('document.fonts.ready.then(()=>true)')
            p.wait_for_timeout(140)
            assert p.evaluate('document.body.scrollWidth<=innerWidth')
            p.screenshot(path=pictures/'mobile.png',full_page=True)
            assert not errors,errors
    else:
        firecheck.out=pictures
        with firecheck.session() as f:
            f.view(1120,1010)
            f.load(file.as_uri())
            f.ready()
            assert f.js('document.scripts.length')==0
            for n in [8,4]:
                f.js(f'document.querySelector("#s{n}").click()')
                f.ready()
                rects=[f.region(f'article:nth-child({i+1}) .field') for i in range(4)]
                shot=f.capture()
                shot.save(pictures/f'firefox-{n}.png')
                results.append(verify_image(shot,rects,1,folder,refs,n,'firefox'))
    summary=dict(engine=engine,source=digest(folder/'Latent.ttf'),page=digest(file),
                 exactCenters=sum(a for a,b in results),uniformSamples=sum(b for a,b in results))
    write(pictures/(engine+'.json'),summary)
    print(file,summary,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('engine',choices=['make','chrome','firefox'])
    p.add_argument('out',nargs='?',default='pooled2')
    a=p.parse_args()
    folder=(HERE/a.out).resolve()
    assert folder.is_relative_to(HERE) and folder!=HERE
    if a.engine=='make':print(make(folder))
    else:test(folder,a.engine)
