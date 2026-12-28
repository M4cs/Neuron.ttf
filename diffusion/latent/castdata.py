"""Split-safe labels for six-character interaction transfer and two output scales."""
from detail import *
from collections import Counter
from prepare import extract
from joints import PARTS,onehot
import hdtower
CAST=ROOT/'cast'
CORPUS=ROOT.parent/'caststudy'
PLAN=get(CORPUS/'plan.json')
FIELDS=OUT/'cast-model'
LOW=CORPUS/'out'
BIG=CORPUS/'out2x'
EXTRA=['carPaint','keyboardPaint','hood','steering','keySpan','posture','bounce','tailLift','eyeColor','scarf','trim']
POSE=['posture','bounce','reach','neckX','neckY','gesture','steering','keySpan']
LEDGER='29d27691c6a111415d5b742ec054e0deab91b3a01d0795da8e95c21cacda4353'
TARGET='c32cf6fb100e04546148a2cdec478aec67776bf97c167d1f2b627de583ad771f'

def check_sources():
    assert digest(LOW/'rows.jsonl')==LEDGER and digest(BIG/'scenes.u8')==TARGET
    assert get(CORPUS/'freeze.json')['selection']=='2113ba0e15657f55280692bdd3f6a38f9b4a1168f7e7ac626f41ae53e81c24dd'
    for folder in (LOW,BIG):
        m=get(folder/'manifest.json')
        assert not m['defects'] and m['split']==PLAN['expected']
        assert m['palette']==get(BANK/'codec.json')['palette']
        for fn,d in m['hashes'].items():
            assert digest(folder/fn)==d
    rows=list(map(json.loads,(LOW/'rows.jsonl').read_bytes().splitlines()))
    ids=[]
    for i,r in enumerate(rows):
        held=PLAN['held'][r['actor']]==r['action']
        design=r['design'] in PLAN['actors'][r['actor']]['test']
        expected='test_both' if held and design else 'test_action' if held else 'test_design' if design else 'calibration' if r['variant']==PLAN['calibration'] else 'train'
        assert r['id']==i and r['split']==expected
        if expected=='train':ids.append(i)
    assert Counter(r['split'] for r in rows)==PLAN['expected']
    return rows,np.array(ids)

def fit_controls(rows,ids):
    records=[]
    for i in ids:
        r=rows[i]
        tag=extract(r)
        tag.update({k:r[k] for k in EXTRA})
        records.append(tag)
    vocab={k:sorted({r[k] for r in records}) for k in records[0]}
    tags=np.array([[vocab[k].index(r[k]) for k in vocab] for r in records],dtype=np.int16)
    centers={a:[int(np.rint(np.median([r[k] for r in records if r['action']==a]))) for k in ['hipX','hipY']] for a in PLAN['actions']}
    m=dict(selection=LEDGER,source=digest(LOW/'scenes.u8'),masks=digest(LOW/'masks.u8'),
        split=PLAN['expected'],centers=centers,columns=list(vocab),vocab=vocab)
    return m,tags

def landmarks(rows,ids,m):
    out=[]
    for i in ids:
        r=rows[i];act=r['action']
        a=r['anchors'].copy()
        for j,k in enumerate(PLAN['endpoints'][act]):a['item'+str(j)]=a[k]
        ox,oy=m['centers'][act]
        x,y=a['hip']
        sign=1 if r['facing']=='left' else -1
        out.append([[ox+sign*(a[k][0]-x),oy+a[k][1]-y] for k in PARTS])
    return np.array(out,dtype=np.int16)

def fit_pose(tags,m,pts):
    def solve(x,y):
        return np.linalg.solve(x.T@x+.03*np.eye(x.shape[1]),x.T@y)
    # The eye varies by character and design. Attachments depend on action
    # and arm/stance controls, enabling withheld actor/action recombination.
    x=onehot(tags,m,['design','action','pose','posture','bounce','neckX','neckY'])
    y=pts.reshape(len(pts),-1)
    base=solve(x,y)
    motion=[]
    for a in range(len(m['vocab']['action'])):
        which=tags[:,m['columns'].index('action')]==a
        h=onehot(tags[which],m,POSE)
        motion.append(solve(h,y[which]))
    return base,np.stack(motion)

def cast_pose(tags,m,w,z):
    base=onehot(tags,m,['design','action','pose','posture','bounce','neckX','neckY'])
    pos=(base@w).reshape(len(tags),-1,2)
    weights=z[tags[:,m['columns'].index('action')]]
    coords=np.einsum('na,nab->nb',onehot(tags,m,POSE),weights).reshape(len(tags),-1,2)
    coords[:,1]=pos[:,1]
    return np.rint(coords).astype('int16')

def prepare():
    rows,ids=check_sources()
    CAST.mkdir(exist_ok=True)
    m,tags=fit_controls(rows,ids)
    pts=landmarks(rows,ids,m)
    w,z=fit_pose(tags,m,pts)
    pred=cast_pose(tags,m,w,z)
    m['trainLandmarkError']={k:float(v) for k,v in zip(PARTS,np.linalg.norm(pts-pred,axis=2).mean(0))}
    print('Fit',len(ids),'mean training errors',m['trainLandmarkError'],flush=True)
    np.savez_compressed(CAST/'targets.npz',tags=tags,ids=ids)
    np.savez_compressed(CAST/'joints.npz',w=w,z=z,pts=pts)
    put(CAST/'inputs.json',m)
    # The input ledger is a copy for reproducibility. Only training row IDs
    # are included in controls.npz or the large, registered label arrays.
    (CAST/'rows.jsonl').write_bytes((LOW/'rows.jsonl').read_bytes())
    hdtower.prepare(FIELDS,CAST,BIG)
if __name__=='__main__':prepare()
