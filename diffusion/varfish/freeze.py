"""Commit split definitions before expanding any pose or painting any pixels."""
from pathlib import Path
from hashlib import sha256
import json
from itertools import product
ROOT=Path(__file__).resolve().parent
raw=(ROOT/'plan.json').read_bytes().replace(b'\r\n',b'\n')
p=json.loads(raw)
f=p['foxes'];g=p['props']
def split(a,b):
    if a in f['test']:return 'test_both' if b in g['test'] else 'test_fox'
    if b in g['test']:return 'test_prop'
    return 'test_pair' if [a,b] in p['heldPairs'] else 'train'
pairs=[dict(fox=a,prop=b,split=split(a,b)) for a,b in product(f['train']+f['test'],g['train']+g['test'])]
worlds=[dict(q,setting=s,split=('test_world' if s in p['reservedWorlds'] else q['split'])) for q in pairs for s in p['trainingWorlds']+p['reservedWorlds']]
h=sha256(json.dumps(worlds,sort_keys=True,separators=(',',':')).encode()).hexdigest()
out=dict(plan=sha256(raw).hexdigest(),selection=h,groups=pairs,worlds=worlds)
file=ROOT/'freeze.json'
if file.exists():assert json.loads(file.read_bytes())==out
else:file.write_text(json.dumps(out,indent=2)+'\n',encoding='utf8',newline='\n')
print(h)

