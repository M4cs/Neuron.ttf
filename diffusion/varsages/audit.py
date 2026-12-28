"""Frozen checks of source masks, anchors and splits. Requires NumPy only."""
import sys,itertools,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import varsages as vs,numpy as np
def components(mask):
    q=set(np.flatnonzero(mask).tolist());parts=[]
    while q:
        n=0;todo=[q.pop()]
        while todo:
            i=todo.pop();n+=1
            for k in (-81,-80,-79,-1,1,79,80,81):
                if i+k in q:
                    q.remove(i+k);todo.append(i+k)
        parts.append(n)
    return sorted(parts,reverse=True)
def main():
    rows,heads=vs.load(None)
    assert len(rows)==4 and len(vs.load('train')[0])==3 and len(vs.load('test')[0])==1
    assert heads.dtype==np.uint8 and heads.shape==(4,72,80)
    output=[];comparisons=[]
    for i,(r,h) in enumerate(zip(rows,heads)):
        assert r['layout']==i and r['split']==('train' if i<3 else 'test')
        assert tuple(r['mouth'])==vs.MOUTH==(21,49) and tuple(r['face'])==vs.FACE==(40,36)
        assert h[49,21]==5 and h.max()==16 and r['sha256']==hashlib.sha256(h).hexdigest()
        assert all(h[y,x]!=16 for x,y in r['anchors'].values())
        assert all((h[k]==16).all() and (h[:,k]==16).all() for k in (0,-1))
        vis=h<16;dy,dx=np.where(vis);cc=components(vis)
        output.append(dict(design=r['design'],split=r['split'],area=int(vis.sum()),colors=int(len(np.unique(h[vis]))),
            box=[int(dx.min()),int(dy.min()),int(dx.max())+1,int(dy.max())+1],components=cc))
    for i,j in itertools.combinations(range(4),2):
        a=heads[i];b=heads[j];u=(a<16)|(b<16);inter=(a<16)&(b<16)
        assert int((a!=b).sum())>300 and int((u&~inter).sum())>100
        comparisons.append(dict(one=i,two=j,changed=int((a!=b).sum()),differentMask=int((u&~inter).sum()),IoU=round(float(inter.sum()/u.sum()),5)))
    record=dict(portraits=output,comparisons=comparisons,sha256=hashlib.sha256(heads).hexdigest())
    print(json.dumps(record))
    if '--write' in sys.argv:(ROOT/'audit.json').write_bytes((json.dumps(record,indent=2)+'\n').encode())
    else:assert json.loads((ROOT/'audit.json').read_bytes())==record
if __name__=='__main__':main()
