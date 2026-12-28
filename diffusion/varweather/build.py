"""Reproduce the entire frozen layout plan locally. Existing data are checked, never replaced."""
import os
for k in ('OPENBLAS','MKL','OMP','NUMEXPR'):os.environ[k+'_NUM_THREADS']='1'
from pathlib import Path
import json,hashlib,itertools
from collections import Counter
import PIL
from draw import plan,paint,recipe

HERE=Path(__file__).resolve().parent
OUT=HERE/'out2x'
def digest(blob):return hashlib.sha256(blob).hexdigest()
def encode(obj):
    return (json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n').encode()
def seal(p,b):
    if p.exists():
        if p.read_bytes()!=b:raise RuntimeError('Frozen artifact mismatch: '+p.name)
    else:p.write_bytes(b)
def main():
    p=plan()
    files=['plan.json','ink.py','rock.py','green.py','edge.py','draw.py','build.py']
    source={k:digest((HERE/k).read_bytes().replace(b'\r\n',b'\n')) for k in files}
    rows=[];data=[]
    for w,j,t,v in itertools.product(range(6),range(4),range(2),range(8)):
        info=recipe(w,j,t,v);scene,horizon=paint(info)
        assert scene.shape==(128,192) and scene.dtype=='uint8' and scene.max()<16
        g=p['groups'][w];layout=g['layouts'][j];name=g['name'];light=p['lights'][t]
        blob=scene.tobytes()
        r=dict(**info,id=len(rows),setting=name,place=name,design=layout['name'],
            light=light,lighting=light,prop=False,object='none',split=layout['split'],source=layout['source'],
            prompt=name,caption=g['caption']+', '+light,anchors=p['anchors'],cx=48,floor=52,
            horizon=horizon/2,features=dict(surface=g['surface'],safe=[64,102,129,107],contactY=104,
            horizon=horizon,floorOnly=True),sha256=digest(blob))
        rows.append(r);data.append(blob)
    counts=Counter(row['split'] for row in rows)
    assert counts=={'train':288,'test_design':96} and len(set(data))==384
    assert len({r['seed'] for r in rows})==192
    payload={'rows.jsonl':b''.join(encode(r) for r in rows),'scenes.u8':b''.join(data)}
    manifest=dict(name=p['name'],shape=[384,128,192],palette=p['palette'],split=counts,
                  selection=source['plan.json'],source=source,hashes={n:digest(b) for n,b in payload.items()})
    OUT.mkdir(exist_ok=True)
    for name,blob in payload.items():seal(OUT/name,blob)
    seal(OUT/'manifest.json',(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode())
    print('Built or replayed',dict(counts),manifest['hashes'],'Pillow',PIL.__version__)
if __name__=='__main__':main()
