"""Authored side-facing pose family. All anchors in native 192×128 coordinates."""
import numpy as np
ACTIONS=('eating','holding','drinking','carrying','throwing','catching','reading','lifting')
DESIGNS=('wizard','robot','fox','rabbit','cat','red panda','toad','dog','bear','bird','pelican')
COLORS=dict(zip(DESIGNS,('purple','silver','red','blue','golden','red','green','brown','brown','blue','white')))
GESTURES=tuple(range(6))
TRAIN=(0,1,2,3,4)
HELD=(5,)
PALETTE=np.array([[23,20,38],[56,50,81],[116,73,151],[187,131,217],[119,56,70],[222,87,72],[255,150,84],[255,210,119],[255,241,201],[23,75,99],[37,138,150],[99,206,191],[182,231,219],[82,132,78],[178,207,95],[250,148,171]],dtype='u1')
# Offset of the visible profile lip from the local face landmark. Source portraits never enter this generator.
LIP={'wizard':(-19,13),'robot':(-16,9),'fox':(-24,9),'rabbit':(-17,8),'cat':(-17,8),'red panda':(-19,8),'toad':(-19,7),
     'dog':(-5,13),'bear':(-5,11),'bird':(-35,2),'pelican':(-34,6)}
def P(x,y):return [int(round(x)),int(round(y))]
def snap(x):return int(4*round(x/4))
def controls(row=None,seed=0,**kw):
    a={**(row or {}),**kw}
    d=a.get('design',a.get('actor','wizard'))
    action=a.get('action','eating');g=int(a.get('gesture',seed%6))
    if d not in DESIGNS or action not in ACTIONS or g not in GESTURES:raise ValueError((action,d,g))
    if a.get('color',COLORS[d])!=COLORS[d]:raise ValueError('Expected natural coat color for '+d)
    def f(*x):return x[g]
    w=d=='wizard';robot=d=='robot';bird=d in ('bird','pelican')
    # Six movement states. The last is a held forward lean with the lead foot planted.
    idx=ACTIONS.index(action)
    x=f(104,100,108,100,104,108)
    y=f(44,48,40,52,44,48)
    stride=f(13,8,17,14,11,19)
    if action in ('throwing','catching'):x+=8
    if action=='lifting':x+=4;y=f(60,56,64,56,60,64)
    if d=='toad' and action!='lifting':y+=4
    if bird and action in ('eating','drinking'):x+=8
    if d=='pelican' and action!='lifting':y=max(40,y-4)
    if robot and action!='lifting':y=max(40,y-4)
    x=snap(x);y=snap(y)
    hx=x+f(7,13,0,16,4,11)
    hy=f(94,97,92,99,94,96)+(3 if d=='toad' else 0)
    if action in ('carrying','throwing','catching'):stride+=7
    if action=='carrying':hx+=3
    if action=='throwing':hx-=4
    if action=='lifting':hx=x+f(6,9,-2,12,4,7);hy+=6
    if w:hx+=4
    u,v=LIP[d];mx,my=x+u,y+v
    # Grip convention for a ~34px prop on a 48px transparent stamp.
    mode='cradle';two=True
    if action=='eating':
        px=mx-f(12,13,10,13,12,11);py=my+f(7,9,5,8,6,8)
        if w:py+=1
        if d=='dog':px-=2;py+=2
    elif action=='drinking':
        px=mx-f(9,10,7,12,9,11);py=my+f(14,12,15,13,11,14)
        if d in ('dog','bear'):px-=2
        mode='grip'
    elif action=='holding':
        px=x-f(44,52,32,44,56,40);py=y+f(24,14,32,28,6,20)
        if bird and py-y<=20:px-=4
        two=g not in (1,4);mode='grip'
    elif action=='carrying':
        px=x-f(28,36,24,40,32,36);py=y+f(36,32,40,32,44,36)
        if w:px-=4
        if bird and py-y<35:px-=4
    elif action=='throwing':
        px=x-f(68,72,64,72,72,68);py=y+f(-8,-12,8,-4,-16,4);mode='release';two=False
    elif action=='catching':
        px=x-f(48,52,48,56,52,48);py=y+f(0,-8,16,4,-12,8);mode='open'
        if bird:px-=4
    elif action=='reading':
        px=x-f(32,40,28,36,44,32);py=y+f(32,28,36,28,28,32);mode='grip'
        if w or bird:px-=4
    else:
        px=x-f(36,44,28,40,48,36);py=f(24,24,28,24,24,24)
        if w:px-=8
    px=snap(max(24,min(168,px)));py=snap(max(24,min(104,py)))
    if action=='throwing':
        near=P(px+26,py+8);far=P(hx+f(37,34,47,32,39,42),y+f(30,18,22,39,28,16))
    elif mode=='open':
        near=P(px+14,py+13);far=P(px-13,py+14)
    elif mode=='grip':
        near=P(px+13,py+f(6,7,4,8,6,7));far=P(px-13,py+f(7,5,9,6,10,9)) if two else P(hx+27,hy+2)
    else:
        near=P(px+11,py+11);far=P(px-11,py+11)
    sy=y+(24 if w else 20)+(3 if d=='pelican' else 0)
    if robot:sy=y+22
    if action=='lifting':sy=y+16
    sx=x+int(.4*(hx-x))
    ns=P(sx+9,sy+3);fs=P(sx-12,sy+2)
    if action=='lifting':
        ne=P(x-17+f(2,7,-1,3,1,-3),y-5)
        fe=P(px-17,round(.5*(py+sy))+7)
    elif action in ('throwing','catching'):
        ne=P((ns[0]+near[0])*.51-6,(ns[1]+near[1])/2+f(6,11,12,18,5,14))
        fe=P(hx+25,y+19) if mode=='release' else P((fs[0]+far[0])*.5-5,sy+12)
    else:
        ne=P(.68*ns[0]+.32*near[0]+f(5,1,-3,7,-1,4),min(108,max(sy+15,near[1]+f(11,12,5,10,14,6))))
        fe=P(.43*fs[0]+.57*far[0]-f(3,8,4,8,2,4),min(108,max(sy+15,far[1]+10))) if two else P(hx+25,hy-12)
    # Stance. The far and near feet exchange lead for the walking variants.
    walking=action=='carrying'
    lead=f(0,1,1,0,1,0)
    foot1=P(hx-stride-4,117-(f(1,0,6,0,5,0) if walking else 0))
    foot2=P(hx+stride-1,118-(f(5,4,0,7,0,8) if walking else 0))
    if action=='throwing':foot1[0]-=4;foot2[1]-=3
    if action=='catching':foot1[0]-=3
    ff,nf=(foot2,foot1) if lead else (foot1,foot2)
    contact=P(near[0]-3,near[1]-2)
    farContact=P(far[0]+3,far[1]-2)
    anchors=dict(face=P(x,y),mouth=P(mx,my),prop=P(px,py),hip=P(hx,hy),neck=P(x+2,y+16),nearShoulder=ns,farShoulder=fs,
        nearGrip=near,farGrip=far,nearElbow=ne,farElbow=fe,nearFoot=nf,farFoot=ff,contact=contact,farContact=farContact)
    return dict(id=((idx*len(DESIGNS)+DESIGNS.index(d))*6+g),design=d,color=COLORS[d],action=action,gesture=g,
                face=anchors['face'],prop=anchors['prop'],contact=contact,anchors=anchors,contactMode=mode,
                contacts=[contact,farContact] if two else ([] if mode=='release' else [contact]),twoHands=two,split='test' if g in HELD else 'train')

