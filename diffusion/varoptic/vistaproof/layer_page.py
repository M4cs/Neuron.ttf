"""A single literal copy of each input, with resolution selected by CSS alone."""
from layer_core import WIDTHS, paths, fingerprint, CREDITS, snapshot, digest, save, get, sha256, re
from vista import HERE,provenance
from test import Document
from html import escape
import shutil

STYLE="""
h1{font-weight:700;letter-spacing:-.055em}
h2{font-weight:700;letter-spacing:-.043em}
.file{display:none;align-items:center;gap:16px}
.file small,.file a{white-space:nowrap}
.sizes legend,.subjects legend{position:static;width:auto;height:auto;overflow:visible;clip-path:none;margin:0 0 8px;text-transform:uppercase;letter-spacing:.055em;color:var(--muted);font-size:13px}
.options{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}
.option,.scene{display:flex;border:1px solid var(--rule);border-radius:8px;background:#fffefa}
.option{align-items:center;justify-content:center;gap:10px;flex-direction:column;padding:15px 2px}
.option b,.option small,.scene small,.scene .count{font:14px/18px var(--mono);white-space:nowrap}
.option b{font-size:16px;font-weight:bold}
.option i{width:28px;height:28px;display:grid;grid-template-columns:repeat(var(--side),1fr);gap:2px;color:var(--leaf)}
.option i span{background:currentColor}
.option:hover,.scene:hover{background:#ddfbea;border-color:#3b6f56}
.option:has(:checked){background:#0e654e;border-color:#0e654e;color:white}
.option:has(:checked) small,.option:has(:checked) i{color:#cbf6de}
.subjects{margin-top:26px}
.scene{align-items:center;gap:12px;padding:16px 14px;min-height:68px;margin-bottom:8px;font-weight:600;letter-spacing:-.015em}
.scene .count{color:var(--muted)}
.scene small{margin-left:auto}
.scene:has(:checked){color:white;background:var(--ink);border-color:var(--ink)}
.scene:has(:checked) .count{color:var(--lime)}
.scene:has(:checked) small{color:#c6dfd7}
.explain{margin:16px 0 0;font-size:15px;line-height:22px;color:var(--muted);max-width:49ch}
@media(max-width:1279px){
 .option b{font-size:14px}.option small,.scene small{font-size:12px}
 .scene{padding:12px 10px;font-size:15px;gap:8px}
}
@media(max-width:960px){
 .sizes{grid-row:2}.viewer{grid-row:3}.subjects{grid-row:4;margin:0}.explain{grid-row:5;margin:0}
 .option{padding:10px 1px;gap:4px}.option i{width:17px;height:17px;gap:1px}
 .scene{min-height:50px;margin-bottom:6px}
}
@media(max-width:520px){
 .file small{display:none}.option b{font-size:13px}
 .option small{font-size:11px}.scene{font-size:14px}
}
@media(max-width:360px){.option b{font-size:12px}}
"""
def make_page(m,lines):
    base=(HERE/'proof.html').read_text(encoding='utf-8-sig')
    styles=base.split('<style>',1)[1].split('</style>',1)[0]
    styles=styles.split('\n',2)[-1].replace('font:512px/1 Neuron','font:512px/1 var(--face,Layer192)')
    title=escape(m['title']);faces=[];links=[];rules=[];buttons=[]
    for w in WIDTHS:
        r=m['tiers'][str(w)];side=r['block'];family=r['family'];filename=r['file']
        faces.append('@font-face{font-family:'+family+';src:url("./'+filename+'") format("truetype");font-display:block}')
        head='body:has(#tier-'+str(w)+':checked)'
        rules.append(head+'{--face:'+family+'}'+head+' .file'+str(w)+'{display:flex}')
        rules.append('.option:has(#tier-'+str(w)+'){--side:'+str(side)+'}')
        links.append(f'<span class="file file{w}"><small>{r["bytes"]/1e6:.1f} MB</small>'
                     f'<a class="download" href="./{filename}" download aria-label="Download the {w} by {r["height"]} font">Get the font ↓</a></span>')
        checked=' checked' if w==192 else ''
        squares='<span></span>'*(side*side)
        buttons.append(f'<label class="option"><input name="tier" type="radio" id="tier-{w}" value="{w}"{checked}>'
                f'<i aria-hidden="true">{squares}</i><b>{w} × {r["height"]}</b><small>{side} × {side} patch</small></label>')
    picks=[];figures=[];steps=[]
    for j,(row,line) in enumerate(zip(m['cases'],lines,strict=True)):
        i=row['id'];seed=row['seed'];p=escape(row['prompt']);mark=' checked' if j==0 else ''
        picks.append(f'<label class="scene"><input type="radio" name="scene" id="pick-{i}"{mark}><span class="count">0{j+1}</span>'
                     f'<span>{p}</span><small>Seed {seed}</small></label>')
        figures.append(f'<article id="{i}" aria-label="{p}"><div class="cap"><strong>{p}</strong><small>Seed {seed}</small></div>'
            f'<div class="screen"><pre class="print" dir="ltr" tabindex="0" spellcheck="false" translate="no" aria-label="Input for {p}">{escape(line)}</pre></div>'
            f'<div class="source"><span>{len(line):,} characters</span><a href="./inputs/{i}.txt" download>Save this line ↓</a></div></article>')
        rules.append('main:has(#pick-'+i+':checked) #'+i+'{display:block}')
    for t in range(17):
        marked=' checked' if t==16 else ''
        steps.append(f'<label title="Step {t}"><input type="radio" name="step" id="step-{t}" value="{t}"{marked}>{t}</label>')
        rules.append('.viewer:has(#step-'+str(t)+':checked){--play:'+str(t)+'}')
    html=base.split('<title>',1)[0]+'<title>'+title+'.ttf · One line, three resolutions</title>\n<style>\n'
    html+='\n'.join(faces)+styles.replace('@@RULES@@','\n'.join(rules))+STYLE
    if len(lines)>3:
        html+="""@media(min-width:961px){
 .subjects{margin-top:20px}.scene{padding:10px 12px;min-height:50px;margin-bottom:5px}
 .explain{margin-top:12px}
}
"""
    paired=m['key']=='harbor' and any('petControl' in c for c in m['cases'])
    if paired:
        html+="""
.subjects{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}
.subjects .scene{min-width:0;margin:0;min-height:48px;gap:5px;padding:9px 11px}
.subjects .scene:nth-of-type(n+5){grid-column:1 / -1}
.subjects .scene .count{display:none}
.scene small{white-space:nowrap}
@media(max-width:370px){.subjects .scene{padding-inline:7px}.scene small{font-size:11px}}
"""
    html+=f"""</style>
</head>
<body>
<header><h1>{title}<em>.ttf</em></h1>
<div class="info"><div><i></i>JavaScript off<br><small>Three fonts · 16 steps</small></div>{''.join(links)}</div></header>
<main>
<section class="intro">
<div class="note"><h2>One line, three resolutions.</h2>
<p>Pick a step, then change the font. Each size draws the same scene from the same line of text.</p></div>
<fieldset class="sizes"><legend>Font resolution</legend><div class="options">{''.join(buttons)}</div></fieldset>
<fieldset class="subjects"><legend>Choose a scene</legend>{''.join(picks)}</fieldset>
<p class="explain"><b>Try step 8.</b> Switch sizes halfway through. The same parts of the scene appear at every size. Each font fills them with a different amount of detail.</p>
</section>
<figure class="viewer" aria-label="{title} font proof">
{''.join(figures)}
<div class="tools">
<div class="stages" role="group" aria-label="Denoising step"><span>STEP</span>{''.join(steps)}</div>
<label class="inspect"><input type="checkbox" id="raw"><span class="text">Show text</span><span class="picture">Show picture</span></label>
</div>
</figure>
</main>
<footer><p><b>What changes?</b> All three fonts make the same 6,144 choices from a prompt and {m['tape']:,} noise characters. Each choice paints one, four or sixteen pixels using a learned patch dictionary. Select <b>Show text</b> to see the input, then click the line to select it. <br>A larger diffusion model supplied training examples. The three fonts share the smaller sampler.</p>
<div class="links"><a href="./inputs.txt" download>All inputs ↓</a><a href="./TF-FLOWERS-CREDITS.txt">TF Flowers · CC BY 2.0</a>
<a href="./COMMONS-CREDITS.txt">Commons · CC0</a><a href="./LICENSE-Metadata.txt">Metadata license</a></div></footer>
</body>
</html>
"""
    if paired:
        html=html.replace('<b>Try step 8.</b> Switch sizes halfway through. The same parts of the scene appear at every size. Each font fills them with a different amount of detail.',
            '<b>Compare the portraits.</b> Try both dog seeds or both cat seeds. The second seed changes the learned pet look and the noise. Switch sizes to keep the same input.')
        html=html.replace('A larger diffusion model supplied training examples. The three fonts share the smaller sampler.',
            'For cats and dogs, the center helps select both sides of the portrait. Training used photos and samples from a larger diffusion model offline. The three fonts share the smaller sampler.')
    return provenance(html,m['key'])
class Proof(Document):
    def __init__(self):
        super().__init__();self.tiers=[];self.defaults=[]
    def handle_starttag(self,name,attrs):
        spec=dict(attrs)
        if name=='input' and spec.get('name')=='tier':
            assert spec['type']=='radio' and set(spec)<=set(('type','name','id','value','checked'))
            self.tiers.append(int(spec['value']))
            if 'checked' in spec:self.defaults.append(self.tiers[-1])
        else:super().handle_starttag(name,attrs)
def validation(html,m,lines):
    doc=Proof();doc.feed(html);doc.close()
    assert 'script-src \'none\'' in html and not re.search('data:|@@|@import|https?://',html,re.I)
    assert doc.tiers==list(WIDTHS) and doc.defaults==[192]
    assert doc.lines==lines and all(html.count(escape(s))==1 for s in lines)
    assert doc.prompts==['pick-'+c['id'] for c in m['cases']]
    assert doc.toggles==['raw'] and doc.steps==list(range(17))
    files=['./'+m['tiers'][str(w)]['file'] for w in WIDTHS]
    assert re.findall(r'url\("(.*?)"\)',html)==files
    assert doc.links==files+['./inputs/'+c['id']+'.txt' for c in m['cases']]+['./inputs.txt']+['./'+s for s in CREDITS]
    return doc
def validate(out,m,lines):
    src,path=paths(m['key']);assert out==path
    html=(out/'index.html').read_text(encoding='utf-8')
    assert html==make_page(m,lines)
    doc=validation(html,m,lines)
    assert all((out/a).is_file() for a in doc.links)
    assert digest(out/'inputs.txt')==m['input']
    assert (out/'inputs.txt').read_bytes()==('\n'.join(lines)+'\n').encode('ascii')
    for c,line in zip(m['cases'],lines,strict=True):
        assert digest(out/'inputs'/(c['id']+'.txt'))==c['sha256']==sha256(line.encode('ascii')).hexdigest()
    for w in WIDTHS:
        t=m['tiers'][str(w)]
        assert digest(out/t['file'])==t['ttf']==digest(src[w]/'Latent.ttf')
    for c in CREDITS:assert digest(out/c)==m['base'][c]==digest(src[192]/c)
    return dict(key=m['key'],page=digest(out/'index.html'),input=m['input'],native=digest(out/'checks/native.json'),
                fonts={k:v['ttf'] for k,v in m['tiers'].items()},credits={c:m['base'][c] for c in CREDITS})
def build(out,m,lines):
    src,dest=paths(m['key']);assert out==dest
    (out/'inputs').mkdir(exist_ok=True)
    for w in WIDTHS:
        path=out/m['tiers'][str(w)]['file']
        if not path.exists() or digest(path)!=m['tiers'][str(w)]['ttf']:
            shutil.copyfile(src[w]/'Latent.ttf',path)
    for c in CREDITS:
        path=out/c
        if not path.exists() or digest(path)!=m['base'][c]:shutil.copyfile(src[192]/c,path)
    for c,line in zip(m['cases'],lines,strict=True):
        (out/'inputs'/(c['id']+'.txt')).write_bytes(line.encode('ascii'))
    (out/'inputs.txt').write_bytes(('\n'.join(lines)+'\n').encode('ascii'))
    (out/'index.html').write_bytes(make_page(m,lines).encode())
    proof=validate(out,m,lines)
    save(out/'checks'/'package.json',proof)
    print(out/'index.html',proof['page'][:12],'one copy of each line, three TTFs, zero scripts',flush=True)
    return proof

