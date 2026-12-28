"""Supervise four shareable actions. Whole named subject/action pairs are withheld.
This is deliberately a transfer study rather than a reconstruction-only score.
"""
from varactor import *
import wondercast as wc
DIR=DATA/'verbs'
def row(actor,design,verb,color,pose,canvas=None):
    return dict(actor=actor,design=design,action=verb,color=color,gesture=pose,canvas=canvas if verb=='painting' else None)
def normalize(r,training=False):
    # The first and second categorical factors denote actor design and action.
    # The remaining indices retain the same learner as the rider experiment.
    act=r['action'];a=r['actor']
    item=dict(robot=a+'/'+r['design'],bike=act,paint=r.get('canvas') or 'none',color=r['color'],light='base',
              lean=r['gesture'],bend=0,reach=0,pitch=0,gesture=0)
    if training:
        q=r['anchors']
        end={'eating':('bowl','lift'),'pouring':('spout','cupLip'),'holding':('gemCenter','gemTip'),'painting':('paintCenter','brushTip')}[act]
        item['anchors']=dict(zip(ANCHORS,[q[k] for k in ('face','neck','hip','nearElbow','nearGrip','farGrip','mouth','nearFoot',*end)]))
    return item
def trainset(ds):
    data=[];images=[]
    for r in ds.rows:
        if r['split']!='train' or r['facing']!='left':continue
        assert r['action'] not in wc.ACTORS[r['actor']]['held'] and r['design'] in wc.ACTORS[r['actor']]['train']
        data.append(normalize(r,True));images.append(ds.idx[r['id']])
        if r['action']=='painting':
            swap=dict(r,canvas='landscape' if r['canvas']=='wizard' else 'wizard')
            im,_,q=wc.render(swap)
            data.append(normalize(dict(swap,anchors=q),True));images.append(im)
    assert len(data)==len({hashrow(d) for d in data})
    return data,np.array(images)
def validate(ds):
    net=Outline(DIR,'cuda')
    rows=[r for r in ds.rows if r['split']=='test_action' and r['facing']=='left' and r['gesture']<7]
    x=[normalize(r) for r in rows];net.annotate(x)
    ref=true_pts([normalize(r,True) for r in rows])
    pred=torch.cat([net.raw(x[i:i+24]).argmax(-1).cpu() for i in range(0,len(x),24)]).numpy().astype('u1')
    obs=np.array([ds.idx[r['id']] for r in rows])
    mask=np.array([ds.masks[r['id']] for r in rows])
    labels={}
    panels=[]
    for pair in dict.fromkeys((r['actor'],r['action']) for r in rows):
        idx=[i for i,r in enumerate(rows) if (r['actor'],r['action'])==pair]
        a,b=obs[idx],pred[idx];p=a<16;q=b<16
        def score(m):return float((a[m]==b[m]).mean()) if m.any() else None
        val=dict(n=len(a),ink=score(p),maskIoU=float((p&q).sum()/(p|q).sum()),character=score(mask[idx]==1),
                 tool=score(mask[idx]==2),anchorMAE=float(abs(ref[idx]-true_pts([x[i] for i in idx])).mean()))
        labels['/'.join(pair)]=val
        print(pair,val,flush=True)
        panels.append(np.hstack([pic for i in [0,14,39] for pic in [a[i],b[i]]]))
    put(DIR/'transfer.json',labels)
    Image.fromarray(np.vstack([PALETTE,[247,226,187]]).astype('u1')[np.vstack(panels)]).save(DIR/'transfer.png')
def run():
    ds=wc.load()
    assert np.array_equal(wc.PALETTE,PALETTE)
    DIR.mkdir(parents=True,exist_ok=True)
    rows,images=trainset(ds)
    put(DIR/'plan.json',dict(sources=wc.ACTORS,train=1120,rows=len(rows),extra=len(rows)-1120,
        data=sha256(images.tobytes()).hexdigest(),selection=hashrow(rows),control='one direction, full training gestures 0..6 + matched painting swaps'))
    train(DIR,rows,images,steps=13000,required=set(C for a in wc.COLORS.values() for C in a))
    validate(ds)
if __name__=='__main__':run()
