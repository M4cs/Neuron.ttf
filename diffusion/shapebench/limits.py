"""Exact outputs for fanout, deep contexts and sequential lookup probes."""
from pathlib import Path
import json
import uharfbuzz as hb
from time import perf_counter_ns
from statistics import median

p=Path('probes')
rows=json.loads((p/'manifest.json').read_text())
def shape(f,s,msg=False):
 b=hb.Buffer();b.add_str(s);b.guess_segment_properties()
 seen=[]
 if msg:
  def observe(line):
   if line.startswith('start lookup'): seen.append(line)
   return True
  b.set_message_func(observe)
 t=perf_counter_ns();hb.shape(f,b)
 return b,(perf_counter_ns()-t)/1e6,len(seen)
def openfont(row):return hb.Font(hb.Face((p/row['name']).read_bytes()))
def yes(f,row,n):
 try:b,ts,_=shape(f,'a'*n)
 except MemoryError:return False,-1,None
 cnt=len(b)
 expect=(row['n'] if row['mode']=='fan' else 1)*n
 ok=cnt==expect
 if ok:ok=all(x.codepoint==row['b'] for x in b.glyph_infos)
 return ok,cnt,ts
def run():
 print(hb.version_string())
 result=[]
 for row in rows:
  f=openfont(row)
  mode,n=row['mode'],row['n']
  if mode=='fan':
   cases=[x for x in [1,4,8,16,32,64,128,255,256,257,384,512,769,1024,4096,16384] if x*n<=300000]
   probe=[(k,*yes(f,row,k)[:2]) for k in cases]
   boundaries=[]
   for (ka,sa,_),(kb,sb,_) in zip(probe,probe[1:]):
    if sa==sb:continue
    while kb-ka>1:
     mid=(ka+kb)//2
     if yes(f,row,mid)[0]==sa:ka=mid
     else:kb=mid
    boundaries.append([ka,kb])
   row.update(probe=probe,boundaries=boundaries)
   print('fan',n,('all' if probe[0][1] else 'none') if not boundaries else boundaries,'largest',*probe[-1])
  elif mode=='depth':
   row['ok']=yes(f,row,10)[0]
  else:
   _,_,seen=shape(f,'a',True)
   probes=[]
   for k in [1,64,1024]:
    ok,cnt,_=yes(f,row,k)
    ms=median(shape(f,'a'*k)[1] for j in range(3))
    probes.append((k,ok,round(ms,3)))
   row.update(probe=probes,seen=seen)
   if n>=256:print('pass',n,'seen',seen,*probes)
  result.append(row)
 print('deepest',max(r['n'] for r in rows if r['mode']=='depth' and r['ok']))
 (p/'results.json').write_text(json.dumps({'harfbuzz':hb.version_string(),'rows':result},indent=1)+'\n')
if __name__=='__main__':run()
