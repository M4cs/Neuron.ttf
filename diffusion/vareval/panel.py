"""Frozen caption, noise and seed schedule for matched Neuron runs."""
import os
for key in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[key]='1'
from pathlib import Path
import hashlib, json, sys
import numpy as np
from PIL import Image, ImageFont, ImageDraw
HERE=Path(__file__).resolve().parent
LAT=HERE.parent/'latent'
BASE=LAT/'detail/unified'
sys.path[:0]=[str(LAT),str(HERE.parent/'latentweb')]
from tape import tape
from grammar import Parse
from overgrammar import select
from check import Font
from infer import Sampler
PROMPTS=[
 'a robot riding a motorcycle through the mountains',
 'a purple rabbit riding a motorbike through the mountains at sunset',
 'a blue fox fishing beside a city canal at dawn',
 'a blue toad driving a car beneath a cherry blossom tree at sunset',
 'a golden cat playing the piano beside a pine forest lake at dawn']
NAMES=['robot','rabbit','fox','toad','cat']
SEEDS=list(range(16))
SHA='a26a4e2e14fcd364f3b882c872a000aa7214cc2bde3c68a5f76e720c9bd8ee45'
def digest(b):return hashlib.sha256(b).hexdigest()
def get(f):return json.loads(Path(f).read_bytes())
def save(f,data):
    f.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8',newline='\n')
def freeze():
    assert digest((BASE/'Latent.ttf').read_bytes())==SHA
    g=get(BASE/'Latent.json')['composition']
    parser=Parse(g)
    split=get(LAT/'detail/unibank/split.json')['excluded']
    prompts=[]
    for key,text in zip(NAMES,PROMPTS):
        i,j=parser(text)
        v=j%len(g['settings'])
        h=g['subjects'][i];p=g['settings'][v]
        prompts.append(dict(name=key,prompt=text,subject=i,place=v,actionWorld=j,canonical=h['phrase']+' '+p['phrase'],
            tripleExcluded=[h['actor'],h['action'],p['setting']] in split,
            meaning={k:v for r in [h,p] for k,v in r.items() if k in ['actor','action','color','setting','view','light']}))
    noise=[tape(s,True) for s in SEEDS]
    assert all(len(s)==3073 for s in noise)
    data=dict(version='matched-1',baseline='detail/unified',ttf=SHA,activeStep=8,prompts=prompts,seeds=SEEDS,tapes=noise,
              tapeSha256=[digest(s.encode()) for s in noise])
    path=HERE/'panel.json'
    if path.exists():assert get(path)==data,'Frozen panel mismatch'
    else:save(path,data)
    return data
def font(sz,strong=False,mono=False):
    name=('consolab' if strong else 'consola') if mono else ('segoeuib' if strong else 'segoeui')
    try:return ImageFont.truetype(name+'.ttf',sz)
    except OSError:return ImageFont.load_default(size=sz)
def grid(dest,prompt,rasters,label,scale=2,marks=None):
    assert len(rasters)==16
    h,w=rasters.shape[1:3]
    w*=scale;h*=scale
    margin=32;gap=12;line=34
    width=w*4+gap*3+2*margin;height=110+4*(h+line)+gap*3+20
    sheet=Image.new('RGB',(width,height),'#f7f5ee')
    d=ImageDraw.Draw(sheet)
    d.rectangle((margin,27,margin+11,38),fill='#ff5829')
    d.text((margin+22,21),'NEURON.TTF   /   '+label.upper(),font=font(19,True,True),fill='#3b3a40')
    d.text((margin,49),prompt,font=font(34,True),fill='#1b1c1c')
    for i,pix in enumerate(rasters):
        x=margin+(i%4)*(w+gap);y=110+(i//4)*(h+line+gap)
        sheet.paste(Image.fromarray(pix).resize((w,h),Image.Resampling.NEAREST),(x,y))
        d.text((x,y+h+5),'SEED %02d'%i,font=font(17,True,True),fill='#171921')
        if marks:
            d.text((x+w,y+h+5),marks[i],anchor='ra',font=font(16,False,True),fill='#6c6762')
    sheet.save(dest)
def first():
    data=freeze()
    m=Sampler(BASE,BASE,trace=False)
    rgb=[];tags=[]
    for i,t in enumerate(data['tapes']):
        caption=PROMPTS[0];line=caption+'|'+t+'.'
        assert line==m.text(caption,i)
        _,pixels=m.test(line,steps=[8])
        rgb.append(np.array(m.meta['palette'],np.uint8)[pixels])
        tags.append('pose %d   /   world %s'%(i%10,'AB'[i//10]))
    target=HERE/'baseline'
    target.mkdir(exist_ok=True)
    grid(target/'robot.png',caption,np.stack(rgb),'Unified 192 x 128   /   native TTF   /   step 8',marks=tags)
    print(target/'robot.png',data['prompts'][0],flush=True)
if __name__=='__main__':first()
