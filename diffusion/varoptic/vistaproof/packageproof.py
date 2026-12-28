"""Make an offline, script-free specimen. No image resources or third-party dependencies."""
from vista import HERE,checked,get,save,digest,CREDITS,provenance
import re,shutil,sys
from html import escape
from test import Document
class Audit(Document):
    def __init__(self):
        super().__init__();self.thumbs=[];self.inside=False
    def handle_starttag(self,tag,attrs):
        super().handle_starttag(tag,attrs)
        if tag=='span' and dict(attrs).get('class')=='print':
            self.thumbs.append('');self.inside=True
    def handle_data(self,text):
        super().handle_data(text)
        if self.inside:self.thumbs[-1]+=text
    def handle_endtag(self,tag):
        super().handle_endtag(tag)
        if tag=='span':self.inside=False
def page(m,lines):
    choices={};screens=[];css=[];steps=[]
    for j,(row,line) in enumerate(zip(m['cases'],lines,strict=True)):
        i=row['id'];seed=row['seed'];p=escape(row['prompt']);title=escape(row['title'])
        checked=' checked' if j==0 else ''
        card=(f'<label class="tile" title="{p}, seed {seed}"><input type="radio" name="scene" id="pick-{i}"{checked}>'
               f'<span class="thumb" aria-hidden="true"><span class="print" dir="ltr" translate="no">{escape(line)}</span></span>'
               f'<span class="caption">{title}</span><span class="seed">Seed {seed}</span></label>')
        choices.setdefault(row['group'],[]).append(card)
        screens.append(f'<article id="{i}" aria-label="{p}"><div class="cap"><strong>{p}</strong><small>Seed {seed}</small></div>'
            f'<div class="screen"><pre class="print" dir="ltr" tabindex="0" spellcheck="false" translate="no" aria-label="Input for {title}">{escape(line)}</pre></div>'
            f'<div class="source"><span>{len(line):,} characters</span><a href="./inputs/{i}.txt" download>Save this line ↓</a></div></article>')
        css.append('main:has(#pick-'+i+':checked) #'+i+'{display:block}')
    groups=[f'<div class="group"><h3>{escape(group)}</h3><div class="tiles">'+'\n'.join(entries)+'</div></div>'
            for group,entries in choices.items()]
    for k in range(17):
        marked=' checked' if k==16 else ''
        steps.append(f'<label title="Step {k}"><input type="radio" name="step" id="step-{k}" value="{k}"{marked}>{k}</label>')
        css.append('.viewer:has(#step-'+str(k)+':checked){--play:'+str(k)+'}')
    template=(HERE/'proof.html').read_text(encoding='utf-8-sig')
    if len(m['title'])>5 or m['key']=='vista':
        # Longer edition names need room for an unbroken download action at 320px.
        template=template.replace('</style>',"""
header h1{letter-spacing:-.055em;font-weight:700}
header .download{white-space:nowrap}
@media(max-width:460px){
 header h1{font-size:clamp(28px,9vw,38px)}
 header .download span{display:none}
}
</style>""")
    fields=dict(TITLE=m['title'],FONT=m['fontFile'],MB=f"{m['fontBytes']/1e6:.1f}",PICKS='\n'.join(groups),
                ARTICLES='\n'.join(screens),STEPS=''.join(steps),RULES='\n'.join(css),N=len(lines),
                TRAINING='A larger diffusion model supplied examples during training. Only the smaller model runs inside this font.',
                NOISE=f"{m['tapeChars']:,}",LENGTH='short' if len(lines)<=5 else 'full')
    for key,val in fields.items():template=template.replace('@@'+key+'@@',str(val))
    return provenance(template,m['key'])
def check(out,m,lines):
    html=(out/'index.html').read_text(encoding='utf-8')
    d=Audit();d.feed(html);d.close()
    assert 'script-src \'none\'' in html
    assert re.findall(r'url\((.*?)\)',html)==['"./'+m['fontFile']+'"']
    assert not re.search(r'@@|data:|@import|https?://',html,re.I)
    assert d.steps==list(range(17)) and d.toggles==['raw']
    assert sorted(d.prompts)==sorted('pick-'+c['id'] for c in m['cases'])
    assert d.lines==lines and sorted(d.thumbs)==sorted(lines)
    assert len(d.links)==len(lines)+5 and all((out/name).is_file() for name in d.links)
    assert digest(out/m['fontFile'])==m['inputs']['Latent.ttf']
    assert (out/'inputs.txt').read_bytes()==('\n'.join(lines)+'\n').encode('ascii')
    for name in CREDITS:
        assert './'+name in d.links and digest(out/name)==m['inputs'][name]
    for c,line in zip(m['cases'],lines,strict=True):
        path='./inputs/'+c['id']+'.txt'
        assert path in d.links and (out/path).read_bytes()==line.encode('ascii')
    return dict(html=digest(out/'index.html'),ttf=digest(out/m['fontFile']),native=digest(out/'checks'/'native.json'),
             labels=len(lines),steps=17,scriptTags=0,externalAssets=0,imageTags=0,
             credits={name:digest(out/name) for name in CREDITS},inputSHA256=digest(out/'inputs.txt'))
def assemble(key):
    d,m,lines,_=checked(key)
    out=d/'plain';(out/'inputs').mkdir(exist_ok=True)
    for file in ('Latent.ttf',*CREDITS):
        target=out/(m['fontFile'] if file=='Latent.ttf' else file)
        if not target.exists() or digest(target)!=m['inputs'][file]:
            shutil.copyfile(d/file,target)
    for c,line in zip(m['cases'],lines,strict=True):
        (out/'inputs'/(c['id']+'.txt')).write_bytes(line.encode('ascii'))
    (out/'inputs.txt').write_bytes(('\n'.join(lines)+'\n').encode('ascii'))
    (out/'index.html').write_bytes(page(m,lines).encode())
    receipt=check(out,m,lines);save(out/'checks'/'page.json',receipt)
    print(out/'index.html',len(lines),'one TTF, 3 attribution files, no JS',receipt['html'][:10])
if __name__=='__main__':
    for model in sys.argv[1:]:assemble(model)

