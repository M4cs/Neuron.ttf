"""Reconstruct every COLR patch independently from TTF contours and the CPAL table."""
import io,json
from pathlib import Path
import numpy as np
from fontTools.ttLib import TTFont

def check_layers(j,pixels,b,f):
 W,H,B,S=j['width'],j['height'],j['block'],j['scale']
 w,h=W//B,H//B
 q=j['info']
 ids=np.fromiter((g.codepoint for g in b.glyph_infos),np.uint16,count=len(b))
 assert ids[-1]==q['end']
 ids=ids[:-1].reshape(h,w,3)
 assert (ids[:,:,0]==np.array(q['xs'])[None,:]).all()
 assert (ids[:,:,1]==np.array(q['ys'])[:,None]).all()
 codes=ids[:,:,2].astype(int)-q['symbols'][0]
 assert codes.min()>=0 and codes.max()<len(q['symbols'])
 coords=np.fromiter(((o.x_offset,o.y_offset,o.x_advance,o.y_advance) for o in b.glyph_positions),
    dtype=np.dtype((np.int32,4)),count=len(b))
 assert not coords[:-1,2:].any() and (coords[-1]==[0,0,S*W,0]).all()
 xy=coords[:-1,:2].reshape(h,w,3,2)[:,:,2,:]
 assert (xy[:,:,0]==np.arange(w)[None,:]*S*B).all()
 assert (xy[:,:,1]==np.arange(h)[:,None]*-S*B).all()
 codec=Path(j['codec'])
 target=json.loads((codec/'codec.json').read_text())
 palette=np.array(target['palette'],np.uint8)
 decoded=np.fromfile(codec/'decoder.u16','<u2') if j.get('synthetic') else np.fromfile(codec/'decoder.u8',np.uint8)
 reference=palette[decoded].reshape(-1,B,B,3)
 with TTFont(io.BytesIO(f.face.blob.data)) as font:
  layers=font['COLR'].ColorLayers
  cpal=font['CPAL'].palettes[0]
  glyf=font['glyf']
  lookup=np.full((len(q['symbols']),B,B,3),-1,np.int32)
  for i,symbol in enumerate(q['symbols']):
   for layer in layers[font.getGlyphName(symbol)]:
    color=cpal[layer.colorID]
    assert color.alpha==255
    contours,ends,_=glyf[layer.name].getCoordinates(glyf)
    begin=0
    for end in ends:
     assert end-begin==3
     xs,ys=zip(*contours[begin:end+1])
     begin=end+1
     assert all(x%S==0 for x in xs+ys)
     left,right=min(xs)//S,max(xs)//S
     top,bottom=H-max(ys)//S,H-min(ys)//S
     assert 0<=left<right<=B and 0<=top<bottom<=B
     assert set(zip(xs,ys))=={(x,y) for x in (min(xs),max(xs)) for y in (min(ys),max(ys))}
     dest=lookup[i,top:bottom,left:right]
     assert (dest<0).all()
     dest[:]=[color.red,color.green,color.blue]
 assert np.array_equal(reference,lookup)
 assert np.array_equal(lookup[codes].reshape(-1,B*B,3),palette[pixels])
 return W*H
