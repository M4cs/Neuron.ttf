"""Check the full 16-bit color readout and independent GSUB trace before packaging."""
from pathlib import Path
from hashlib import sha256
import os,sys,time,re,json,argparse
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import uharfbuzz as hb
HERE=Path(__file__).resolve().parent
BASE=HERE.parents[1]
sys.path.insert(0,str(BASE/'varplain'))
sys.path.insert(0,str(BASE/'varphoto'))
from numerical import Iris,PH
CREDITS=('TF-FLOWERS-CREDITS.txt','COMMONS-CREDITS.txt','LICENSE-Metadata.txt')
def provenance(html,key):
    if key=='harbor':
        return html.replace('Commons · CC0','Commons · CC0 via PD12M').replace(
            'characters of seeded noise.', 'characters of seeded noise followed by a period.').replace(
            'A larger diffusion model supplied examples during training. Only the smaller model runs inside this font.',
            'For cats and dogs, the center of the portrait helps choose both sides. '
            'Each starting composition has two learned pet looks. A larger model supplied samples during offline '
            'training alongside photos from both rounds. Only the smaller sampler runs in the font.')
    if key!='solis':return html
    earlier='Commons · CC0'
    assert earlier in html
    return html.replace(earlier,'Commons · CC0 via PD12M').replace('</p>\n<div class="links">',
        ' Solis keeps 14 subject families from Vista and updates cats, dogs, cars, birds and butterflies. '
        'Training used photos and samples from a larger model offline. The credits cover both training rounds.'
        '</p>\n<div class="links">').replace(
        'A larger diffusion model supplied examples during training. Only the smaller model runs inside this font.',
        'Only the smaller sampler runs inside the font.').replace(
        'A larger diffusion model supplied training examples. The three fonts share the smaller sampler.',
        'The three fonts share the same small sampler.').replace(
        'characters of seeded noise.', 'characters of seeded noise followed by a period.')
GROUPS={'Flowers':'daisy,dandelion,rose,sunflower,tulip','Animals':'red panda,cat,dog,bird,butterfly',
        'Transport':'train,car,airplane,ship','Landscapes':'waterfall,mountain,forest,beach,sunset'}
CARRY=[('a rose',1),('a daisy',2),('a sunflower',1),('a tulip',2),('a dandelion',2)]
get=lambda p:json.loads(Path(p).read_bytes())
digest=lambda p:sha256(Path(p).read_bytes()).hexdigest()
def save(p,data):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode())
def root(key):
    assert re.fullmatch('[a-z][a-z0-9-]{0,38}',key)
    d=PH/'lumen'/key
    assert d.resolve().parent==(PH/'lumen').resolve() and (d/'Latent.ttf').is_file()
    assert not (d/'plain').is_symlink()
    return d
def selection(d):
    prior=get(d/'prior.json'); prompts=prior['prompts']; words=prior['ring']['words']
    def label(p):return next(words[w] for w in p.split() if w in words)
    names={label(p):re.sub('^an? ','',p) for p in prompts}
    if (d/'cards.json').is_file():cards=get(d/'cards.json')
    elif (d/'picks.json').is_file():cards=get(d/'picks.json')
    elif d.name=='carry':cards=CARRY
    else:cards=[]
    out=[]; used=set()
    for raw in list(cards)+[(p,0) for p in prompts]:
        c=raw if isinstance(raw,dict) else dict(prompt=raw[0],seed=raw[1])
        p=c['prompt']; seed=c['seed']; i=label(p); noun=names[i]
        if i in used:continue
        assert re.fullmatch('[a-z ]+',p) and 0<=seed<=0xffffffff and isinstance(seed,int)
        used.add(i)
        group=next((g for g,v in GROUPS.items() if noun in v.split(',')),'More')
        out.append(dict(id='p'+str(i),label=i,title=c.get('title',noun.capitalize()),prompt=p,seed=seed,group=c.get('group',group)))
    assert len(out)==len(prompts)==len(set(words.values()))
    return out
def snapshot(d):
    files=['Latent.ttf','LatentTrace.ttf','Latent.json','decoder.u16','prior.json','direction.u16','world.u16',
           'clusters.u16','transition.u16',*CREDITS]
    if (d/'cards.json').exists():files.append('cards.json')
    elif (d/'picks.json').exists():files.append('picks.json')
    return {n:digest(d/n) for n in files}
def review(out,cases,rgb,caption):
    n=len(cases);cols=min(5,n);w,h=272,212
    sheet=Image.new('RGB',(cols*w+16,100+h*((n+cols-1)//cols)),'#122a2b')
    draw=ImageDraw.Draw(sheet)
    def put(x,y,msg,size,accent=False):
        font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',size)
        draw.text((x,y),msg,'#8fe8bf' if accent else '#fbf7ea',font=font)
    put(16,14,caption+'    /    192 × 128     ·     PLAY 16     ·     shaped TTF',22)
    for i,c in enumerate(cases):
        x,y=16+w*(i%cols),60+h*(i//cols)
        sheet.paste(Image.fromarray(rgb[i,-1]).resize((255,170),Image.Resampling.NEAREST),(x,y))
        put(x,y+176,c['prompt']+'   /   '+str(c['seed']),15)
    put(16,sheet.height-27,'Training sources   ·   TF Flowers CC BY 2.0   /   Commons CC0 via PD12M   ·   See adjacent attribution files.',13,True)
    sheet.save(out/'review.png')
def solve(key):
    start=time.perf_counter()
    d=root(key);checks=d/'plain'/'checks';checks.mkdir(parents=True,exist_ok=True)
    hashes=snapshot(d);cases=selection(d)
    m=Iris('lumen/'+key,trace=True)
    z=m.meta
    assert (z['width'],z['height'],z['T'],z['N'],z['inkBits'],z['paletteEntries'])==(192,128,16,6144,16,4096)
    assert m.palette.shape==(4096,3)
    assert m.font.book.dtype==np.uint16
    book=np.fromfile(d/'decoder.u16','<u2').reshape(z['K'],4)
    assert np.array_equal(m.font.book[:-1],book) and np.all(m.font.book[-1]==4095)
    rgb=np.empty((len(cases),17,128,192,3),np.uint8);lines=[]
    for i,c in enumerate(cases):
        line=m.text(c['prompt'],c['seed']);lines.append(line)
        c.update(chars=len(line),sha256=sha256(line.encode('ascii')).hexdigest(),indices=[],rgb=[],trace=[])
        for t,(grid,expected) in enumerate(m.sample(line)):
            buf=hb.Buffer();buf.add_str(line);buf.guess_segment_properties()
            m.trace.set_variations({'PLAY':t});hb.shape(m.trace,buf)
            ids=np.array([q.codepoint for q in buf.glyph_infos],np.int32)
            assert ids.shape==(m.n+1,) and ids[-1]==m.meta['end']
            assert np.array_equal(m.symbols[grid.ravel()],ids[:-1]),(c['id'],t,'trace')
            actual=m.font.shape(line,t)
            assert actual.dtype==np.uint16 and np.array_equal(actual,expected),(c['id'],t,'COLR indices')
            assert np.count_nonzero(actual==4095)==4*np.count_nonzero(grid==m.mask)
            rgb[i,t]=m.palette[actual]
            c['trace'].append(sha256(grid.astype('<u2')).hexdigest())
            c['indices'].append(sha256(actual.astype('<u2')).hexdigest())
            c['rgb'].append(sha256(rgb[i,t]).hexdigest())
        assert len(set(c['rgb']))==17 and m.choices['label']==c['label']
        assert (actual>255).any() and not (actual==4095).any()
        c['choices']=m.choices
        c['finalColors']=len(np.unique(actual))
        print(key,i+1,'/',len(cases),c['prompt'],c['seed'],c['finalColors'],'colors',flush=True)
    assert hashes==snapshot(d)
    stamp=dict(key=key,title=key.capitalize(),fontFile=key.capitalize()+'.ttf',fontBytes=(d/'Latent.ttf').stat().st_size,
               inputs=hashes,cases=cases,steps=16,width=192,height=128,inkBits=16,paletteEntries=4096,
               tapeChars=z['N']*2+z['prefix'],frames=len(cases)*17,sites=len(cases)*17*6144,
               pixels=len(cases)*17*128*192,medianHBms=round(float(np.median(m.font.times)),3),
               nativeSeconds=round(time.perf_counter()-start,2))
    review(checks,cases,rgb,stamp['title']+'.ttf')
    np.save(checks/'expected.npy',rgb,allow_pickle=False)
    (checks/'lines.txt').write_bytes(('\n'.join(lines)+'\n').encode('ascii'))
    save(checks/'native.json',stamp)
    print(key,stamp['frames'],'frames',stamp['nativeSeconds'],'seconds',stamp['medianHBms'],'ms median',flush=True)
def checked(key):
    d=root(key);checks=d/'plain'/'checks';m=get(checks/'native.json')
    assert m['key']==key and m['inputs']==snapshot(d),'Sources changed. Re-run vista.py first.'
    lines=(checks/'lines.txt').read_bytes().decode('ascii').splitlines()
    images=np.load(checks/'expected.npy',allow_pickle=False)
    assert images.shape==(len(lines),17,128,192,3)
    for c,l,frames in zip(m['cases'],lines,images,strict=True):
        assert c['sha256']==sha256(l.encode()).hexdigest()
        assert c['rgb']==[sha256(f).hexdigest() for f in frames]
    return d,m,lines,images
if __name__=='__main__':
    for model in sys.argv[1:]:solve(model)

