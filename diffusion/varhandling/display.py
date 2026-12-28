"""Teacher-art registration sheet, no sampled outputs or runtime assets."""
from pathlib import Path
import sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import varhandling as h,wonderworld as ww,varweather as vw
from props import shape,OBJECTS
def fixture():
    if not (ROOT/'portrait-cache.npz').is_file():
        from portraits import make
        np.savez_compressed(ROOT/'portrait-cache.npz',**make())
    return np.load(ROOT/'portrait-cache.npz')
def stamp(dest,pic,point,radii):
    x,y=np.subtract(point,radii)
    v=dest[y:y+pic.shape[0],x:x+pic.shape[1]]
    v[pic!=16]=pic[pic!=16]
def composite(row,pics,object_=None,bg=None,alt=0):
    rear,front=h.render(row)
    canvas=np.full((128,192),16,'u1') if bg is None else bg.copy()
    canvas[rear!=16]=rear[rear!=16]
    options=pics[row['design']]
    stamp(canvas,options[alt%len(options)],row['face'],(40,36))
    if object_ is None:object_=shape(OBJECTS[row['action']])
    stamp(canvas,object_,row['prop'],(24,24))
    canvas[front!=16]=front[front!=16]
    return canvas
def font(px,bold=False):
    for n in ['C:/Windows/Fonts/'+('segoeuib' if bold else 'segoeui')+'.ttf','DejaVuSans'+('-Bold' if bold else '')+'.ttf']:
        try:return ImageFont.truetype(n,px)
        except OSError:pass
    return ImageFont.load_default()
def review():
    portraits=fixture()
    pal=np.vstack([h.PALETTE,np.uint8([234,211,176])])
    sheet=Image.new('RGB',(1662,1610),'#151326');pen=ImageDraw.Draw(sheet)
    for j,a in enumerate(h.ACTIONS):
        pen.text((95+j*196,6),a.title(),fill='#f4d29a',font=font(15,True))
        for i,d in enumerate(h.DESIGNS):
            row=h.controls(action=a,design=d,gesture=5)
            x=94+j*196;y=34+i*142
            if j==0:pen.text((8,y+52),d.title(),fill='#fff2db',font=font(14))
            sheet.paste(Image.fromarray(pal[composite(row,portraits)]),(x,y))
    pen.text((10,1587),'Held gesture 5  /  Composite preview using independent portraits and sample objects  /  All body training rows exclude heads and props.',fill='#d0c3d8',font=font(13))
    sheet.save(ROOT/'held.png')
    choices=[
      ('wizard','reading','pine mountain lake','moonlight'),('robot','throwing','Tokyo at night','blue hour'),('fox','holding','meadow','sunset'),
      ('rabbit','carrying','snowy mountains','daylight'),('toad','drinking','workshop','sunset'),('red panda','eating','autumn Japanese village','moonlight'),
      ('bird','catching','forest','sunset'),('pelican','lifting','beach','daylight'),('cat','reading','rainy harbor','night'),
      ('dog','carrying','meadow','daylight'),('bear','holding','forest','daylight'),('wizard','lifting','deep space','violet')]
    banks=[m.load('test_design') for m in (ww,vw)]
    sheet=Image.new('RGB',(1200,1300),'#13111e');pen=ImageDraw.Draw(sheet)
    pen.text((16,13),'Eight actions, eleven body types',font=font(29,True),fill='#fff1cf')
    pen.text((16,54),'Held pose study   /   Original body art with independent portraits, objects and scenery   /   Training preview',font=font(17),fill='#b6ccc9')
    for j,(d,a,setting,light) in enumerate(choices):
        candidates=[x[i] for rows,x in banks for i,r in enumerate(rows) if r['setting']==setting and r['light']==light]
        bg=candidates[0]
        row=h.controls(design=d,action=a,gesture=5)
        image=composite(row,portraits,bg=bg)
        x=14+(j%3)*394;y=91+(j//3)*299
        sheet.paste(Image.fromarray(pal[image]).resize((384,256),Image.Resampling.NEAREST),(x,y))
        pen.text((x,y+262),d.title()+'   /   '+a.capitalize(),font=font(16,True),fill='#ffe2aa')
    sheet.save(ROOT/'showcase.png')
if __name__=='__main__':review()

