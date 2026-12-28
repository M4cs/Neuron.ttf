"""Original Duskbound body study. No portrait, prop, phrase, scene or source-render path."""
from .pose import controls
from .ink import *
# shadow, main hue, lit plane, rim, bib, glove, glove light
COAT={
'wizard': (N,V,U,P,U,O,Y),'robot':(N,B,A,I,T,A,I),
'fox':(M,R,O,Y,W,N,M),'rabbit':(B,A,T,I,W,T,I),'cat':(M,O,Y,W,W,O,Y),
'red panda':(M,R,O,Y,N,N,M),'toad':(B,G,L,Y,Y,G,L),
'dog':(N,M,O,Y,I,N,M),'bear':(M,R,O,Y,Y,M,O),
'bird':(N,B,A,T,I,A,T),'pelican':(B,I,W,W,W,I,W)}
def wizard(s,a,g):
    x,y=a['face'];h,v=a['hip'];sx,sy=a['nearShoulder']
    hem=114;drift=(0,6,3,11,4,9)[g]
    r=h+26+drift
    # Deep night mantle with broad, turning shoulders and a split train.
    s.p(N,x-10,y+13,x+11,y+9,x+24,y+20,h+20,v-5,h+26,v+3,r+3,hem-7,r+9,hem-9,
        r+6,hem-4,r+13,hem-2,r,hem+2,h+18,hem+1,h+9,hem+4,h-21,hem,h-23,v+4,ink=2)
    s.p(V,x+7,y+14,x+19,y+17,h+17,v-6,h+23,v+5,r+4,hem-3,h+18,hem-5,h+4,v-2)
    s.p(U,x+13,y+18,x+19,y+20,h+16,v-3,h+22,v+7,r+4,hem-3,r-2,hem-5,h+19,v+6)
    s.p(N,h+8,v,h+19,v+10,h+22,hem-5,h+14,hem-10)
    s.l(O,2,h+13,hem-7,r-2,hem-2,r+5,hem-3);s.l(Y,1,r-5,hem-4,r+1,hem-3)
    # Main robe, tailored waist seam, ornate clasp, front pleats and gold edging.
    s.p(V,x-9,y+13,x+12,y+13,h+11,v-11,h+12,v-2,h+20,hem+1,h+6,hem+3,h-1,hem+1,h-9,hem+4,h-25,hem,h-19,v+2,h-18,v-10,ink=2)
    s.p(U,h-12,v-8,h-6,v-7,h-11,hem-4,h-20,hem-4)
    s.p(N,h+5,v-8,h+12,v-2,h+19,hem+1,h+6,hem+2,h,v+6,h+1,hem-1,h-7,hem+2)
    s.p(K,h-9,v-9,h-8,v+6,h-14,hem,h-10,hem-1,h-4,v+5,h-6,v-11)
    s.l(O,3,h-23,hem-2,h-9,hem+1,h,hem-2,h+8,hem,h+18,hem-2)
    s.l(Y,1,h-22,hem-3,h-9,hem,h,hem-3,h+7,hem-1)
    s.l(Y,2,h-9,v-4,h-8,v+5,h-13,hem-1)
    s.star(Y,h+6,hem-9,3);s.star(U,h+22,hem-10,2)
    s.r(M,h-18,v-8,h+11,v-2,1,1);s.l(O,2,h-16,v-7,h+7,v-7);s.e(Y,h-9,v-5,5,4,1)
    s.e(A,h-9,v-5,3);s.e(I,h-10,v-6,1)
    # Raised collar
    s.p(V,x-15,y+8,x+6,y+8,x+24,y+5,x+17,y+20,x+22,y+27,x+1,y+34,x-17,y+23,ink=1)
    s.l(U,3,x+5,y+12,x+21,y+8,x+16,y+18);s.l(Y,2,x+7,y+13,x+21,y+9)
def machine(s,a):
    x,y=a['face'];h,v=a['hip'];cx=x+2;cy=y+23
    # A socket meets the independent visor. Two copper bellows flex under a cool steel bib.
    s.r(N,x-14,y+6,x+5,y+23,4,2);s.r(B,x-11,y+10,x-1,y+20,1)
    for i in [10,15,20]:s.l(A,2,x-12,y+i,x+3,y+i)
    s.r(N,h-17,v-15,h+16,v+3,6,2);s.r(B,h-16,v-14,h+9,v,5);s.l(O,2,h-14,v-9,h+8,v-9)
    s.p(B,cx-17,cy-3,cx+12,cy-5,cx+21,cy+2,h+15,v-11,h+6,v-7,h-16,v-8,h-23,v-17,cx-22,cy+7,ink=2)
    s.p(A,cx-16,cy-3,cx+8,cy-4,cx+11,cy,h,v-12,h-16,v-13,cx-20,cy+7)
    s.p(I,cx-15,cy-3,cx+9,cy-4,cx+8,cy-1,cx-11,cy+1,cx-19,cy+8,cx-21,cy+5)
    s.p(N,cx+16,cy+2,cx+20,cy+4,h+15,v-12,h+7,v-9)
    s.r(N,cx-16,cy+5,cx-1,cy+15,3,1)
    s.r(R,cx-15,cy+6,cx-4,cy+13,2);s.r(Y,cx-14,cy+6,cx-7,cy+10,2);s.e(W,cx-12,cy+7,1)
    for k in range(3):s.l(I,1,h+6,v-9-k*3,h+12,v-10-k*3)
def torso(s,a,d):
    x,y=a['face'];h,v=a['hip'];cold,base,lit,hi,bib,*_=COAT[d]
    bird=d in ('bird','pelican')
    wide=d in ('toad','bear','red panda')
    w=26 if wide else (20 if d=='rabbit' else 23)
    shoulder=x+4;sy=y+21
    if d=='pelican':sy+=4
    # Neck, sloping back, haunch, and a projecting chest. Different tapers by skeleton family.
    q=bow((x-10,y+9),(x-15,sy+3),(h-w,v-13))
    q+=bow((h-w,v-13),(h-w-3,v+9),(h-4,v+10))
    q+=bow((h-4,v+10),(h+w+6,v+10),(h+w,v-8))
    q+=bow((h+w,v-8),(x+20,sy+2),(x+12,y+10))
    s.polygon(cold,q,2)
    s.e(base,h-2,v-12,w-2,18)
    s.p(base,x-9,y+11,x+5,y+11,x+14,sy,h+w-5,v-9,h+1,v+4,h-w,v-11)
    s.p(lit,x-10,y+15,x+4,y+15,h+10,v-18,h-4,v-5,h-w+1,v-7,h-w,v-13)
    s.p(bib,x-11,y+14,x+2,y+18,x+4,y+25,h+3,v-20,h-5,v-17,h-1,v-15,h-12,v-8,h-17,v,h-22,v-4,h-w+1,v-14)
    if bird:
        s.p(bib,x-12,y+8,x+8,y+13,x+9,sy+10,h+4,v-9,h-10,v-2,h-18,v-7,h-20,v-13,x-13,sy+7,ink=1)
        s.p(I if d=='pelican' else O,x-11,y+14,x+5,sy,x+9,sy+6,h-7,v-13,h-18,v-13)
        s.p(W,x-13,sy,x-7,sy+7,h-9,v-8,h-17,v-7,h-18,v-11)
    elif d=='toad':
        for dx,dy,r in [(15,-5,3),(20,-12,2),(9,-10,2),(4,-4,3),(15,-16,1)]:
            s.e(B,h+dx,v+dy,r);s.e(L,h+dx-1,v+dy-1,max(1,r-1))
        s.e(Y,h-7,v-11,12,10)
        s.l(O,2,h-17,v-9,h-12,v-5,h-6,v-5)
    else:
        s.p(bib,x-13,y+19,x+6,y+24,x+9,y+33,x+1,y+31,x+6,y+37,h-6,v-9,h-15,v-3,h-13,v-9,h-20,v-5)
        if d in ('dog','bear'):s.e(Y,h-7,v-9,11,9)
        if d=='cat':
            for dx in [12,18]:s.p(M,h+dx,v-16,h+dx+3,v-14,h+dx-3,v-7)
        if d=='red panda':s.p(N,x-9,sy+1,x+13,sy+3,h+12,v-2,h-12,v+6,h-20,v-8)
        if d=='rabbit':
            s.p(I,x-13,sy,x+9,sy-3,x+6,sy+6,x+12,sy+10,x+5,sy+9,x+4,sy+13,x-12,sy+17,x-8,sy+12,x-17,sy+13)
            s.p(W,x-14,sy,x+5,sy+1,x+1,sy+7,x-8,sy+12,x-6,sy+7,x-15,sy+9)
        if d=='fox':
            s.p(W,x-12,sy,x+4,sy+1,x+9,sy+11,x-2,sy+8,x-10,sy+15,x-9,sy+10,x-18,sy+11)
def tail(s,a,d,g):
    x,y=a['hip'];v=(0,5,-9,7,-3,-5)[g];cold,base,lit,hi,bib,*_=COAT[d]
    if d in ('wizard','robot','toad'):return
    if d=='rabbit':
        s.e(I,x+23,y-2,10,10,2);s.e(W,x+21,y-5,8);s.e(T,x+28,y+2,3)
    elif d=='bear':
        s.e(M,x+22,y,7,6,2);s.e(R,x+23,y-2,5,4)
    elif d=='fox':
        h=min(180,x+58);t=y-28+v
        pts=bow((x+5,y),(x+47,y+10),(h,t+2))
        pts+=bow((h,t+2),(h-3,t-7),(h,t-17))
        pts+=[(h-10,t-10),(h-9,t-14)]
        pts+=bow((h-9,t-14),(h-30,t-9),(x+14,y-19))
        s.polygon(M,pts,2)
        s.p(R,x+11,y-10,x+23,y-21,h-23,t-4,h-5,t-11,h-3,t+4,h-12,t+12,h-22,t+18,x+20,y)
        s.p(O,x+19,y-18,h-25,t-5,h-5,t-11,h-9,t+2,h-24,t+8)
        s.p(W,h-20,t-7,h-9,t-13,h-10,t-9,h-1,t-16,h-3,t-4,h-1,t+3,h-7,t+10,h-7,t+6,h-14,t+10,h-13,t+1,h-20,t+2)
        s.l(Y,2,x+17,y-19,h-24,t-4,h-18,t-7)
    elif d in ('bird','pelican'):
        h=min(178,x+50);t=min(111,y+(7 if d=='bird' else 0)+v)
        for i in range(3):
            cy=t+8-i*6
            s.p(cold,x+6,y-15,h-7+3*i,cy-3,h,cy+1,h-16,cy+3,x+13,y-2,ink=1)
            s.l(lit,2,x+15,y-10,h-7,cy-1)
    else:
        h=min(174,x+(47 if d=='red panda' else 43));t=y-26+v
        curve=bow((x+9,y-1),(h+3,y+8),(h,t),8)+bow((h,t),(h-1,t-14),(h-9,t-12),4)[1:]
        rad=10 if d=='red panda' else (5 if d=='cat' else 6)
        s.flow(cold,curve,rad,2)
        s.flow(base if d!='dog' else M,[shift(p,0,-2) for p in curve],rad-2)
        s.line(lit,max(2,rad-5),[shift(p,0,-rad+2) for p in curve[:8]])
        if d=='red panda':
            for i in (3,7,10):
                j=curve[i];s.e(N,*j,rad);s.e(M,*shift(j,-2,-2),rad-2)
            s.flow(O,curve[-2:],rad-1);s.e(Y,*shift(curve[-1],-2,-4),3)
            s.line(R,2,[shift(p,5,1) for p in curve[5:10]])
        elif d=='cat':
            s.flow(M,curve[-4:],rad);s.line(R,2,[shift(p,2,-2) for p in curve[-4:]])
        else:
            s.flow(I,curve[-4:],rad-1);s.line(W,2,[shift(p,-1,-3) for p in curve[-4:]])
def leg(s,a,d,side):
    x,y=a['hip'];ex,ey=a[side+'Foot']
    near=side=='near';f=1 if near else -1
    cold,base,lit,hi,bib,glove,top=COAT[d]
    hip=(x+8*f,y-5)
    knee=((hip[0]+ex)/2-(9 if d in ('toad','rabbit') else 4),y+7)
    foot=(ex,ey-4)
    if d in ('bird','pelican'):
        s.flow(M,[hip,knee,foot],3,1)
        s.line(O,2,[hip,knee,foot]);s.p(O,ex+2,ey-6,ex+4,ey+1,ex-4,ey+3,ex-12,ey+2,ex-9,ey,ex-12,ey-2,ink=1)
        s.l(Y,1,ex-9,ey-2,ex-4,ey-2,ex+1,ey-4)
        return
    if d=='wizard':
        s.r(N,ex-9,ey-10,ex+7,ey+3,3,1);s.r(M,ex-13,ey-3,ex+7,ey+3,3,2)
        s.l(O,2,ex-12,ey-2,ex-5,ey-3);s.l(N,1,ex-12,ey+2,ex+6,ey+2)
        return
    if d=='robot':
        s.flow(N,[hip,knee,foot],6,2);s.line(A if near else B,6,[hip,knee,foot])
        s.r(B,ex-9,ey-8,ex+8,ey+4,2,2);s.r(N,ex-12,ey,ex+8,ey+4,1,1)
        s.r(A if near else B,ex-10,ey-6,ex+2,ey,1);s.l(I,2,ex-9,ey-6,ex-4,ey-6)
        s.l(O,2,ex+4,ey-5,ex+6,ey-5);return
    thigh=12 if d in ('rabbit','bear','toad') else 9
    s.flow(base if near else cold,[hip,knee,foot],[thigh,8,5],2)
    if near:s.flow(lit,[shift(hip,-2,0),shift(knee,-2,-2)],[thigh-3,5]);s.line(cold,2,[shift(knee,2,1),foot])
    if d=='toad':
        for i in range(3):
            t=(ex-10-3*i,ey+3-i*3)
            s.flow(G,[foot,t],2,1);s.e(L,*t,2,2,1)
    else:
        s.e(glove if near else cold,ex-3,ey,10 if d!='rabbit' else 14,5,2)
        s.e(top if near else glove,ex-6,ey-2,6,3)
        s.l(cold,1,ex-8,ey+3,ex-8,ey+1);s.l(cold,1,ex-5,ey+3,ex-5,ey+1)
def band(s,a,b,t,rad,color,w=3):
    q=lerp(a,b,t);dx=b[0]-a[0];dy=b[1]-a[1];m=hypot(dx,dy) or 1
    c=rad*dy/m;e=-rad*dx/m
    s.line(color,w,[shift(q,c,e),shift(q,-c,-e)])
def arm(s,a,d,side):
    sh=a[side+'Shoulder'];el=a[side+'Elbow'];p=a[side+'Grip']
    near=side=='near'
    path=[sh,el,p]
    cold,base,lit,hi,bib,glove,top=COAT[d]
    if d=='wizard':
        wrist=lerp(el,p,.79);path=[sh,el,wrist]
        s.flow(M,[wrist,p],4,1)
        s.flow(N,path,[10,9,11],2)
        s.flow(V,[shift(z,-1,-2) for z in path],[9,7,8])
        if near:
            s.flow(U,[shift(sh,-3,-5),shift(el,-1,-5),shift(wrist,-1,-6)],[4,2,4])
            s.star(Y,*shift(sh,3,-3),3);s.e(P,*shift(sh,6,3),1)
            s.line(N,2,[shift(sh,2,4),shift(el,3,3),shift(wrist,0,6)])
        band(s,el,p,.85,11,K,8);band(s,el,p,.85,10,O,5);band(s,el,p,.88,10,Y,2)
        band(s,el,p,.61,9,U,2)
    elif d=='robot':
        s.flow(N,path,[9,7,5],2)
        s.line(A if near else B,8,path);s.line(I if near else A,2,[shift(q,-2,-3) for q in path])
        s.e(N,*sh,10,10,1);s.e(A,*shift(sh,-1,-2),8);s.e(I,*shift(sh,-3,-5),5,3)
        s.e(B,*sh,4);s.e(Y,*sh,2)
        s.flow(B,[lerp(el,p,.22),lerp(el,p,.78)],[7,5],1)
        s.line(A,5,[lerp(el,p,.24),lerp(el,p,.72)]);band(s,el,p,.76,5,O,2)
    elif d in ('bird','pelican'):
        s.flow(cold,path,[10,9,5],2);s.flow(base,[shift(z,0,-2) for z in path],[9,7,4])
        for i in range(3):
            s.flow(lit if near else base,[shift(sh,i*2,3*i-5),shift(el,0,3*i-4),shift(lerp(el,p,.86-i*.16),0,3*i-4)],[4,3,1],1)
        s.flow(hi,[shift(sh,-2,-6),shift(lerp(sh,el,.65),-2,-4)],[4,1])
    else:
        s.flow(cold,path,[9,7,5],2)
        s.flow(base if near else cold,[shift(q,0,-1) for q in path],[8,6,4])
        if near:s.flow(lit,[shift(sh,-3,-4),shift(el,-2,-3),shift(lerp(el,p,.64),0,-3)],[5,3,1])
        if d in ('fox','red panda','dog','cat'):
            w=lerp(el,p,.53)
            s.flow(glove,[w,p],[6,5])
            s.line(top,3,[shift(w,-1,-3),shift(p,0,-3)])
            if d in ('fox','red panda') and near:s.e(O,*shift(sh,-3,-3),3,3)
        if d=='cat':band(s,sh,el,.32,6,M,3);band(s,sh,el,.57,5,M,2)
        if d=='toad':s.e(L,*sh,4,3);s.e(B,*shift(sh,2,4),2)
def hand(rear,front,a,d,side,mode,active):
    near=side=='near';j=-1 if near else 1
    x,y=a[side+'Grip'];cold,base,lit,hi,bib,glove,top=COAT[d]
    if d=='toad':top=L
    if d=='wizard':cold=M
    back=rear
    back.e(glove,x-j,y+2,7,6,2)
    back.e(top,x-j,y,5,4)
    # Open fingers in a casting or receiving gesture do not force a grasp.
    if not active or mode=='release':
        s=back
        for i in range(3):
            ox=x+j*(5+int(i==1)*2)
            oy=y-4+4*i
            s.flow(glove,[(x,y),(ox,oy)],[3,2],1);s.e(top,ox,oy,1)
        return
    # Only the contact surface is ever in front. Grouping strokes prevents black seams at the palm.
    s=front
    if mode=='open':
        s.flow(glove,[(x-j*3,y-5),(x-j*2,y+1),(x+j*5,y-1)],[2,4,2],1)
        s.l(top,2,x-j*3,y-5,x-j*2,y,x+j*5,y-2);return
    if d in ('bird','pelican'):
        for i in [2,1,0]:
            dst=(x+j*(4+i),y-4+3*i)
            s.flow(glove,[(x-j*3,y+2),dst],[3,1],1)
            s.line(top,1,[(x-j,y+1),dst])
        return
    if d=='robot':
        s.r(N,x-4,y-3,x+4,y+4,2,1)
        for i in range(2):
            xx=sorted([x-j*2,x+j*6])
            s.r(A,*[xx[0],y-4+i*5,xx[1],y-1+i*5],1,1)
            s.l(I,1,xx[0]+1,y-4+i*5,xx[1]-1,y-4+i*5)
        return
    if d=='toad':
        for i in (2,1,0):
            dst=(x+j*(5+i%2*2),y-6+4*i)
            s.flow(G,[(x-j*2,y+2),dst],[2,1],1);s.e(L,*dst,2,2,1)
        return
    s.e(glove,x-j*2,y+1,5,5,1)
    for i in (2,1,0):
        ex=x+j*(4+int(i==1))
        ey=y-3+3*i
        s.e(glove,ex-j,ey,4,2,1 if i==0 else 0)
        s.l(top,2,ex-j*3,ey-1,ex+j,ey-1)
        if i:s.l(cold,1,ex-j,ey+1,ex+j*2,ey+1)
    if d=='wizard':s.e(Y,x-j*2,y-2,2,1)
def render(row=None,seed=0,**kw):
    r=controls(row,seed,**kw);d=r['design'];a=r['anchors']
    rear,front=Plane(),Plane()
    tail(rear,a,d,r['gesture'])
    leg(rear,a,d,'far');leg(rear,a,d,'near')
    arm(rear,a,d,'far')
    if d=='wizard':wizard(rear,a,r['gesture'])
    elif d=='robot':machine(rear,a)
    else:torso(rear,a,d)
    arm(rear,a,d,'near')
    hand(rear,front,a,d,'far',r['contactMode'],r['twoHands'])
    hand(rear,front,a,d,'near',r['contactMode'],True)
    return rear.output(),front.output()

