"""Build an offline OpenType proof from any compatible Latent.ttf export, stdlib only."""
from pathlib import Path
from html import escape
from argparse import ArgumentParser
from hashlib import sha256,shake_256
from shutil import copyfile
import json,os,re
ROOT=Path(__file__).resolve().parent
MODELS=ROOT.parent/'latent/detail'
SAMPLES=[
 ('pelican','a pelican riding a bicycle in a rainbow valley',0),
 ('dog','a dog driving a car in the forest',1),
 ('toad','a blue toad riding a motorcycle through tokyo',1),
 ('fox','a fox running in a meadow',1),
 ('owl','an owl in flight above a rainy harbor',3),
 ('castle','a floating medieval castle',4)
]
TRAIL=[
 ('wizard','a wizard eating a blackberry',107),
 ('cat','a cat throwing three balls',107),
 ('pelican','a pelican riding a bicycle in a rainbow valley',0),
 ('rabbit','a rabbit riding a unicorn',3),
 ('fox','a fox reading a book',107),
 ('toad','a blue toad driving a car',1)
]
CASES={'student':SAMPLES,'trail':TRAIL}

def add_cases(cli):
    cli.add_argument('--cases',choices=tuple(CASES),default='student',help='Six prompt and seed pairs, independent of the font path')

def targets(args):
    """Keep Trail outputs, evidence and browser profiles separate from the Student proof."""
    trail=args.cases=='trail'
    model=args.model or ('vartrail' if trail else 'varstudent')
    fallback='E:/Glyphs/Neuron-Research/plain' if os.name=='nt' else Path.home()/'.cache/glyphs/plain'
    home=Path(os.environ.get('VARPLAIN_ROOT',fallback)).expanduser().resolve()
    if args.out is None:args.out=home/Path(model).name if trail else ROOT/'out'
    if hasattr(args,'save'):
        if args.save is None:args.save=home/'_checks'/Path(model).name if trail else ROOT/'evidence'
        if trail and args.browser:
            profiles=home/'_profiles'
            profiles.mkdir(parents=True,exist_ok=True)
            for key in ('TEMP','TMP','TMPDIR','VARPLAIN_PROFILES'):os.environ[key]=str(profiles)
    return model

def model_path(key):
    p=Path(key).expanduser()
    return (p if p.is_dir() else MODELS/p).resolve()

def digest(path):
    h=sha256()
    with path.open('rb') as f:
        for part in iter(lambda:f.read(1048576),b''):h.update(part)
    return h.hexdigest()

def line(meta,caption,seed):
    """The deterministic input producer used by latent/infer.py. No sampling or pixels."""
    count,abc=2*meta['N']+1,meta['alphabet']
    if len(abc)!=32 or not re.fullmatch('[A-Z2-7]{32}',abc):raise ValueError('Unexpected input alphabet')
    if meta.get('structural'):
        value=seed^0xa5366b4d
        noise=[]
        for i in range(count+4):
            value^=(value<<13)&0xffffffff
            value^=value>>17
            value^=(value<<5)&0xffffffff
            if i>=4:noise.append(abc[seed&31 if i==4 else value>>27])
    else:
        tape=shake_256(('Neuron / token schedule / '+str(seed)).encode()).digest(count)
        noise=[abc[n%32] for n in tape]
    return caption+'|'+''.join(noise)+'.'

def build(key,folder,samples=SAMPLES):
    model=model_path(key)
    font=model/'Latent.ttf'
    m=json.loads((model/'Latent.json').read_bytes())
    w,h,t=m['width'],m['height'],m['T']
    if not font.is_file() or not 1<=t<=64 or w*2!=h*3:raise ValueError('Expected a 3:2 Latent.ttf model with a PLAY axis')
    out=Path(folder).expanduser().resolve()
    if out==model:raise ValueError('Use a separate output folder')
    assets=out/'inputs'
    assets.mkdir(parents=True,exist_ok=True)
    target=out/'Neuron.ttf'
    if not target.exists() or digest(target)!=digest(font):copyfile(font,target)
    prompts=[];screens=[];style=[];tapes=[];stages=[]
    for i,(name,caption,seed) in enumerate(samples):
        text=line(m,caption,seed)
        tapes.append(text)
        (assets/(name+'.txt')).write_bytes(text.encode('ascii'))
        checked=' checked' if i==0 else ''
        prompts.append(f'<label class="sample"><input type="radio" name="scene" id="pick-{name}"{checked}><span class="num">{i+1:02}</span><span>{escape(caption)}</span></label>')
        screens.append(f'<article id="{name}" aria-label="{escape(caption)}"><div class="cap"><strong>{escape(caption)}</strong><small>Seed {seed}</small></div>'
                       f'<div class="screen"><pre dir="ltr" translate="no" tabindex="0" spellcheck="false" aria-label="Input for {name}">{escape(text)}</pre></div>'
                       f'<div class="source"><span>{len(text):,} characters</span><a download href="./inputs/{name}.txt">Save this line ↓</a></div></article>')
        style.append('main:has(#pick-'+name+':checked) #'+name+'{display:block}')
    (out/'inputs.txt').write_bytes(('\n'.join(tapes)+'\n').encode('ascii'))
    for i in range(t+1):
        checked=' checked' if i==t else ''
        stages.append(f'<label title="Step {i}"><input type="radio" name="step" id="step-{i}" value="{i}"{checked}>{i}</label>')
        style.append('.viewer:has(#step-'+str(i)+':checked){--play:'+str(i)+'}')
    substitutions=dict(PROMPTS='\n'.join(prompts),SCREENS='\n'.join(screens),STAGES=''.join(stages),RULES='\n'.join(style),
        WIDTH=str(w),HEIGHT=str(h),COUNT=str(t),NOISE=f"{m['N']*2+1:,}",MB=f'{target.stat().st_size/1e6:.1f}',COLUMNS=str(min(t+1,10)))
    page=(ROOT/'proof.html').read_text(encoding='utf8')
    for tag,content in substitutions.items():page=page.replace('@@'+tag+'@@',content)
    if '@@' in page or re.search(r'<(?:script|canvas|img|video|iframe|svg|object|embed)\b',page,re.I):
        raise ValueError('Unexpected proof element or unfilled placeholder')
    dst=out/'index.html'
    dst.write_bytes(page.encode('utf8'))
    print('Prepared',dst,'with',len(tapes),'full input lines',t+1,'positions and',target.stat().st_size,'font bytes.',flush=True)
    return dst
if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('--model',help='Model name under latent/detail, or a path containing Latent.json and Latent.ttf')
    cli.add_argument('--out',type=Path)
    add_cases(cli)
    a=cli.parse_args();model=targets(a)
    build(model,a.out,CASES[a.cases])
