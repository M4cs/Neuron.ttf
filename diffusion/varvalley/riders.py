"""Offline illustration QA using Varbirds and Varmotion. No model or font output."""
from pathlib import Path
import hashlib,sys,json
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parent
DIFF=ROOT.parent
sys.path.insert(0,str(DIFF))
sys.path.insert(0,str(DIFF/'varbirds'))
from ink import Ink
from water import pelican
import varmotion as vm
import varvalley as vv

def compose(row,design):
    x,y=row['face']
    a=Ink(design,x=2*x,y=2*y)
    pelican(a)
    head,parts,marks=a.finish()
    assert marks['face']==row['face'] and marks['neck']==row['neck']
    lo,hi=vm.render(row)[:2]
    subject=vm.composite(lo,head,hi)
    for key in ['eye','beak']:
        u,v=marks[key]
        assert hi[round(v*2),round(u*2)]==16
        assert subject[round(v*2),round(u*2)]!=16
    return subject

def pilot(rows,scenes):
    layout=[]
    recipe=[]
    for k,design in enumerate(vm.COSTUMES):
        col=[]
        for t in [0,1]:
            variant=[0,2,5,3,7,1,6,4][k*2+t]
            scene_id=64+k*16+t*8+variant
            r=rows[scene_id]
            q=vm.controls(dict(action='cycling',gesture=[1,0,2,5,3,4,6,7][k*2+t],design=design,
                               color=['red','blue','silver','golden','purple','green','blue','red'][k*2+t]))
            design_id=[0,2,1,0,2,1,3,0][k*2+t]
            subj=compose(q,design_id)
            col.append(np.where(subj!=16,subj,scenes[scene_id]))
            recipe.append(dict(scene=scene_id,design=r['design'],split=r['split'],body=q['id'],bodySplit=q['split'],pelican=design_id))
        layout.append(col)
    image=np.vstack([np.hstack(q) for q in layout])
    def save(x,z,name):
        a=Image.fromarray(vv.PALETTE[x])
        a.resize((a.width*z,a.height*z),Image.Resampling.NEAREST).save(ROOT/name)
    save(image,3,'pelicans.png')
    save(layout[0][0],6,'pelican.png')
    (ROOT/'pelicans.json').write_text(json.dumps(recipe,indent=2)+'\n',encoding='utf8',newline='\n')

def audit(rows):
    masks=[]
    for r in vm.load().rows:
        if r['action']=='cycling' and r['color']=='blue':
            for j in range(4):masks.append(compose(r,j)==16)
    blockers=np.asarray(masks,dtype=bool)
    # Conservative lower bound for 96-scale visibility. Require all four high
    # samples to be the same band AND free of foreground.
    intact=blockers.reshape(-1,64,2,96,2).all(axis=(2,4))
    def minima(q,mask):
        return [int(mask[:,q==k].sum(1).min()) for k in range(1,9)]
    hi=[];lo=[]
    for r in rows:
        if not r['rainbow']:continue
        band=vv.bands(r)
        basic=band.reshape(64,2,96,2)
        crisp=np.where(basic.min((1,3))==basic.max((1,3)),basic[:,0,:,0],0)
        hi.append(minima(band,blockers))
        lo.append(minima(crisp,intact))
    report=dict(rows=len(hi),riders=len(masks),combinations=len(hi)*len(masks),bands=vv.PLAN['bands'],
        minVisible192=np.min(hi,axis=0).tolist(),minFullyVisible96=np.min(lo,axis=0).tolist(),
        motionSelection=vm.FREEZE['selection'],
        birdSources={k:hashlib.sha256((DIFF/'varbirds'/k).read_bytes().replace(b'\r\n',b'\n')).hexdigest() for k in ['ink.py','water.py']})
    report['full96misses']=int((np.array(lo)==0).sum())
    report['full192misses']=int((np.array(hi)==0).sum())
    report['skyRowsWithHiddenBand96']=[i+64 for i,counts in enumerate(lo) if min(counts)==0]
    report['skyRowsWithHiddenBand192']=[i+64 for i,counts in enumerate(hi) if min(counts)==0]
    print(report)
    (ROOT/'riders.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8',newline='\n')

if __name__=='__main__':
    rows,scenes=vv.load(None)
    pilot(rows,scenes)
    audit(rows)
