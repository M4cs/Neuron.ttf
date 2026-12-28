"""Sixteen diagnostic artworks, no model outputs."""
from pathlib import Path
import hashlib,json,sys,subprocess
import numpy as np
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
import varkeys as keys
out=root/'pilot'
out.mkdir(exist_ok=True)
# Twelve training design pairs plus four combinations with withheld designs.
pairs=keys.TRAIN_PAIRS+[('sable','upright'),('domino','celesta'),('curl','toy'),('sable','celesta')]
rows=[]
for i,(cat,piano) in enumerate(pairs):
    seed=200+i
    r=keys.controls({'color':('golden','blue','silver','purple')[i%4], 'paint':(i//3+i)%4, 'light':keys.LIGHTS[(i//2)%4]},seed,cat,piano)
    idx,parts,a=keys.render(r)
    check=keys.contact(parts,a)
    assert keys.geometry(r)==a
    assert np.array_equal(idx==16,parts==0) and idx.max()==16
    assert keys.split_for(cat,piano,'pine lake')!='train'
    for k,contact in [('nearKey','nearContact'),('farKey','farContact')]:
        damaged=parts.copy()
        damaged[parts==keys.PARTS[k]]=0
        assert not keys.contact(damaged,a)[contact]
    rows.append(dict(seed=seed,row=r,anchors=a,check=check,sha256=hashlib.sha256(idx).hexdigest()))
    if not all(check.values()):print(i,cat,piano,[k for k,v in check.items() if not v])
keys.close()
(out/'selection.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
subprocess.run(['node','pilot.mjs'],cwd=root,check=True)
print('Checks passed',sum(all(i['check'].values()) for i in rows),'/',len(rows))
assert all(all(i['check'].values()) for i in rows)
