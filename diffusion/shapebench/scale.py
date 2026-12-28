"""Shape the actual learned decoder in uharfbuzz; positions, colors and advances are verified."""
import argparse,json,time
from statistics import median
from pathlib import Path
import numpy as np
import uharfbuzz as hb

def artifact(path):
 path=Path(path)
 j=json.loads(path.read_text())
 d=Path(j['codec']);v=json.loads((d/'codec.json').read_text())
 W,H,B=j['width'],j['height'],j['block']
 w,h=W//B,H//B
 nw,nh=v['width']//B,v['height']//B
 # Larger canvases are tiled code grids from actual held-out-like corpus inputs.
 # These are throughput probes, with no claim of learning a larger codec.
 if j.get('synthetic'):
  data=np.arange(w*h,dtype=np.uint16).reshape(1,h,w)
 else:data=np.memmap(d/'codes.u16',dtype='<u2',mode='r').reshape(-1,nh,nw)
 a=(h+nh-1)//nh;b=(w+nw-1)//nw
 start=0 if j.get('synthetic') else 11
 codes=data[start:start+a*b].reshape(a,b,nh,nw).transpose(0,2,1,3).reshape(a*nh,b*nw)[:h,:w].ravel()
 digits=j['digits']
 text=''.join(digits[x>>6]+digits[x&63] for x in codes)+'|'
 assert len(text)==j['input']
 pixels=(np.fromfile(d/'decoder.u16',dtype='<u2') if j.get('synthetic') else np.fromfile(d/'decoder.u8',dtype=np.uint8)).reshape(-1,B*B)[codes]
 ref=np.array(v['palette'],dtype=np.uint8)[pixels.reshape(h,w,B,B).transpose(0,2,1,3).reshape(H,W)]
 return j,pixels,text,ref

def check(j,pixels,b,f):
 assert len(b)==j['output'],(len(b),j['output'])
 W,H,B=j['width'],j['height'],j['block']
 w,h=W//B,H//B
 if j['kind']=='layers':
  from check_layers import check_layers
  return check_layers(j,pixels,b,f)
 info=j['info']; p=info['pigments']
 ids=np.fromiter((g.codepoint for g in b.glyph_infos),np.uint16,count=len(b))
 assert ids[-1]==info['end']
 if j['kind']=='compact':
  ids=ids[:-1].reshape(h,w,2+B*B)
  assert (ids[:,:,0]==np.array(info['xs'])[None,:]).all()
  assert (ids[:,:,1]==np.array(info['ys'])[:,None]).all()
  inks=ids[:,:,2:].reshape(-1,B*B)
 else:
  inks=ids[:-1].reshape(-1,3)[:,1].reshape(-1,B*B)
 codec=json.loads((Path(j['codec'])/'codec.json').read_text())
 palette=np.array(codec['palette'],np.int32)
 base=len(p)-len(palette)
 expect=np.array(p[base:],np.int32)[pixels]
 assert (inks==expect).all(),('inks',np.count_nonzero(inks!=expect))
 del ids,inks,expect
 # Confirm the public COLR v0/CPAL table values, including indices >255.
 for slot,(r,g,blue) in enumerate(palette):
  image=f.face.get_glyph_color_layers(p[slot+base])
  assert len(image)==1 and image[0].glyph==info['square']
  if slot==0:
   raw=f.face.reference_table('CPAL').data
   start=int.from_bytes(raw[8:12],'big')
   colors=np.frombuffer(raw[start:],np.uint8).reshape(-1,4)
  assert tuple(colors[image[0].color_index])==(blue,g,r,255)
 coords=np.fromiter(((o.x_offset,o.y_offset,o.x_advance,o.y_advance) for o in b.glyph_positions),
    dtype=np.dtype((np.int32,4)),count=len(b))
 assert not coords[:-1,2:].any() and (coords[-1]==[0,0,j['scale']*W,0]).all()
 if j['kind']=='compact':
  xy=coords[:-1,:2].reshape(-1,B*B+2,2)[:,2:]
 else:
  xy=coords[:-1,:2].reshape(-1,3,2)[:,1,:]
 xy=xy.reshape(h,w,B,B,2).transpose(0,2,1,3,4).reshape(H,W,2)
 assert (xy[:,:,0]==np.arange(W)[None,:]*j['scale']).all(),('x',xy[-1,-1])
 assert (xy[:,:,1]==np.arange(H)[:,None]*-j['scale']).all(),('y',xy[-1,-1])
 return W*H

def measure(path,n=5):
 j,pixels,text,ref=artifact(path)
 f=hb.Font(hb.Face(path.with_suffix('.ttf').read_bytes()))
 times=[]
 for _ in range(n+1):
  b=hb.Buffer();b.add_str(text);b.guess_segment_properties()
  t=time.perf_counter_ns();hb.shape(f,b)
  times.append(round((time.perf_counter_ns()-t)/1e6,4))
 cells=check(j,pixels,b,f)
 summary={k:v for k,v in j.items() if k not in ('info','digits')}
 summary.update(cells=cells,cold=times[0],median=round(median(times[1:]),4),samples=times[1:])
 print(path.stem,cells,'cells',summary['median'],'ms',j['bytes'],'bytes',j['glyphs'],'glyphs',flush=True)
 return summary

if __name__=='__main__':
 a=argparse.ArgumentParser()
 a.add_argument('--dir',default='scale')
 a.add_argument('--match',default='*-1024.json')
 a.add_argument('--result',default='results.json')
 a.add_argument('-n',type=int,default=5)
 args=a.parse_args()
 rows=[]
 for path in sorted(Path(args.dir).glob(args.match),key=lambda p:(int(p.stem.split('-')[1]) if '-' in p.stem else 0,p.stem)):
  try: rows.append(measure(path,args.n))
  except Exception as e:
   print('ERROR',path,repr(e),flush=True)
   raise
  (Path(args.dir)/args.result).write_text(json.dumps({'harfbuzz':hb.version_string(),'rows':rows},indent=2)+'\n')
