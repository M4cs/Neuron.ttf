"""Factorized interaction layout. Train from pose and contact coordinates only.

No complete person/object scene and no per-object coordinates. The same
projection applies to every object, including any identity omitted at fit time.
"""
from detail import *
from itertools import combinations
import sys
sys.path.insert(0,str(ROOT.parent))
import varhandling as vh
HERE=OUT/'vardata/handling'
KEYS=('action','design','gesture')
AXES=['face','prop']
def features(rows):
    parts=[]
    for k in KEYS:
        v=[r[k] for r in rows]
        keys=list(dict.fromkeys(v))
        parts.append(np.eye(len(keys))[[keys.index(x) for x in v]])
    pairs=[(a[:,:,None]*b[:,None,:]).reshape(len(rows),-1) for a,b in combinations(parts,2)]
    return np.concatenate([np.ones((len(rows),1)),*parts,*pairs],axis=1)
def coordinates(rows):
    return np.array([[r[k] for k in AXES] for r in rows]).reshape(len(rows),4)
def predict(x,y,train):
    # Kernel ridge with main effects plus two-factor interactions.
    # No parameter indexes a full body x verb x gesture triple.
    a=x[train];kernel=a.T@a+.012*np.eye(x.shape[1])
    w=np.linalg.solve(kernel,a.T@y[train])
    return x@w,w
def snap(z):
    return (np.rint(z/2.)*2).astype('i4')
def report(est,y):
    r=np.abs(y-est)
    return dict(mae=float(r.mean()),faceMAE=float(r[:,:2].mean()),propMAE=float(r[:,2:].mean()),max=float(r.max()),
                within2=float((r.max(1)<=2).mean()),within4=float((r.max(1)<=4).mean()))
def run():
    rows=list(vh.examples('train'))
    x=features(rows);y=coordinates(rows)
    n=len(rows)
    assert n==440 and all('prop' in r for r in rows)
    groups=np.array([(vh.ACTIONS.index(r['action'])+vh.DESIGNS.index(r['design'])+r['gesture'])%5 for r in rows])
    cross=np.zeros_like(y);naive=np.zeros_like(y)
    for i in range(5):
        q=groups==i
        cross[q]=snap(predict(x,y,~q)[0][q])
        for j in np.flatnonzero(q):
            ok=[not q[k] and z['action']==rows[j]['action'] for k,z in enumerate(rows)]
            naive[j]=snap(y[ok].mean(0))
    refit,w=predict(x,y,np.ones(n,bool))
    z=snap(refit)
    record=dict(inputs=KEYS,axes=AXES,rows=n,seed=None,partition='(action_index+design_index+gesture)%5',dimensions=w.shape,
        source=sha256(y.tobytes()).hexdigest(),method='pairwise ridge on interactions, l2=0.012, snap to 2px grid',
        crossFit=report(cross,y),actionOnly=report(naive,y),allFit=report(z,y))
    HERE.mkdir(exist_ok=True,parents=True)
    np.savez_compressed(HERE/'contact.npz',x=x,weights=w,fold=groups,training=y,reserved=cross)
    record.update(weightsHash=digest(HERE/'contact.npz'))
    put(HERE/'contact.json',record)
    print(record)
def infer(rows):
    d=get(HERE/'contact.json')
    assert digest(HERE/'contact.npz')==d['weightsHash']
    x=features(rows)
    w=np.load(HERE/'contact.npz')
    assert np.array_equal(x,w['x'])
    return snap(x@w['weights']).reshape(-1,2,2)
if __name__=='__main__':run()
