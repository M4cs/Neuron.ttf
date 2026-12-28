"""Private alignment curriculum. Fix the split before seeing a training image.
Each numeric point is a geometry annotation, never exposed as generative input.
"""
from numerical import *
import shutil
SRC=STORE/'pd12/focused'
ZONE=STORE/'portrait'
FAMILIES=['cat','dog']
def inventory():
    rows=read(SRC/'rows.json')
    allrows=read(STORE/'pd12/ready/rows.json')
    assert all((r['split'],r['record'])==(s['split'],s['record']) for r,s in zip(rows,allrows))
    assert all(r['split']=='train' for r in rows[len(allrows):])
    train=[r for r in rows if r['category'] in FAMILIES and r['split']=='train' and r['viewScore']>=.7]
    assert {r['group'] for r in train}.isdisjoint({r['group'] for r in rows if r['split']!='train'})
    assert all(r['source']=='Wikimedia Commons' and r['license']=='https://creativecommons.org/publicdomain/zero/1.0/' for r in train)
    rank={k:sorted([r for r in train if r['category']==k],key=lambda r:(-r['viewScore'],-r['score'],r['record'])) for k in FAMILIES}
    return rank
def raw(r):
    assert r['split']=='train'
    b=(STORE/'pd12/frames'/r['tag']/(r['record']+'.hi')).read_bytes()
    assert sha(b)==r['large']
    return Image.frombytes('RGB',(384,256),b)
def proof(d):
    d.mkdir(exist_ok=True,parents=True)
    for p in ['CREDITS.txt','LICENSE-Metadata.txt']:shutil.copyfile(SRC/p,d/p)
def grids():
    rank=inventory()
    proof(ZONE)
    ids={k:[r['record'] for r in p] for k,p in rank.items()}
    if (ZONE/'order.json').exists():assert ids==read(ZONE/'order.json')
    put(ZONE/'order.json',ids)
    print('order sha',sha((ZONE/'order.json').read_bytes()))
    for k,p in rank.items():
        print(k,len(p),flush=True)
        for start in range(0,len(p),30):
            im=Image.new('RGB',(6*214,5*154+24),'#0b171c')
            lay=ImageDraw.Draw(im,'RGBA')
            for i,r in enumerate(p[start:start+30]):
                ox=i%6*214+16;oy=i//6*154+17
                im.paste(raw(r).resize((192,128),Image.Resampling.LANCZOS),(ox,oy))
                for j in range(25):
                    if j%4==0:lay.text((ox+8*j,oy-10),str(j),'#bcffff',font=typography(10),anchor='mm')
                    lay.line((ox+8*j,oy-3,ox+8*j,oy+1),fill='#76c5bf')
                for v in range(17):
                    if v%4==0:lay.text((ox-9,oy+8*v),str(v),'#bcffff',font=typography(10),anchor='mm')
                    lay.line((ox-3,oy+8*v,ox,oy+8*v),fill='#76c5bf')
                for j in range(4,24,4):
                    for v in range(4,16,4):
                        x,y=ox+8*j,oy+8*v
                        lay.rectangle((x-1,y-1,x+1,y+1),fill=(0,30,50,80))
                        lay.point((x,y),fill=(235,255,245,210))
                lay.rectangle((ox,oy+112,ox+27,oy+127),fill=(5,16,24,200))
                lay.text((ox+2,oy+113),str(i+start),fill='#ffff70',font=typography(12,True))
            lay.text((8,5*154),f'{k}    /    TRAIN    /    PD12M Commons CC0    /    CREDITS.txt     /     coordinates in eighths of 64 px',fill='white',font=typography(13))
            im.save(ZONE/f'{k}{start//30:02}.png')
if __name__=='__main__':grids()
