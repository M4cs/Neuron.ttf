"""CPU-only data for the registration pilot. No raster of a finished interaction is used."""
import os,sys,json,hashlib
from pathlib import Path
for k in ('MKL','OPENBLAS','OMP','NUMEXPR'):os.environ[k+'_NUM_THREADS']='1'
os.environ['CUDA_VISIBLE_DEVICES']=''
ROOT=Path(__file__).resolve().parent
D=ROOT.parent
sys.path[:0]=[str(D/'latent'),str(D)]
import numpy as np
from scipy.ndimage import distance_transform_edt
import varhandling as vh
import varsnacks as vs
from varhandling.correction import SHIFTS,features,feasible
# Removed before calibration of any predictor. All four designs of every named type are omitted.
HELD={'berries':['blackberry','raspberry','strawberry','blueberries'],
      'long vegetables':['carrot','cucumber','hot-pepper','ear-of-corn'],
      'wedges':['pizza','watermelon','cheese-wedge']}
RESERVED=set(sum(HELD.values(),[]))
def fields():
    import torch,varprop
    torch.set_num_threads(1)
    parent=varprop.DATA/'pantry'
    d=varprop.get(parent/'fit.json')
    assert d['checkpoint']==varprop.digest(parent/'teacher.npz')
    net=varprop.ObjectHead(d)
    with np.load(parent/'teacher.npz') as a:net.load_state_dict({k:torch.as_tensor(a[k]) for k in net.state_dict()})
    net.eval()
    with torch.inference_mode():
        x=torch.cat([net(q).argmax(-1) for q in torch.arange(len(d['items'])*576).split(16384)])
    labels=x.view(-1,24,24,2,2).permute(0,1,3,2,4).reshape(-1,48,48).numpy().astype('u1')
    names=varprop.get(varprop.DATA/'nouns/lexicon.json')
    items=[dict(r,noun=names[r['legacyId']]['name']) for r in d['items']]
    (ROOT/'prediction-meta.json').write_text(json.dumps(items))
    np.save(ROOT/'predicted.npy',labels)
    print('predicted',labels.shape,flush=True)
def load():
    metas=json.loads((ROOT/'prediction-meta.json').read_bytes())
    pred=np.load(ROOT/'predicted.npy')
    rows,labels=vs.load(None)
    lookup={(r['legacyId'],r['layout']):i for i,r in enumerate(metas)}
    fields=[]
    for r,z in zip(rows,labels):
        if r['split']=='train':
            x=pred[lookup[r['legacyId'],r['layout']]]
            assert np.array_equal(x,z)
        else:x=z
        fields.append(x)
    return metas,pred,rows,np.stack(fields)
def make_poses(held=True,calibrated=False):
    rows,z=vh.load('test' if held else 'train')
    if calibrated:
        import varcontact
        assert not held
        center=varcontact.infer(rows)
        rows=[dict(row,prop=j[1].tolist()) for row,j in zip(rows,center)]
    coords=np.indices((48,48))
    masks=[]
    for row,(_,fg) in zip(rows,z):
        x,y=np.subtract(row['prop'],24)
        front=fg[y:y+48,x:x+48]!=16
        assert front.shape==(48,48)
        def near(p):
            cx,cy=np.subtract(p,[x,y])
            return ((coords[0]-cy)**2+(coords[1]-cx)**2<=100)&front
        # For a one-handed grip, use the near hand twice when taking the minimum.
        aa=near(row['contact'])
        bb=near(row['anchors']['farContact']) if row['twoHands'] else aa
        u,v=np.subtract(row['anchors']['mouth'],[x,y])
        high=(coords[0]<=v-9)&(coords[1]>=u-6)
        masks.append([aa,bb,front,high])
    return rows,np.stack(masks).astype('f4').reshape(-1,2304)
def measure(obj,shifts,held=True,calibrated=False):
    """Object masks and aligned, active hand masks produce per-design label measurements."""
    poses,filters=make_poses(held,calibrated)
    sizes=obj.sum((1,2))
    n=len(obj)
    distance=np.array([distance_transform_edt(np.pad(~a,8,constant_values=True)) for a in obj],dtype='f4')
    indexes=np.array([vh.ACTIONS.index(r['action']) for r in poses])
    def anchor(row):
        point=row['contact'] if row['action']=='throwing' else row['anchors']['mouth']
        return np.subtract(point,row['prop'])+24
    point=np.array([anchor(r) for r in poses])
    def evaluate(shift):
        shift=np.broadcast_to(shift,(n,2))
        dx,dy=shift.T;ii=np.arange(n)[:,None,None];axis=np.arange(48)
        moved=obj[ii,(axis[None,:,None]-dy[:,None,None])%48,(axis[None,None,:]-dx[:,None,None])%48]
        # Wrapped candidates are later excluded by the feasibility mask.
        overlap=(moved.reshape(n,2304).astype('f4')@filters.T).reshape(n,len(poses),4)
        q=np.minimum(overlap[:,:,0],overlap[:,:,1])
        cover=overlap[:,:,2]/sizes[:,None]
        pos=point[None]-shift[:,None]
        gap=distance[np.arange(n)[:,None],np.clip(pos[:,:,1]+8,0,63),np.clip(pos[:,:,0]+8,0,63)]
        a=np.stack([q>0,q>=8,np.minimum(q,8)/8,cover,gap==0,gap,overlap[:,:,3],gap<=3],axis=-1)
        return np.stack([a[:,indexes==j].mean(1) for j in range(8)],axis=1)
    return np.stack([evaluate(s) for s in shifts],axis=1)
def save():
    fields()
    meta,pred,rows,labels=load()
    obj=labels!=16
    # Training-only labels. Every held silhouette and pose target is evaluated separately.
    trained=np.array([r['split']=='train' and r['noun'] not in RESERVED for r in rows])
    print('training',int(trained.sum()),'from',len(rows),flush=True)
    costs=measure(obj[trained],SHIFTS,False)
    np.savez_compressed(ROOT/'correction-scratch.npz',trained=trained,costs=costs)
    print('costs',costs.shape)
if __name__=='__main__':save()

