"""Generate the portable, relative-path proof using the shared plain-text template."""
import json,re,shutil
from html import escape
from hashlib import sha256
from pathlib import Path
from native import BASE,bank,digest,save,cases_from,family
from test import Document
CREDITS='TF-FLOWERS-CREDITS.txt'
def unchanged_copy(source,destination):
    if not destination.exists() or digest(source)!=digest(destination):
        shutil.copyfile(source,destination)
    assert digest(source)==digest(destination)
def render(stamp,lines):
    model=stamp['model']
    cases=cases_from(stamp)
    label=family(model)
    title=model[0].upper()+model[1:]
    steps=stamp['steps']
    root=BASE/'varplain'
    template=(root/'proof.html').read_text(encoding='utf-8')
    def swap(a,b):
        nonlocal template
        if a not in template:raise ValueError('Plain template changed, missing '+a)
        template=template.replace(a,b)
    swap('Neuron.ttf · No JavaScript',title+'.ttf · Neuron · No JavaScript')
    swap('<h1>Neuron<em>.ttf</em></h1>','<h1>'+title+'<em>.ttf</em></h1>')
    swap('./Neuron.ttf','./'+label+'.ttf')
    studio=label in ('Studio','Lens')
    swap('It’s literally a font.','A scene in a line of text.' if studio else 'A flower in a line of text.')
    swap('Choose a scene, then switch to plain text. The picture and the letters are the same line in two different fonts.',
         'The font builds a scene from six overlapping bands and refines it in 16 steps. Switch to plain text to see the prompt and noise.'
         if studio else 'Pick a flower and a step. Switch to plain text to see the prompt and noise that the font turns into this picture.')
    swap('Choose a scene','Choose a prompt')
    swap('Neuron font proof','Neuron '+title+' font proof')
    original=template.split('<footer><p>',1)[1].split('</p>',1)[0]
    if studio:
        copy=f'<b>How it works.</b> A GPU diffusion model trained on TF Flowers produced examples for {label}. The font runs the smaller model that learned from those examples.'
    else:
        copy='<b>Try it.</b> Pick a step from 0 to @@COUNT@@. The line carries a prompt, a <b>|</b> separator and @@NOISE@@ noise characters. Show plain text and click the line to select it.<br>Trained on TF Flowers.'
    swap(original,copy+' <a href="./'+CREDITS+'">Photographers and CC BY 2.0 credits</a>.')
    if len(cases)==3:swap('All six inputs','All three inputs')
    swap('--orange:#ff5729','--orange:#72dfab')
    swap('color:#f34d22','color:#08775e')
    swap('color:#ff8254','color:#72dfab')
    swap('color:#d03a0e','color:#08775e')
    swap('background:#ffddca;border-color:#ddaa8c','background:#d7f6e5;border-color:#8cc7aa')
    swap('background:#ff8058','background:#a8f2cd')
    swap('background:#fff6de','background:#ddfbea')
    extra="""
.stages{display:grid;flex:1;grid-template-columns:repeat(9,minmax(0,1fr));min-width:0}
.stages>span{display:grid;place-items:center;font-size:12px;min-width:0;margin:0}
.stages label{min-width:0}
footer p{max-width:104ch}footer p a{white-space:normal}
body{padding-bottom:18px}
@media(max-width:645px){.stages>span{font-size:11px}.stages{width:100%}}
"""
    swap('</style>',extra+'</style>')
    prompts=[];screens=[];styles=[];stages=[]
    for i,((name,prompt,seed),text) in enumerate(zip(cases,lines)):
        checked=' checked' if i==0 else ''
        prompts.append(f'<label class="sample"><input type="radio" name="scene" id="pick-{name}"{checked}><span class="num">{i+1:02}</span><span>{escape(prompt)}</span></label>')
        screens.append(f'<article id="{name}" aria-label="{escape(prompt)}"><div class="cap"><strong>{escape(prompt)}</strong><small>Seed {seed}</small></div>'
                 f'<div class="screen"><pre dir="ltr" translate="no" tabindex="0" spellcheck="false" aria-label="Input for {name}">{escape(text)}</pre></div>'
                 f'<div class="source"><span>{len(text):,} characters</span><a download href="./inputs/{name}.txt">Save this line ↓</a></div></article>')
        styles.append('main:has(#pick-'+name+':checked) #'+name+'{display:block}')
    for k in range(steps+1):
        checked=' checked' if k==steps else ''
        stages.append(f'<label title="Step {k}"><input type="radio" name="step" id="step-{k}" value="{k}"{checked}>{k}</label>')
        styles.append('.viewer:has(#step-'+str(k)+':checked){--play:'+str(k)+'}')
    fields=dict(PROMPTS='\n'.join(prompts),SCREENS='\n'.join(screens),STAGES=''.join(stages),RULES='\n'.join(styles),
              WIDTH=stamp['width'],HEIGHT=stamp['height'],COUNT=steps,NOISE=f"{stamp['noiseCharacters']:,}",
              MB=f"{stamp['ttfBytes']/1e6:.1f}",COLUMNS=9)
    for k,v in fields.items():template=template.replace('@@'+k+'@@',str(v))
    assert '@@' not in template
    return template
def check(folder,stamp,lines):
    cases=cases_from(stamp)
    filename=family(stamp['model'])+'.ttf'
    html=(folder/'index.html').read_text(encoding='utf-8')
    doc=Document();doc.feed(html);doc.close()
    assert re.findall(r'url\((.*?)\)',html)==['"./'+filename+'"']
    assert "script-src 'none'" in html and 'data:' not in html and '@@' not in html
    assert not re.search(r'@import|https?://',html,re.I)
    assert doc.steps==list(range(stamp['steps']+1)) and doc.toggles==['raw']
    assert doc.prompts==['pick-'+x[0] for x in cases] and doc.lines==lines
    assert doc.links==['./'+filename]+['./inputs/'+x[0]+'.txt' for x in cases]+['./'+CREDITS,'./inputs.txt']
    assert all((folder/link).is_file() for link in doc.links)
    assert digest(folder/filename)==stamp['ttf']
    assert digest(folder/CREDITS)==stamp['credits']
    assert (folder/'inputs.txt').read_bytes()==('\n'.join(lines)+'\n').encode('ascii')
    assert digest(folder/'inputs.txt')==stamp['input']
    assert digest(folder/'index.html')==stamp['page']
    for i,((name,prompt,seed),text) in enumerate(zip(cases,doc.lines)):
        assert text.startswith(prompt+'|') and text.endswith('.')
        assert (folder/'inputs'/(name+'.txt')).read_bytes()==text.encode('ascii')
        row=stamp['cases'][i]
        assert row['caption']==prompt and row['seed']==seed and row['scene']==name
        assert row['inputSHA256']==sha256(text.encode('ascii')).hexdigest()
    print('Portable page checked, one unchanged relative TTF,',len(cases),'exact lines, all stages and credits',flush=True)
def build(stamp,lines):
    model=bank(stamp['model'])
    folder=model/'plain'
    inputs=folder/'inputs'
    inputs.mkdir(parents=True,exist_ok=True)
    unchanged_copy(model/'Latent.ttf',folder/(family(stamp['model'])+'.ttf'))
    unchanged_copy(model/CREDITS,folder/CREDITS)
    for (name,_,_),text in zip(cases_from(stamp),lines):
        (inputs/(name+'.txt')).write_bytes(text.encode('ascii'))
    (folder/'inputs.txt').write_bytes(('\n'.join(lines)+'\n').encode('ascii'))
    (folder/'index.html').write_bytes(render(stamp,lines).encode('utf-8'))
    stamp['page']=digest(folder/'index.html')
    check(folder,stamp,lines)
    save(folder/'checks/package.json',stamp)
    return folder

