"""Frozen IDs and training labels, independent of generated strings."""
from pathlib import Path
from hashlib import sha256
import numpy as np, json
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT.parent/'designstudy/out'
TRANSFER=ROOT.parent/'latent/design/transfer'
def digest(p): return sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_bytes())
def rows(p): return [json.loads(x) for x in p.read_text().splitlines()]
def store(name,data):
    (ROOT/name).write_bytes((json.dumps(data,indent=2,sort_keys=True,allow_nan=False)+'\n').encode())
def select():
    tr=rows(TRANSFER/'rows.jsonl')
    src=rows(SOURCE/'rows.jsonl')
    assert len(src)==len(tr)==11520
    # Exclude one deterministic eighth of transfer-train IDs to calibrate
    # on familiar authored pairs. Each example is withheld as a whole.
    for i,(a,b) in enumerate(zip(tr,src)):
        assert a['id']==i and {**a,'split':b['split']}==b
        if a['split']=='train' and a['seed']%8==0: a['split']='calibration'
    fit=np.array([r['id'] for r in tr if r['split']=='train'])
    excluded={('robot','reading'),('fox','playing guitar'),('toad','flying')}
    assert all((tr[i]['actor'],tr[i]['action']) not in excluded for i in fit)
    assert not any((tr[i]['actor'],tr[i]['action'],tr[i]['color'])==('fox','flying','purple') for i in fit)
    assert len([r for r in tr if r['split']=='test_action'])==1728
    assert set(np.load(TRANSFER/'targets.npz')['ids'].tolist())=={r['id'] for r in tr if r['split'] in ('train','calibration')}
    return tr,fit
def images():
    raw=np.memmap(SOURCE/'scenes.u8',dtype=np.uint8,mode='r',shape=(11520,64,96))
    masks=np.memmap(SOURCE/'masks.u8',dtype=np.uint8,mode='r',shape=raw.shape)
    controls=np.memmap(ROOT/'controls.u8',dtype=np.uint8,mode='r',shape=(11520,2,64,96))
    return raw,masks,controls
def training_data():
    tr,fit=select()
    m=read(SOURCE/'manifest.json')
    for name in ['masks.u8','scenes.u8','rows.jsonl']: assert m['hashes'][name]==digest(SOURCE/name)
    assert read(ROOT/'controls.json')['sha256']==digest(ROOT/'controls.u8')
    raw,masks,controls=images()
    targets=[tr[i] for i in fit]
    vocab={k:sorted({r[k] for r in targets}) for k in ('actor','color','design','pose','action')}
    labels=np.array([[vocab[k].index(r[k]) for k in vocab] for r in targets],dtype=np.int64)
    slots={'flying':'wingRoot','reading':'bookSpine','playing guitar':'soundhole','fishing':'rodTip'}
    kp=np.array([[r['anchors'][k] for k in ('eye','hip','nearGrip','farGrip',slots[r['action']])] for r in targets],dtype=np.int64)
    assert labels.max()<12 and kp.shape==(len(fit),5,2)
    arrays=[np.concatenate([raw[fit,None],controls[fit]],axis=1),masks[fit].copy(),labels,kp]
    arrays[1][arrays[1]==3]=0
    return fit,vocab,arrays
