"""Free-standing bird bodies. The torso paths differ from the action costume rig."""
from ink import *

# (flight feather, wing shadow, wing surface, shoulder, breast, feet)
PLUMAGE={
 'pelican':[(N,A,I,W,W,O),(M,P,W,Y,W,R),(N,B,I,T,W,O),(K,M,O,Y,I,R)],
 'duck':[(B,M,O,I,W,O),(R,O,Y,W,Y,O),(M,R,Y,B,O,R),(B,A,I,W,W,O)],
 'seagull':[(N,A,I,W,W,O),(K,B,T,I,W,R),(B,A,I,W,W,Y),(N,B,A,I,W,R)],
 'eagle':[(K,N,M,O,W,Y),(K,M,O,Y,O,O),(K,N,B,I,I,Y),(K,N,B,W,W,Y)],
 'parrot':[(B,A,Y,R,R,M),(B,G,L,Y,L,O),(N,A,I,W,W,N),(B,G,L,Y,G,M)],
 'toucan':[(K,N,B,A,W,B),(K,N,G,B,Y,O),(N,B,G,L,Y,M),(K,N,V,B,O,B)],
 'puffin':[(K,N,B,N,W,O),(N,B,A,I,I,R),(K,N,B,Y,W,O),(K,N,B,V,W,R)],
 'owl':[(K,M,O,Y,Y,M),(B,A,I,W,W,B),(K,N,M,O,O,M),(M,O,Y,W,W,M)],
 'cardinal':[(N,M,R,O,R,M),(M,R,P,O,O,M),(K,M,R,O,R,N),(K,N,M,R,M,N)],
 'raven':[(K,N,B,A,N,N),(K,N,V,U,N,B),(K,N,V,B,N,N),(K,N,B,I,W,B)],
 'kingfisher':[(N,B,A,T,O,R),(K,N,B,A,W,M),(K,M,R,Y,Y,R),(K,N,I,W,W,N)],
 'penguin':[(K,N,B,Y,W,O),(N,B,I,W,I,M),(K,N,B,Y,W,O),(K,N,B,I,W,O)]
}

def leg(a,x,y,h,ink,web=False,near=True):
    a.layer(FEET)
    s=1 if near else -1
    c=ink if near else (M if ink not in (N,B) else K)
    m=O if ink==Y else (Y if ink in (R,O) else A)
    p=x+s*2
    a.l(K,6,x,y-h,p,y-4)
    a.l(c,3,x,y-h,p,y-4)
    a.l(m,1,x-1,y-h,p-1,y-4)
    if web:
        a.p(K,p-1,y-7,p-13,y-4,p-11,y-2,p-13,y,p-5,y+1,p-1,y,p+4,y,p+4,y-3)
        a.p(c,p-1,y-6,p-11,y-4,p-8,y-2,p-10,y,p-4,y,p,y-1,p+3,y-1,p+2,y-4)
        a.l(m,1,p-9,y-4,p-2,y-5,p,y-3)
        a.l(M if c!=M else K,1,p-8,y-1,p-3,y-3)
    else:
        a.l(K,4,p-9,y,p-8,y-3,p-1,y-5,p+3,y-4,p+5,y-1)
        a.l(c,2,p-8,y-2,p-6,y-3,p,y-4,p+4,y-2)
        a.l(K,3,p-2,y,p-3,y-3,p,y-4)
        a.d(m,p-1,y-5)
        a.d(m,p-8,y-3)
    a.at('nearFoot' if near else 'farFoot',p-3,y)

def wing(a,x,y,w,h,slope,colors,flap):
    a.layer(WING)
    dark,shadow,base,light,breast,feet=colors
    sign=-1 if flap else 1
    # The leading edge and overlapping primaries share a common direction.
    def pts(*p):
        q=[]
        for u,v in zip(p[::2],p[1::2]):
            q.extend([x+w*u,y+u*slope+sign*h*v])
        return q
    a.p(K,*pts(-.05,.21,.04,-.4,.23,-.67,.48,-.59,.78,-.33,1.1,-.35,.94,.08,1.02,.16,.78,.49,.5,.63,.15,.53))
    a.p(dark,*pts(-.04,.18,.05,-.37,.22,-.6,.48,-.53,.75,-.29,1.04,-.3,.84,.11,.96,.14,.76,.4,.43,.56,.13,.49))
    for i in range(4):
        u=1-i*.081;v=-.24+i*.21
        a.p(shadow,*pts(.26,.1,u*.68,v-.08,u,v-.1,u-.13,v+.06,u*.66,v+.13))
        a.l(base,1,*pts(.36,v*.78,u-.12,v-.02))
    a.p(base,*pts(-.01,.17,.03,-.27,.22,-.53,.43,-.48,.64,-.28,.78,-.3,.63,-.08,.74,-.06,.54,.16,.6,.23,.4,.4,.19,.43,.05,.33))
    a.p(light,*pts(.01,-.13,.09,-.37,.24,-.49,.47,-.39,.56,-.25,.36,-.21,.27,-.02,.1,.02))
    for k in range(3):
        u=.17+k*.09;v=.25-k*.14
        a.l(shadow,1,*pts(u-.06,v-.08,u,v+.02,u+.13,v-.03))
    a.at('wing',x,y)

def body(a,noun):
    j=a.j
    colors=PLUMAGE[noun][j]
    dark,shadow,base,light,breast,feet=colors
    water=noun in ('pelican','duck','seagull')
    upright=noun in ('penguin','puffin','owl')
    longtail=noun in ('cardinal','parrot','raven','kingfisher')
    legs=water or noun in ('puffin','penguin')
    if upright:
        cx,cy=a.select((4,36),(2,38),(5,37),(0,37))
        w,h=a.select((23,26),(26,25),(22,28),(20,28))
        if noun=='penguin':cx-=3;h+=3;w-=3
    elif water:
        cx,cy=a.select((22,42),(19,41),(22,40),(24,38))
        w,h=a.select((35,19),(32,22),(34,20),(37,19))
        if noun=='pelican':cy+=3
    else:
        cx,cy=a.select((12,37),(9,39),(14,37),(12,38))
        w,h=a.select((27,24),(29,24),(25,23),(29,22))
    fx=cx+(-4 if water else 0)
    footY=114-a.y
    a.at('ground',fx,footY)
    a.at('body',cx,cy)
    leg(a,fx-7,footY-3,footY-cy-h+11,feet,legs,False)
    leg(a,fx+7,footY,footY-cy-h+13,feet,legs,True)
    if not upright:
        a.layer(TAIL)
        length=30 if longtail else 15
        tx=cx+w+length;ty=cy+(a.select(12,19,-10,21) if longtail else a.select(-12,-5,-13,-7))
        a.p(K,cx+w-12,cy-10,tx,ty-6,tx-8,ty,tx+1,ty+4,tx-5,ty+7,cx+w-17,cy+12)
        a.p(dark,cx+w-10,cy-8,tx-2,ty-5,tx-13,ty,cx+w-10,cy+5)
        a.p(shadow,cx+w-14,cy-3,tx-2,ty+4,tx-6,ty+6,cx+w-12,cy+7)
        a.l(base,2,cx+w-9,cy-5,tx-6,ty-4)
        if longtail:a.l(light,1,cx+w-4,cy+1,tx-10,ty+4)
        a.at('tail',tx-4,ty)
    if upright and noun!='owl':
        a.layer(WING)
        a.p(K,-6,16,-20,23,-34,51,-22,44,-14,35)
        a.p(shadow,-10,20,-20,25,-31,48,-22,42,-15,34)
    a.layer(BODY)
    a.e(K,cx,cy,w+1,h+1)
    a.e(dark,cx,cy,w,h)
    a.e(shadow,cx-1,cy-1,w-1,h-1)
    a.e(base,cx-2,cy-3,w-3,h-3)
    a.e(breast,cx-w*.27,cy,w*.69,h*.91)
    a.p(breast,-8,9,8,8,cx+w*.44,cy-6,cx-1,cy+9,cx-w*.68,cy+8,-6,cy-3,-11,19)
    a.p(base,6,9,10,7,cx+w*.63,cy-h*.36,cx-4,cy+1,7,22)
    if water:
        a.l(shadow,2,-9,18,cx-w+3,cy-7,cx-w+4,cy+2)
        a.l(W,1,-6,19,cx-w+7,cy-5)
    elif noun=='owl':
        for row in range(3):
            for col in range(3):
                x=cx-14+col*8+(row%2)*3
                y=cy-6+row*8
                a.l(shadow,2,x-2,y,x,y+2,x+3,y-1)
    elif noun=='penguin':
        a.p(light,-9,13,-5,16,1,16,4,13,5,22,-4,26,-11,19)
        a.e(W,-3,cy+6,w*.61,h*.57)
    else:
        a.l(light,2,cx-w*.8,cy-6,cx-w*.67,cy+4,cx-w*.47,cy+11)
        if noun=='duck' and j==0:a.e(M,0,26,11,9)
    if noun=='penguin':
        a.layer(WING)
        tx=a.select(28,31,39,24)
        ty=a.select(57,47,26,60)
        a.p(K,10,18,18,21,tx,ty,tx-4,ty+2,12,45,7,26)
        a.p(B,12,19,17,23,tx-1,ty-1,tx-5,ty,13,41,9,26)
        a.p(N,12,22,tx-3,ty,14,42,10,29)
        a.at('wing',12,22)
    elif upright:
        wing(a,cx+3,cy-7,24 if j!=2 else 28,17,20 if j!=2 else 5,colors,j==2)
    elif water:
        wing(a,cx-5,cy-2,w+9,h+4,a.select(-5,-1,-20,6),colors,j==2)
    else:
        wing(a,cx-4,cy-7,w+8,h+1,a.select(14,10,-8,18),colors,j==2)
    if noun=='duck' and j==0:
        a.layer(WING)
        a.p(B,cx+10,cy,cx+30,cy-4,cx+21,cy+2,cx+11,cy+4)
        a.l(W,1,cx+12,cy+4,cx+22,cy+2,cx+29,cy-2)

def whole(noun,j,drawHead):
    x=79 if noun in ('pelican','seagull','duck') else 91 if noun in ('owl','puffin','penguin') else 80
    y=(35,38,33,34)[j]
    a=Ink(j,x,y)
    body(a,noun)
    drawHead(a)
    return a.finish()
