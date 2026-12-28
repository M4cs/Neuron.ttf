"""Deterministic offline pose normalization from workshop landmark annotations.
Keep all records private. No landmarks or training frames are provided at inference.
"""
from pose import *
import math
from PIL import ImageFilter
def align(r,x1,y1,x2,y2,span=19.,cy=30.):
    assert 0<=x1<x2<=24 and 0<=y1<16 and 0<=y2<16
    dx,dy=(x2-x1)*16,(y2-y1)*16
    mx,my=8*(x1+x2),8*(y1+y2)
    d=math.hypot(dx,dy)
    assert d>20
    # Choose an eye distance and slight translation to avoid padding.
    choices=[]
    for target in [span+t for t in (0.,2.,4.,6.,8.,10.,12.)]:
        a,b=dx/target,dy/target
        rx,ry=48*abs(a)+32*abs(b),48*abs(b)+32*abs(a)
        moveX=min(5.*d/target,max(-5.*d/target,min(384-rx,max(rx,mx))-mx)) if rx<=192 else 0.
        moveY=min(6.*d/target,max(-6.*d/target,min(256-ry,max(ry,my+(32-cy)*a))-my-(32-cy)*a)) if ry<=128 else 0.
        cx=mx-(32-cy)*b+moveX;centerY=my+(32-cy)*a+moveY
        ux=np.arange(.5,96,2)-48;uy=np.arange(.5,64,2)-32
        x=cx+a*ux[None,:]-b*uy[:,None];y=centerY+b*ux[None,:]+a*uy[:,None]
        missing=((x<0)|(y<0)|(x>=384)|(y>=256)).mean()
        cost=missing*100+abs(target-span)*.60+math.hypot(moveX,moveY)*target/d*.17
        choices.append((cost,missing,a,b,cx,centerY,target,moveX,moveY))
    cost,missing,a,b,cx,centerY,target,mox,moy=min(choices)
    pic=raw(r)
    pix=np.asarray(pic)
    # Soft extension confined to edges. Border padding does not repeat any eye.
    pad=450
    field=Image.fromarray(np.pad(pix,((pad,pad),(pad,pad),(0,0)),mode='edge'))
    matrix=(a/2,-b/2,pad+cx-48*a+32*b,b/2,a/2,pad+centerY-48*b-32*a)
    out=field.transform((192,128),Image.Transform.AFFINE,matrix,resample=Image.Resampling.BICUBIC)
    out=out.resize((96,64),Image.Resampling.LANCZOS)
    return np.asarray(out),dict(coverage=1-float(missing),distance=d,span=target,angle=math.degrees(math.atan2(dy,dx)),
              shift=[mox,moy],matrix=list(matrix),cost=float(cost))
def make(tag):
    root=ZONE/tag
    assert root.parent==ZONE and not (root/'inputs.json').exists()
    proof(root);src=inventory()
    ids=read(ZONE/'order.json');data=[];meta=[]
    for k in FAMILIES:
        assert ids[k]==[r['record'] for r in src[k]]
        f=ZONE/(k+'.txt')
        if not f.exists():continue
        shutil.copyfile(f,root/f.name)
        lines=[line for line in (root/f.name).read_text('utf-8-sig').splitlines() if line.strip() and not line.startswith('#')]
        assert len(set(i.split()[0] for i in lines))==len(lines)
        lst=[]
        for line in lines:
            i,*v=line.split();j=int(i)
            r=src[k][j]
            im,out=align(r,*map(float,v),span=18.5 if k=='cat' else 18.25,cy=30 if k=='cat' else 27)
            ok=out['coverage']>=.925 and out['span']<30 and abs(out['angle'])<=40
            lst.append((im,i,ok));data.append(im)
            meta.append(dict(category=k,index=j,source=r['record'],group=r['group'],hash=sha(im),usable=ok,**out))
        cols=10
        grid=Image.new('RGB',(100*cols,82*((len(lst)+cols-1)//cols)+24),'#102128')
        draw=ImageDraw.Draw(grid)
        for j,(img,idx,ok) in enumerate(lst):
            x=j%cols*100;y=j//cols*82;grid.paste(Image.fromarray(img),(x,y))
            draw.text((x+4,y+63),idx+('' if ok else ' check'),fill='#aeffee' if ok else '#ff7f65',font=typography(13))
        draw.text((8,grid.height-21),'Train only   /   labeled eye centers   /   Commons CC0   /   See CREDITS.txt',fill='white',font=typography(13))
        grid.save(root/(k+'.png'))
        print(k,len(lst),sum(u[-1] for u in lst),'unique groups',len({a['group'] for a in meta if a['category']==k and a['usable']}))
    x=np.stack(data)
    np.save(root/'raw.npy',x)
    put(root/'inputs.json',dict(inputs=meta,sha=sha(x),order=sha((ZONE/'order.json').read_bytes()),source='pd12/focused training only',split='development'))
if __name__=='__main__':make(sys.argv[1])
