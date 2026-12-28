"""Contact sheet from the same row seeds as the corpus builder."""
from pathlib import Path
import json,hashlib,sys
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from ink import Art
from rock import snow,desert
def plan():
    raw=Path('plan.json').read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(raw).hexdigest()=='06340529baae5713885e9dbc66507b221d1ea7d1cd882faa9bf8091a45a60e6c'
    return json.loads(raw)
def recipe(w,j,t,v):
    base=f'varweather/v1/{w}/{j}/{v}'
    return dict(world=w,layout=j,tone=t,variant=v,seed=int(hashlib.sha256(base.encode()).hexdigest()[:8],16))
def paint(row):
    w=row['world']
    art=Art(row)
    if w<2:(snow,desert)[w](art)
    elif w<4:
        from green import forest,meadow
        (forest,meadow)[w-2](art)
    else:
        from edge import beach,workshop
        (beach,workshop)[w-4](art)
    final=art.result()
    diff=np.argwhere(final[102:107,64:129]!=art.ground)
    if len(diff):raise ValueError(('Foreground on contact strip',row,len(diff),diff[0]+(102,64)))
    return final,art.horizon
def render(w0,w1):
    palette=np.array(plan()['palette'],'u1')
    dst=Image.new('RGB',(4*384,(w1-w0)*2*256))
    for w in range(w0,w1):
        for j in range(4):
            for t in (0,1):
                a,_=paint(recipe(w,j,t,(j+w+1)%8))
                pic=Image.fromarray(palette[a]).resize((384,256),Image.Resampling.NEAREST)
                dst.paste(pic,(j*384,((w-w0)*2+t)*256))
    dst.save(f'draft{w0}.png')
if __name__=='__main__':render(*map(int,sys.argv[1:3]))
