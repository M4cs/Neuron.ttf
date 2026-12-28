"""Offline registration diagnostics. Native label composition only, no training or font generation."""
import json,base64,hashlib,subprocess,os,sys
from pathlib import Path
for key in ('OPENBLAS','MKL','OMP'):os.environ[key+'_NUM_THREADS']='1'
os.environ['CUDA_VISIBLE_DEVICES']='-1';sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import numpy as np
import varsages as vs
import varhandling as hands
import varsnacks as prop
pilot='--pilot' in sys.argv
src=ROOT/('pilot' if pilot else 'out')
rows,heads=vs.load(None,pilot=pilot)
assert np.array_equal(vs.PALETTE,prop.PALETTE) and np.array_equal(vs.PALETTE,hands.PALETTE)
objects,tiles=prop.load('train',extended=True)
bank={(r['noun'],r['layout']):x for r,x in zip(objects,tiles)}
def ghost(tile,origin,point):
    image=np.full((128,192),16,'u1')
    x,y=np.subtract(point,origin)
    h,w=tile.shape
    image[y:y+h,x:x+w]=tile
    return image
def stack(*layers):
    p=layers[0]
    for layer in layers[1:]:p=np.where(layer<16,layer,p)
    return p
bodies={}
def compose(layout,action,gesture,item,old=False):
    key=action,gesture
    if key not in bodies:
        r=hands.controls(action=action,design='wizard',gesture=gesture)
        bodies[key]=r,hands.render(r)
    r,(back,front)=bodies[key]
    obj=ghost(bank[item,gesture%3],(24,24),r['prop'])
    portrait=ghost((earlier if old else heads)[layout],vs.FACE,r['face'])
    pix=stack(back,portrait,obj,front)
    assert len(portrait[portrait<16])==int(((earlier if old else heads)[layout]<16).sum())
    st={}
    if not old:
        assert np.array_equal(np.subtract(vs.MOUTH,vs.FACE)+r['face'],r['anchors']['mouth'])
        for name in ('nearEye','farEye','nose','ear','mouth'):
            x,y=np.subtract(rows[layout][name],vs.FACE)+r['face']
            st[name]=bool(obj[y,x]==16 and front[y,x]==16)
        st['faceVisible']=round(float(((portrait<16)&(obj==16)&(front==16)).sum()/(portrait<16).sum()),6)
        st['bodyConnected']=bool(((back<16)&(portrait<16)).any())
        st['grips']=[]
        yy,xx=np.where((obj<16)&(front<16))
        for x,y in r['contacts']:st['grips'].append(bool(((xx-x)**2+(yy-y)**2<=100).any()))
        y,x=np.where((obj!=16)&(front==16))
        u,v=r['anchors']['mouth']
        st['distance']=round(float(np.sqrt(np.min((y-v)**2+(x-u)**2))),3)
    return pix,st
def sheet(title,items,crop,scale,cols):
    x,y,w,h=crop
    labels=[k[0] for k in items]
    images=np.stack([k[1][y:y+h,x:x+w] for k in items])
    assert images.shape==(len(labels),h,w)
    return dict(name=title,labels=labels,data=base64.b64encode(images.tobytes()).decode(),w=w,h=h,scale=scale,cols=cols)
def report():
    series=[]
    for i in range(4):
        for action,foods in [('eating',['blackberry','red-apple','banana','pizza','carrot','strawberry','watermelon','taco']),('drinking',['coffee-mug','water-bottle','glass-of-milk']),('holding',['blackberry','gem-stone']),('reading',['open-book'])]:
            for item in foods:
                for g in range(6):
                    pix,stats=compose(i,action,g,item)
                    series.append(dict(design=rows[i]['design'],action=action,gesture=g,layout=i,item=item,**stats))
    summary={}
    for key in ('train','held','all'):
        seq=[v for v in series if key=='all' or (key=='train')==(v['layout']<3 and v['gesture']<5)]
        eat=[r for r in seq if r['action']=='eating']
        summary[key]=dict(count=len(seq),bothEyes=sum(s['nearEye'] and s['farEye'] for s in seq),
            nearEye=sum(s['nearEye'] for s in seq),farEye=sum(s['farEye'] for s in seq),overlapTorso=sum(s['bodyConnected'] for s in seq),
            minFaceVisible=min(s['faceVisible'] for s in seq),eating=len(eat),eatingMouthCovered=sum(not s['mouth'] for s in eat),
            maxFoodDistance=max(s['distance'] for s in eat),allVisibleContacts=sum(all(s['grips']) for s in seq))
    print(summary)
    data=(json.dumps(dict(summary=summary,rows=series),sort_keys=True,separators=(',',':'))+'\n').encode()
    if '--check' in sys.argv:assert data==(src/'registration.json').read_bytes()
    else:(src/'registration.json').write_bytes(data)
    return series
if __name__=='__main__':
    rec=report()
    if '--check' in sys.argv:raise SystemExit
    with np.load(ROOT.parent/'varhandling/portrait-cache.npz') as cached:earlier=cached['wizard']
    boards=[]
    items=[]
    for action,noun,g in [('eating','blackberry',1),('eating','red-apple',0),('drinking','coffee-mug',2),('holding','gem-stone',3)]:
        for i,r in enumerate(rows):
            items.append((r['design']+' / '+noun,compose(i,action,g,noun)[0]))
    boards.append(sheet('poses',items,(21,0,161,128),2,4))
    items=[]
    for action,noun,g in [('eating','blackberry',1),('holding','gem-stone',0)]:
        items.append(('Earlier crop',compose(1,action,g,noun,True)[0]))
        items.extend((r['design'],compose(i,action,g,noun)[0]) for i,r in enumerate(rows[:3]))
    boards.append(sheet('exchange',items,(28,0,148,128),2,4))
    args=['node','proof.mjs','--poses']+(['--pilot'] if pilot else [])
    subprocess.run(args,cwd=ROOT,input=json.dumps(boards).encode(),check=True)
