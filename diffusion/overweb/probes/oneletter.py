"""Fully paired native routing, timing and draw ablations for frozen Overland fonts."""
from pathlib import Path
import sys,json,gzip,time,hashlib
import numpy as np
HOME=Path(__file__).resolve().parent
sys.path.insert(0,str(HOME.parent))
from validate import config,line,Sampler,digest

def j(data):return json.dumps(data,separators=(',',':'),sort_keys=True)
def save(path,data):path.write_bytes((json.dumps(data,indent=2,sort_keys=True)+'\n').encode())
def locked(path,content):
 if path.exists():assert path.read_bytes()==content,'Frozen input changed'
 else:path.write_bytes(content)
def freeze(meta,folder):
 cases=meta['cases']
 records=[]
 default=meta['seed']
 assert default==0
 for idx,item in enumerate(cases):
    prompt=item['prompt']
    origin=line(prompt,0,True)
    head,rest=origin.split('|')
    assert rest[0]=='A' and rest[-1]=='.'
    head+='|'
    for seed in range(30):
        src=line(prompt,seed,True).split('|')[1]
        timing=''.join(i+j for i,j in zip(src[1:-1:2],rest[2:-1:2]))
        draw=''.join(i+j for i,j in zip(rest[1:-1:2],src[2:-1:2]))
        versions={
          'routing':head+src[0]+rest[1:],
          'noise':head+'A'+src[1:],
          'timing':head+'A'+timing+'.',
          'draw':head+'A'+draw+'.',
          'combined':head+src
        }
        for mode,text in versions.items():
            if seed==0:assert text==origin
            if mode=='routing':assert sum(x!=y for x,y in zip(origin,text))==int(seed!=0)
            if mode=='combined':assert text==line(prompt,seed,True)
            records.append(dict(id=len(records),index=idx,mode=mode,seed=seed,pose=seed%10 if mode in ['routing','combined'] else 0,
             backdrop=seed//10 if mode in ['routing','combined'] else 0,held=item['heldAction'],text=text,hash=digest(text.encode())))
 raw=''.join(j(row)+'\n' for row in records).encode()
 locked(folder/'inputs.jsonl.gz',gzip.compress(raw,compresslevel=6,mtime=0))
 spec=dict(cases=cases,seedList=list(range(30)),lines=len(records),inputSha256=digest(raw),
   sources={w:x['source'] for w,x in meta['models'].items()},
   labels=['Only the structural letter changes','Only the noise suffix changes','Only the reveal order changes','Only the probability draws change','Ordinary seeds vary both'],
   metrics=['changed color indexes','1 minus same-site boundary F1','symmetric fraction of boundary sites with no counterpart within two native cells','fraction of 8x8 patches with at least 25% changed cells'])
 locked(folder/'design.json',(json.dumps(spec,indent=2,sort_keys=True)+'\n').encode())
 return records

def boundary(a):
 e=np.zeros_like(a,dtype=bool)
 e[:-1,:]|=a[:-1,:]!=a[1:,:]
 e[:,:-1]|=a[:,:-1]!=a[:,1:]
 return e
def dilate(edge,radius=2):
 pad=np.pad(edge,radius)
 tmp=np.maximum.reduce([pad[k:k+edge.shape[0],:] for k in range(radius*2+1)])
 return np.maximum.reduce([tmp[:,k:k+edge.shape[1]] for k in range(radius*2+1)])
def compare(a,b):
 diff=a!=b
 ea,eb=boundary(a),boundary(b)
 denom=int(ea.sum()+eb.sum())
 miss=(ea&~dilate(eb)).sum()+(eb&~dilate(ea)).sum()
 tiles=diff.reshape(a.shape[0]//8,8,a.shape[1]//8,8).sum((1,3))
 return dict(changed=int(diff.sum()),rate=float(diff.mean()),edgeLoss=float(1-2*(ea&eb).sum()/denom),
             unmatched=float(miss/denom),dense=float((tiles>=16).mean()))
def summary(rows):
 fields=['changed','rate','edgeLoss','unmatched','dense']
 result={'n':len(rows)}
 for k in fields:
    values=[q[k] for q in rows]
    result[k]={name:round(float(np.quantile(values,p)),6) for name,p in [('low',0),('p25',.25),('median',.5),('p75',.75),('high',1)]}
 return result

def run():
 root,_,meta,folders=config('overland')
 folder=HOME/'oneletter'
 folder.mkdir(exist_ok=True)
 records=freeze(meta,folder)
 print('Frozen',len(records),'full input lines.',flush=True)
 engines={w:Sampler(f,f,trace=False) for w,f in folders.items()}
 pack=[]
 bases={};unique={}
 start=time.perf_counter()
 for row in records:
    text=row['text']
    result={k:v for k,v in row.items() if k!='text'}
    for w,sampler in engines.items():
      image=sampler.font.shape(text,8)
      assert image.max()<16
      idx=row['index']
      if idx not in bases:bases[idx]={}
      if w not in bases[idx]:bases[idx][w]=image
      m=compare(bases[idx][w],image)
      m['hash']=digest(image.tobytes())
      result[str(w)]=m
      unique.setdefault((idx,row['mode'],w),set()).add(m['hash'])
      if w==192:
        z,p=list(sampler.sample(text))[-1]
        assert np.array_equal(p,image)
        if 'z' not in bases[idx]:bases[idx]['z']=z
        result['changedLatents']=int((bases[idx]['z']!=z).sum())
    pack.append(result)
    if len(pack)%300==0:print(len(pack),'paired runs in',round(time.perf_counter()-start,2),'s',flush=True)
 (folder/'results.jsonl').write_bytes(''.join(j(x)+'\n' for x in pack).encode())
 summaries={}
 bins={'pose':('routing',range(1,10)),'backdrop':('routing',[10,20]),'allRoutes':('routing',range(1,30)),
       'noise':('noise',range(1,30)),'timing':('timing',range(1,30)),'draw':('draw',range(1,30)),
       'combined':('combined',range(1,30)),'noisePaired':('noise',range(1,10))}
 for w in [192,96]:
  for label,group in [('all',pack),('held',[r for r in pack if r['held']]),('seen',[r for r in pack if not r['held']])]:
    for name,(mode,ids) in bins.items():
       source=[r for r in group if r['seed'] in ids and r['mode']==mode]
       s=summary([r[str(w)] for r in source])
       s['latentMedian']=float(np.median([r['changedLatents'] for r in source]))
       summaries[f'{w}-{label}-{name}']=s
       if label=='all' and w==192:print(name,s['n'],s['rate']['median'],s['edgeLoss']['median'],s['unmatched']['median'],s['dense']['median'],s['latentMedian'])
 paired=[]
 for i,case in enumerate(meta['cases']):
    def fetch(mode,n):return next(q for q in pack if q['index']==i and q['seed']==n and q['mode']==mode)
    def median(mode,metric):return round(float(np.median([fetch(mode,n)['192'][metric] for n in range(1,10)])),6)
    modes=['routing','noise','combined']
    compared={k:{q:median(k,q) for q in ('rate','dense','edgeLoss','unmatched')} for k in modes}
    paired.append(dict(prompt=case['prompt'],held=case['heldAction'],medians=compared,
     distinctFirstTen={k:len(set(fetch(k,n)['192']['hash'] for n in range(10))) for k in modes}))
 save(folder/'summary.json',dict(measurements=summaries,perCaption=paired,
   allInputs=len(pack),distinct=[dict(mode=k[1],index=k[0],width=k[2],count=len(v)) for k,v in unique.items()]))
 print('Final native cells',len(pack)*(192*128+96*64),flush=True)
if __name__=='__main__':run()
