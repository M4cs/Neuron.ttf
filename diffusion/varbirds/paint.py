"""Draw exact teaching labels, no lookup tables from prior art."""
from pathlib import Path
import json,hashlib,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from ink import Ink
from water import pelican,duck,seagull,puffin,penguin
from land import eagle,parrot,toucan,owl,cardinal,raven,kingfisher
ROOT=Path(__file__).resolve().parent
LAB={f.__name__:f for f in (pelican,duck,seagull,puffin,penguin,eagle,parrot,toucan,owl,cardinal,raven,kingfisher)}
raw=(ROOT/'plan.json').read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(raw).hexdigest()=='7eb6a747818a6bee2b79dc5856cd49a094fe6224837d86542ef92ff3f52fdb77'
PLAN=json.loads(raw)
GROUPS=PLAN['groups']
PAL=np.array(PLAN['palette']+[[170,182,207]],dtype='u1')
def portrait(noun,j):
    a=Ink(j)
    LAB[noun](a)
    return a.finish()
def sheet():
    dst=Image.new('RGB',(1240,12*108+61),'#fff8e9')
    text=ImageDraw.Draw(dst)
    text.text((18,9),'Varbirds   /   Original riding profiles',fill='#171426',font=ImageFont.load_default(size=22))
    for j,tag in enumerate(['Train 01','Train 02','Train 03','Held design']):
        text.text((173+265*j,38),tag,fill=('#181734' if j<3 else '#c34534'),font=ImageFont.load_default(size=16))
    for i,g in enumerate(GROUPS):
        noun=g['noun']
        y=61+i*108
        text.text((18,y+32),noun,fill='#191526',font=ImageFont.load_default(size=18))
        for j,b in enumerate(g['layouts']):
            x=173+265*j
            pic=Image.fromarray(PAL[portrait(noun,j)[0][20:72,48:128]]).resize((160,104),Image.Resampling.NEAREST)
            dst.paste(pic,(x,y))
            text.multiline_text((x+165,y+29),b['name'].replace(' ','\n'),fill='#181734',font=ImageFont.load_default(size=13))
    dst.save(ROOT/'portraits.png')
if __name__=='__main__':sheet()
