"""Single text node per scene. Two CSS choices select the font and PLAY coordinate."""
from tier_native import *
import re
from package import render,Document,CREDITS
def source(stamp,lines):
    html=render(stamp,lines)
    def swap(old,new):
        nonlocal html
        if old not in html: raise ValueError('Template changed at '+old[:58])
        html=html.replace(old,new)
    faces=[];rules=[];links=[];buttons=[]
    for w in SOURCE:
        name=LABELS[w]
        path=NAMES[w]
        info=stamp['tiers'][str(w)]
        faces.append('@font-face{font-family:'+name+';src:url("./'+path+'") format("truetype");font-display:block}')
        selector='body:has(#tier-'+str(w)+':checked)'
        rules.append(selector+'{--lens:'+name+'}'+selector+' .file'+str(w)+'{display:flex}')
        links.append(f'<span class="file file{w}"><small>{info["fontBytes"]/1e6:.1f} MB</small>'
                     f'<a download class="download" href="./{path}" aria-label="Download {info["width"]} by {info["height"]} font">Get the font ↓</a></span>')
        checked=' checked' if w==192 else ''
        unit=w//96
        buttons.append(f'<label class="tier"><input name="tier" type="radio" id="tier-{w}" value="{w}"{checked}>'
                 f'<b>{w} × {info["height"]}</b><small>{unit} × {unit} patch</small></label>')
    swap('@font-face{font-family:Neuron;src:url("./Lens.ttf") format("truetype");font-display:block}','\n'.join(faces))
    swap('Lens.ttf · Neuron · No JavaScript','Lens.ttf · Neuron · Three resolutions')
    swap('font:512px/1 Neuron','font:512px/1 var(--lens,Lens192)')
    swap('A scene in a line of text.','One line, three resolutions.')
    swap('The font builds a scene from six overlapping bands and refines it in 16 steps. Switch to plain text to see the prompt and noise.',
        'Change the font while keeping the text and step fixed. Each font makes the same 6,144 choices and draws a different number of pixels per choice.')
    first=html.index('<div class="info">')
    end=html.index('</header>',first)
    html=html[:first]+'<div class="info"><span class="offline"><i></i>NO JAVASCRIPT</span>'+''.join(links)+'</div>\n'+html[end:]
    swap('<fieldset><legend>Choose a prompt</legend>',
        '<fieldset class="sizes"><legend>Font resolution</legend><div class="tier-row">'+''.join(buttons)+'</div></fieldset>\n'
        '<fieldset class="prompts"><legend>Choose a prompt</legend>')
    for index,(name,prompt,seed) in enumerate(cases()):
        swap(f'<span class="num">{index+1:02}</span><span>{prompt}</span></label>',
             f'<span class="num">{index+1:02}</span><span>{prompt}</span><small>Seed {seed}</small></label>')
    swap('<b>How it works.</b> A GPU diffusion model trained on TF Flowers produced examples for Lens. The font runs the smaller model that learned from those examples.',
         '<b>Inside Lens.</b> A smaller model learned from a GPU diffusion teacher trained on TF Flowers. All three fonts share the same sampler. Only their output patches differ.')
    extra="""
.file{display:none;align-items:center;gap:16px}
.sizes legend{line-height:18px}
.offline{display:flex;align-items:center;gap:6px;font-size:13px}
.tier-row{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}
.tier{display:grid;justify-items:center;gap:4px;border:1px solid #a9b6ac;border-radius:8px;background:#fffefa;padding:14px 1px 12px}
.tier b,.tier small,.sample small{font:13px/18px var(--mono);white-space:nowrap;letter-spacing:0}
.tier b{font-weight:bold;font-size:15px}
.tier:hover{background:#ddfbea;border-color:#3b6f56}
.tier:has(input:checked){background:#0e654e;border-color:#0e654e;color:#fff}
.tier:has(input:checked) small{color:#cbf6de}
.prompts{margin-top:28px}
.sample small{margin-left:auto}
.sample:has(input:checked) small{color:#abbecf}
@media(max-width:1110px){.tier b{font-size:13px}.tier small{font-size:12px}}
@media(max-width:900px){
 .sizes{grid-row:2}.viewer{grid-row:3}.prompts{grid-row:4;margin:0}
 .list{grid-template-columns:repeat(3,minmax(0,1fr))}
 .sample{flex-wrap:wrap;gap:6px 10px}
 .tier{padding:9px 1px;gap:2px}
}
@media(max-width:697px){.list{grid-template-columns:1fr}.offline{display:none}}
@media(max-width:426px){.file small{display:none}.tier b{font-size:13px}.tier small{font-size:11px}}
"""
    swap('</style>','\n'.join(rules)+extra+'</style>')
    return html
class TierDocument(Document):
    def __init__(self):
        super().__init__();self.res=[];self.defaults=[]
    def handle_starttag(self,name,attrs):
        spec=dict(attrs)
        if name=='input' and spec.get('name')=='tier':
            assert spec['type']=='radio' and all(not k.startswith('on') for k in spec)
            self.res.append(int(spec['value']))
            if 'checked' in spec:self.defaults.append(self.res[-1])
        else:super().handle_starttag(name,attrs)
def check_page(stamp,lines):
    file=ART/'index.html'
    doc=TierDocument()
    html=file.read_text(encoding='utf-8')
    doc.feed(html);doc.close()
    assert 'data:' not in html and 'script-src \'none\'' in html and '@@' not in html
    assert not re.search(r'@import|https?://',html,re.I)
    assert doc.res==list(SOURCE) and doc.defaults==[192]
    assert doc.prompts==['pick-'+n for n,_,_ in cases()] and doc.toggles==['raw']
    assert doc.steps==list(range(17)) and doc.lines==lines
    assert re.findall(r'url\("(.*?)"\)',html)==['./'+n for n in NAMES.values()]
    assert doc.links==['./'+n for n in NAMES.values()]+['./inputs/'+n+'.txt' for n,_,_ in cases()]+['./'+CREDITS,'./inputs.txt']
    assert digest(file)==stamp['page'] and digest(ART/'inputs.txt')==stamp['input']
    for row,text in zip(stamp['cases'],lines):
        assert sha256(text.encode()).hexdigest()==row['inputSHA256']
        assert (ART/'inputs'/(row['scene']+'.txt')).read_bytes()==text.encode('ascii')
    for w,d in SOURCE.items():
        assert digest(ART/NAMES[w])==digest(d/'Latent.ttf')==stamp['tiers'][str(w)]['ttf']
        assert digest(ART/CREDITS)==stamp['tiers'][str(w)]['credits']
def build(stamp,lines):
    (ART/'inputs').mkdir(exist_ok=True,parents=True)
    for w,d in SOURCE.items():unchanged_copy(d/'Latent.ttf',ART/NAMES[w])
    unchanged_copy(PH/'lens'/CREDITS,ART/CREDITS)
    for row,text in zip(stamp['cases'],lines):
        (ART/'inputs'/(row['scene']+'.txt')).write_bytes(text.encode('ascii'))
    (ART/'inputs.txt').write_bytes(('\n'.join(lines)+'\n').encode('ascii'))
    (ART/'index.html').write_bytes(source(stamp,lines).encode())
    stamp['page']=digest(ART/'index.html')
    check_page(stamp,lines)
    save(RUNS/'package.json',stamp)
    print('Ready',ART/'index.html',flush=True)
if __name__=='__main__':
    stamp=get(RUNS/'native.json')
    lines=[(PH/'lens'/'plain/inputs'/(name+'.txt')).read_bytes().decode('ascii') for name,_,_ in cases()]
    build(stamp,lines)

