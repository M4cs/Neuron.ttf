"""Small pretraining study. Twelve training rows and four independent design checks."""
from pathlib import Path
from hashlib import sha256
import sys,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import varfish as f,varworld
assert f.PALETTE.tolist()==varworld.PALETTE
pairs=f.TRAIN_PAIRS+[('frost','jetty'),('kit','stool'),('dune','raft'),('fern','lantern')]
rows=[]
sheet=Image.new('RGB',(1568,1152),'#171426')
draw=ImageDraw.Draw(sheet)
for i,(a,b) in enumerate(pairs):
    split=f.split_for(a,b)
    setting=['pine lake','harbor','cherry pond','city','sea cliffs','cherry grove','mountains'][i%7]
    light=['dawn','sunset','daylight','moonlight'][i%4] if i%7<3 else ['sunset','daylight','moonlight'][i%3]
    code=[0,11,153,44,53,65,111,152,14,94,160,13,205,201,211,203][i]
    color=f.COLORS[(i+i//4)%4]
    t=f.controls(dict(setting=setting,light=light,color=color,paint=i%4),code,a,b)
    img,parts,anchors=(f.render_train if split=='train' else f.render)(t)
    assert f.geometry(t)==anchors and ((img==16)==(parts==0)).all() and img.max()==16
    w=varworld.render(dict(t,sunX=18,sunY=15,radius=6,horizon=34),seed=90+i)
    result=f.contact(parts,anchors)
    x=4+(i%4)*392;y=4+(i//4)*288
    sheet.paste(Image.fromarray(f.PALETTE[np.where(img==16,w,img)]).resize((384,256),Image.Resampling.NEAREST),(x,y))
    draw.text((x+4,y+260),f'{a} / {b}   {color}   {light}   {split}',font=ImageFont.load_default(size=13),fill='#fff1c9')
    rows.append(dict(controls=t,pose=code,anchors=anchors,checks=result,sha256=sha256(img).hexdigest(),coverage=int((img<16).sum())))
    if not all(result.values()): print(i,result)
sheet.save(HERE/'contact.png')
(HERE/'checks.json').write_text(json.dumps(rows,indent=1)+'\n',encoding='utf8')
assert len({r['sha256'] for r in rows})==16
assert len(f.TRAIN_PAIRS)==12 and len(f.HELD_PAIRS)==4 and len(f.CODES)==216
for code,a,b,world in [(200,'dune','stool','harbor'),(4,'fern','skiff','pine lake'),(6,'dune','stool','canal')]:
    try:f.render_train({'setting':world},code,a,b)
    except ValueError:pass
    else:raise AssertionError('Holdout reached training')
print('16 rows, contact passes',sum(all(r['checks'].values()) for r in rows))
assert all(all(r['checks'].values()) for r in rows)

