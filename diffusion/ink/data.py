"""Create labeled categorical training data. This module and its source art
are never imported by the Node font compiler.
"""
from pathlib import Path
import base64,sys,json,time
import numpy as np
HERE=Path(__file__).resolve().parent
root=HERE/'out'
root.mkdir(exist_ok=True)
A=HERE.parent/'atlas'
W,H=72,48
N=W*H
num=152
train_n=128
x=np.arange(W,dtype=np.float32)[None,None,:]+.5
y=np.arange(H,dtype=np.float32)[None,:,None]+.5

def objects():
    V=json.loads((A/'out/vocab.json').read_bytes())
    shapes=json.loads((A/'out/shapes.json').read_bytes())
    # Class 0 means no subject. The label on the training array is
    # 0 where the scene is visible and 1..4 for four subject tones.
    names=['none']
    items=[np.zeros((num,H,W),np.uint8)]
    for j,(name,category,_,_) in enumerate(V['objects']):
        s,palette,raw=shapes[name]
        pix=np.frombuffer(base64.b64decode(raw),np.uint8).reshape(s,s)
        rng=np.random.default_rng(27407+j)
        def g(sigma):return rng.normal(0,sigma,(num,1,1)).clip(-2.1*sigma,2.1*sigma).astype(np.float32)
        # Small continuous rotations and shifts. A new subpixel phase, ink
        # response and scale are drawn independently on every observation.
        size=41.4+g(.34)
        cx=(W/2)+g(.14)
        cy=(H/2)+g(.14)
        angle=g(.009)
        def nearest(dx,dy):
            xx=x-cx+dx; yy=y-cy+dy
            u=np.floor(s/2+(xx-angle*yy)*s/size).astype(np.int32)
            v=np.floor(s/2+(yy+angle*xx)*s/size).astype(np.int32)
            return np.where((u>=0)&(u<s)&(v>=0)&(v<s),pix[np.clip(v,0,s-1),np.clip(u,0,s-1)],0)
        radiance=np.array(palette,dtype=np.float32)@np.array([.26,.575,.165],np.float32)
        upper=max(radiance.max(),145)
        floor=min(65,radiance.min())
        levels=np.r_[0.,np.clip(.07+.89*(radiance-floor)/(upper-floor),.06,.99)].astype('float32')
        center=nearest(0,0)
        taps=np.stack([nearest(dx,dy) for dx in [-.3,.3] for dy in [-.3,.3]])
        support=(taps!=0).sum(0)+(center!=0)*2
        value=(levels[taps].sum(0)+2*levels[center])/np.maximum(1,support)
        occupancy=support>=3
        inkpad=np.pad(occupancy,((0,0),(1,1),(1,1)))
        border=inkpad[:,:-2,1:-1]|inkpad[:,2:,1:-1]|inkpad[:,1:-1,:-2]|inkpad[:,1:-1,2:]
        value+=g(.021)+.07*(.52-y/H)+.04*(.5-x/W)
        inner=(np.where(taps>0,levels[taps],1.)<.22).sum(0)
        deep=(np.where(taps>0,levels[taps],1.)<.13).sum(0)
        value=np.where((inner>=2)&(value<.64),value*.32,value)
        ink=2+(value>.399).astype('uint8')+(value>.805).astype('uint8')
        # Very dark interior strokes (eyes, seams) remain the darkest tone.
        layer=np.where(occupancy,np.where((value<.155)|(deep>=1)|(levels[center]<.14),1,ink),border.astype('uint8'))
        names.append(name);items.append(layer.astype(np.uint8))
        if j%150==0:print('Observations',j,flush=True)
    np.save(root/'object-data.npy',np.stack(items))
    (root/'subjects.json').write_text(json.dumps(names))
    print(len(names),'subjects')
def scenes():
    sys.path.insert(0,str(A))
    from field import subjects,landscape
    # Scene 0 is a studio paper background. The trained denoiser is always
    # responsible for all pixels, including those outside the subject.
    names=['paper']+subjects
    field=np.empty((len(names),num,H,W),np.uint8)
    rows=np.arange(H*4).reshape(H,4)
    cols=np.arange(W*5).reshape(W,5)
    sy=np.floor((rows+.5)*108/(H*4)).astype(int)
    sx=np.floor((cols+.5)*192/(W*5)).astype(int)
    X=np.arange(192)[None,:];Y=np.arange(108)[:,None]
    for j,scene in enumerate(names):
        rng=np.random.default_rng(26171+j)
        for i in range(num):
            if scene=='paper':
                field[j,i]=np.where(y[0]<41,3,2)
                continue
            lab=landscape(scene,272123+j*257+i)
            color=np.array([0.,2.05,1.59,1.06,.5,.04,2.92,1.86,3.],np.float32)[lab]
            night=scene in ('space','moon','graveyard','cave','camp','city','street','lab','stage')
            sky=np.clip((Y+7)/35,.2,1.8)+(0 if night else .99)
            if not scene in ('space','moon','underwater','sky','stage'):
                r=((X-124-rng.normal(0,2))**2+(Y-27-rng.normal(0,1))**2)**.5
                sky=np.where(r<rng.uniform(12,16),3.,sky)
            if scene in ('space','moon'):sky=np.where(rng.random((108,192))>.996,3.,.05)
            color=np.where(lab==0,sky,color)
            cells=color[sy[:,:,None,None],sx[None,None,:,:]]
            m=cells.mean((1,3));high=(cells>2.5).sum((1,3))
            mid=np.where(high>=5,np.maximum(m,2.5),m)
            mid+=rng.normal(0,.045,mid.shape)
            field[j,i]=np.clip(np.round(mid),0,3)
        if j%8==0:print(scene,flush=True)
    np.save(root/'scene-data.npy',field)
    (root/'scenes.json').write_text(json.dumps(names))
if __name__=='__main__':
    start=time.time()
    if 'scene' not in sys.argv:objects()
    if 'object' not in sys.argv:scenes()
    print('Seconds',round(time.time()-start,2))
