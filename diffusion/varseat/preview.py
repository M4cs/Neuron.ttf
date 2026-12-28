"""Offline mounting review, independent head, body and carrier."""
from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import varseat as s,varmounts as mounts
def heads():
    from varhandling.portraits import make
    if not (ROOT/'heads.npz').is_file():
        np.savez_compressed(ROOT/'heads.npz',**make())
    with np.load(ROOT/'heads.npz') as pack:
        return {k:[np.asarray(Image.fromarray(q).resize((72,64),Image.Resampling.NEAREST)) for q in pack[k]] for k in pack}
def stamp(r,q):
    x,y=np.subtract(r['face'],[36,32])
    placed=np.full((128,192),16,'u1');placed[y:y+64,x:x+72]=q
    return placed
def portrait(r,bank,sel=None):
    faces=bank[r['design']]
    k=r['gesture'] if sel is None else sel
    return stamp(r,faces[k%3%len(faces)])
def composite(*layers):
    canvas=layers[0].copy()
    for q in layers[1:]:canvas[q!=16]=q[q!=16]
    return canvas
def font(px,bold=False):
    for n in ['C:/Windows/Fonts/'+('segoeuib' if bold else 'segoeui')+'.ttf','DejaVuSans'+('-Bold' if bold else '')+'.ttf']:
        try:return ImageFont.truetype(n,px)
        except OSError:pass
    return ImageFont.load_default()
def pilot():
    faces=heads();riders,z=s.load('all');rr,items=mounts.load(None)
    pal=np.vstack([s.PALETTE,np.uint8([234,211,176])])
    sheet=Image.new('RGB',(1090,1596),'#151526');pen=ImageDraw.Draw(sheet)
    for u,((row,(rear,front))) in enumerate(zip(riders,z)):
        i,j=divmod(u,5)
        k=((i*3+j*4)%14)*4+j%4
        x=100+j*197;y=34+i*141
        pic=composite(rear,items[k],portrait(row,faces),front)
        sheet.paste(Image.fromarray(pal[pic]),(x,y))
        if not j:pen.text((6,y+48),row['design'].title(),font=font(16),fill='#fbcd9c')
        if not i:pen.text((x,8),row['pose'].title(),font=font(16,True),fill='#fbcd9c')
    sheet.save(ROOT/'pilot.png')
if __name__=='__main__':pilot()

