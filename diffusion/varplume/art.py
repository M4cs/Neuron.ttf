"""Curved breast, fanned tail, joint-free wing contours and tapered bare feet."""
from ink import *
from pathlib import Path
from math import hypot,sin,cos,pi
from types import SimpleNamespace
from functools import lru_cache
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import varskeleton as rig
import varplume as vp

SHAPE={
# body radius, height, tail reach, primary cover, foot size
'waterfowl':(13,8.8,20,1.,1.),'raptor':(11.8,9.4,20,1.04,.9),
'songbird':(10.3,8.1,27,.88,.78),'penguin':(9.1,10.1,11,.74,1.),
'owl':(10.2,9.4,13,.88,.81),'swift':(9.4,7.8,23,.84,.72)}

@lru_cache(maxsize=24)
def equipment(action,j,color):
    return rig.layers(dict(action=action,gesture=j,design='ridge',color=color),mask=False)

def setup(action,design,j,color):
    coat=vp.PLAN['colorsEquipment'][vp.COLORS.index(color)]
    s=equipment(action,j,coat)
    a={k:list(t) for k,t in s.anchors.items()}
    x,y=a['face']
    x=max(24,2*round(x/2));y=max(16,2*round(y/2))
    if action=='driving' and (y>18 or x<50):y=16
    if action in ('cycling','riding'):y=min(y,18)
    a['face']=[x,y];a['neck']=[x,y+9]
    h,v=a['hip'];w,t,length,wing,foot=SHAPE[design]
    chauffeured=action=='driving'
    sleep=action=='sleeping'
    mount=action in ('cycling','riding')
    cx=mix(x,h,.64 if not sleep else .72)
    cy=mix(y+9,v,.50)
    if sleep:w+=3;t*=.79
    if chauffeured:w-=2;cy-=1
    if mount:
        cy-=1.2
        t-=.8
        if design=='penguin':t-=1
    if design=='owl':cx-=1
    dk,sh,base,lit,throat,band=RAMPS[color]
    return s,SimpleNamespace(a=a,action=action,design=design,j=j,color=color,coat=coat,
        fx=x,fy=y,n=y+9,h=h,v=v,x=cx,y=cy,w=w,t=t,length=length,wing=wing,foot=foot,
        car=chauffeured,sleep=sleep,mount=mount,dk=dk,sh=sh,base=base,lit=lit,throat=throat,band=band)

def tail(s,b):
    if b.car:return
    s.part('tail')
    x,y=b.x+b.w*.46,b.y
    length=b.length
    dy=(-4,-5,-7,-5,-3,-5,-7)[b.j] if b.mount else (-5,-2,4,7,-5,3,-4)[b.j]
    if b.design=='penguin':dy+=6
    if b.sleep:dy=2
    dx=min(length,91-x)
    n=3 if b.design=='penguin' else 5
    for k in reversed(range(n)):
        h=k-(n-1)/2
        u=x+dx-abs(h)*1.6;v=y+dy+h*2.1
        if b.design=='swift':u-=5-abs(h)*2
        if b.design=='owl':u+=h
        pts=curve((x,y-2),(x+dx*.55,y+dy*.4+h-2),(u,v))+curve((u,v),(x+dx*.68,y+dy*.8+h*2+2),(x,y+3))
        s.p(b.dk if k>2 else b.sh,pts,True)
        s.p(b.base if k<2 else b.band,curve((x+1,y-1),(x+dx*.48,y+dy*.38+h-1),(u-1,v))+[(x+dx*.58,y+dy*.64+h*1.3+.4)])
        s.l(b.lit,1,u-4,v-.2,u-1,v)

def torso(s,b):
    x,y,w,t=b.x,b.y,b.w,b.t
    fx,n=b.fx,b.n
    s.part('torso')
    s.oval(b.sh,x,y,w,t,True)
    s.oval(b.base,x-.5,y-.5,w-.8,t-.7)
    s.part('belly')
    s.oval(b.throat,x-w*.19,y+.6,w*.77,t-.95)
    # A continuous sweep from the base of the skull to the breast.
    s.part('chest')
    a=curve((fx-2.9,n-3),(x-w-2,n+.5),(x-w+.6,y+t*.19))
    p=curve((x-w+.6,y+t*.19),(x-w+.7,y+t*.92),(x-.1,y+t-.35))
    q=curve((x+1,y+t-.3),(x+w-2,y+t*.86),(x+w-1,y-1))
    r=curve((x+w-1,y-1),(x+w*.7,y-t-.4),(fx+2.4,n-4))
    s.p(b.base,a+p+q+r,True)
    s.p(b.throat,a+p+[(x+1,y+t-1),(x-4,y+2),(fx+2,n-1),(fx+2,n-4)])
    s.l(b.lit,2,fx-2,n-2,x-w+1,y+1,x-w+3,y+t*.57)
    s.p(b.sh,[(x-3,y+t-1),(x+w*.46,y+t*.74),(x+w*.83,y+1),(x+4,y+t*.3)])
    s.p(b.base,[(x-6,y+1),(x+3,y+2),(x+w-1,y),(x+5,y+t*.7),(x+3,y+t*.45),(x,y+t*.8),(x,y+t*.48),(x-4,y+t*.65)])
    for k in range(3):
        u=x+1+3*k;v=y+t*.44-1.4*k
        s.l(b.lit,1,u-1,v,u+1,v+.5,u+3,v-.5)
    if b.design=='owl':
        for k in range(4):
            u=x-6+k*2;v=y+4+(k%2)*1.8
            s.l(b.sh,2,u-1,v,u,v+.8,u+1,v)

def legs(s,b,side):
    if b.car or b.sleep:return
    near=side=='near'
    web=b.design in ('waterfowl','penguin')
    s.part(side+'Leg')
    x,y=b.a[side+'Foot']
    hx=b.h+(1 if near else -4);hy=b.v-2
    kx,ky=b.a[side+'Knee']
    kx=mix((hx+x)/2,kx,.49)
    ky=mix((hy+y)/2,ky,.56)
    # A narrowing tarsus. A shallow bend replaces the human knee path.
    c=O if near else R
    # A rounded webbed thigh tapers into the thinner plated shank.
    kx+=1.35 if web else .6
    s.l(K,7,hx,hy,kx,ky,x,y)
    s.l(c,5,hx,hy,kx,ky,x,y)
    s.l(Y if near else O,2,hx-.5,hy,kx-.5,ky,x-.5,y)
    if b.mount:
        s.p(b.sh,curve((hx-3,hy-1),(kx-3,ky-2),(kx,ky-.65))+curve((kx,ky-.65),(kx+2.6,ky-3),(hx+3,hy-2)),True)
        s.p(b.throat,curve((hx-2.6,hy-2),(kx-2.5,ky-2),(kx-.2,ky-1))+[(kx+1,ky-3),(hx,hy-1)])
    for t in (.37,.67):
        u,v=point((kx,ky),(x,y),t)
        s.l(M,1,u+.1,v,u+1,v-.5)
    s.part(side+'Foot')
    contact=b.a.get(side+'Pedal',b.a.get(side+'Peg',b.a.get(side+'Contact',[x,y+2.5])))
    u,v=contact
    wide=b.foot*(1 if near else .94)
    if web:
        z=u-7.35*wide
        s.poly(c,x-1,y-1,x-2,y-.4,z+1.3,v-3.6,z+2.3,v-2.1,z,v-1.5,
               z+2.8,v-.7,z+2,v+.3,z+4.5,v-.15,u-.9,v+.25,u+1.6,v-.5,x+1,y-.6,edge=True)
        s.poly(Y if near else O,x-1,y-.7,z+1.3,v-3.6,z+2.6,v-2.5,u-1,v-1.5,z+.3,v-1.5,
               z+3.4,v-1.1,z+2.3,v+.15,u-.3,v-.9)
        s.l(M,1,z+2.3,v-2.1,u-.9,v-1.45,z+3,v-1)
        s.l(R,1,x,y-.5,u+.6,v-1)
    else:
        for xx,w in ((u-5,2),(u-2,1),(u+2,1)):
            s.l(K,5,x,y-.5,xx,v-1.7,xx-.5,v)
            s.l(c,3,x,y-.5,xx,v-1.7,xx-.5,v)
            s.l(Y,1,x,y-1,xx,v-1.9)
            s.l(K,2,xx-.5,v,xx,v+1)

def wing(s,b,side):
    near=side=='near';x,y=b.x,b.y
    sx,sy=b.a[side+'Shoulder'];ex,ey=b.a[side+'Elbow'];tx,ty=b.a[side+'Grip']
    if near:sx=x+2;sy=y-2.3
    else:sx,sy=mix(sx,x,.25),y-1.4
    # A continuous, tapered airfoil. Bend the span towards the gesture control.
    if b.mount or b.car:ey=max(ty+3,ey)
    else:ex=mix((sx+tx)/2,ex,.7);ey=mix((sy+ty)/2,ey,.7)
    span=max(1,hypot(tx-sx,ty-sy))
    nx=(ty-sy)/span;ny=(sx-tx)/span
    if ny<0:nx,ny=-nx,-ny
    size=b.wing*(1 if near else .83)
    if span<10:size*=.77
    def at(t,u):
        a=(1-t)**2;h=2*t*(1-t);k=t*t
        return (a*sx+h*ex+k*tx+u*nx*size,a*sy+h*ey+k*ty+u*ny*size)
    def path(*points):return [at(t,r) for t,r in zip(points[::2],points[1::2])]
    s.part(side+'Wing')
    high,mid,low=(b.lit,b.base,b.sh) if near else (b.base,b.sh,b.dk)
    if b.design=='penguin':
        s.p(b.dk,curve(at(-.04,-1),at(.42,-6),at(1.02,-.5))+curve(at(1.02,-.5),at(.39,7),at(-.04,1)),True)
        s.p(low,curve(at(-.04,-.8),at(.42,-5.0),at(.99,-.5))+curve(at(.99,-.5),at(.42,4.7),at(.02,.7)))
        s.p(mid,curve(at(-.04,-.8),at(.46,-4.5),at(.97,-.7))+[at(.3,.5)])
        s.l(high,1,*at(.02,-1),*at(.35,-2.4),*at(.68,-1.8))
        return
    flight=not (b.mount or b.car or b.sleep) and span>13
    if flight:
        # Open primaries along the outer sweep, with separate pointed tips.
        for k in reversed(range(5)):
            u=.99-k*.072
            off=-2+k*2.12
            tip=at(u,off)
            fan=curve(at(.07,-1),at(.57,off*.37-2.1),tip)+curve(tip,at(.6,off*.88+2.3),at(.06,2.3))
            s.p(low,fan,True)
            s.p(mid,curve(at(.23,0),at(.69,off*.56),at(u-.03,off))+
                [at(.44,off*.61+1.25)])
            if k<4:s.l(high,1,*at(.36,off*.46),*at(u-.09,off-.3))
        s.p(mid,path(-.07,-.5,.02,-2.5,.33,-3.5,.55,-2,.44,-1,.53,0,.33,1,.32,2.5,.15,3.1,.01,1.5))
        s.p(high,path(.02,-1,.08,-2.4,.32,-3.1,.44,-2,.19,-1.1))
        for k in range(2):
            s.l(low,1,*at(.13+k*.12,.1),*at(.21+k*.12,1.0),*at(.30+k*.12,.2))
        return
    s.p(low,path(-.08,-1,.03,-3,.22,-3.3,.47,-3.4,.72,-2.6,1,-.7,1,1.5,.77,3.5,.45,4,.21,3.5,.08,2.5),True)
    for k in reversed(range(4)):
        offset=-2.4+k*1.3
        end=1.01-k*.095
        pts=path(.12,offset*.4,.42,offset-1.1,end-.2,offset-.9,end,offset*.83,end-.11,offset+.91,.34,offset+1.35)
        s.p(low if k==3 else mid,pts,True)
        s.p(high if k<2 else b.band,path(.27,offset-.4,end-.21,offset-.75,end-.08,offset*.87,end-.28,offset+.1))
    s.p(mid,path(-.075,-.8,.01,-2.7,.19,-3.3,.46,-2.7,.64,-1.7,.54,-.5,.62,.7,.42,1.2,.43,2.2,.23,2.7,.06,2))
    s.p(high,path(-.03,-1,.04,-2.4,.18,-3,.4,-2.3,.5,-1.8,.31,-1.6,.23,-.85,.1,-1.1))
    for k in range(2):
        p=path(.12+k*.14,.2,.21+k*.14,1.0,.30+k*.14,.25)
        s.l(low,1,*(c for v in p for c in v))

def grip(s,b,side):
    if not (b.mount or b.car):return
    s.part(side+'Hand')
    x,y=b.a[side+'Grip']
    near=side=='near'
    low,mid,hi=(b.sh,b.base,b.lit) if near else (b.dk,b.sh,b.base)
    s.poly(low,x-2,y-.5,x-.4,y-2.5,x+3,y-1.2,x+3.3,y+1,x+1.5,y+2,x-1.8,y+1,edge=True)
    for k in range(3):
        u=x-2.1+k*1.6
        s.poly(mid,u,y,u+.7,y-1.4,u+2,y-1.5,u+1.4,y+.4,u+.5,y+1.7)
        s.l(hi,1,u,y,u+.7,y-1,u+1.4,y-1.4)

def draw(action,design,j,color):
    e,b=setup(action,design,j,color)
    s=Plane(rig.PARTS);f=Plane(rig.PARTS)
    s.overlay(e,'background')
    tail(s,b)
    if b.mount and action=='riding':legs(s,b,'far')
    s.overlay(e,'frame')
    if action=='cycling':s.overlay(e,'seat')
    if action!='riding':legs(s,b,'far')
    wing(s,b,'far')
    if not b.car:grip(s,b,'far')
    legs(s,b,'near')
    torso(s,b)
    if action!='cycling':s.overlay(e,'seat')
    s.overlay(e,'binding')
    f.overlay(e,'cover')
    if b.design=='waterfowl' and not b.sleep:
        # Short throat bridge occludes the lower outline of the independent portrait.
        fx,n=b.fx,b.n
        f.part('chest')
        f.poly(b.throat,fx-2.5,n-1,fx+1,n-1,fx+3,n+1.4,fx+.4,n+1.7,fx+.2,n+2.6,
               fx-2.3,n+1.8,fx-2,n+3,fx-3.4,n+1.6)
        f.l(b.lit,1,fx-2,n,fx-2.6,n+1.5,fx-1,n+2.5)
    # In the overhead sweep the feathers arc behind the head.
    wing(s if b.action in ('dancing','jumping') and b.a['nearGrip'][1]<b.fy else f,b,'near')
    f.overlay(e,'controls')
    if b.car:grip(f,b,'far')
    grip(f,b,'near')
    f.overlay(e,'door')
    back,bp=s.output();front,fp=f.output()
    return back,front,bp,fp,b.a
