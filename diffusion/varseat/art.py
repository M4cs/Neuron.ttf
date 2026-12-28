"""Original riding anatomy and cloth. No mount, portrait or prop rendering path."""
from .pose import controls
from .ink import *
# undercoat, mid, lit, rim, mitt base and mitt light.
PLUMAGE={
    'wizard':(N,V,U,P,O,Y),'robot':(N,B,A,I,A,I),'fox':(M,R,O,Y,N,M),
    'rabbit':(B,A,T,I,T,I),'cat':(M,O,Y,W,O,Y),'red panda':(M,R,O,Y,N,M),
    'toad':(B,G,L,Y,G,L),'dog':(N,M,O,Y,N,M),'bear':(M,R,O,Y,M,O),
    'bird':(N,B,A,T,A,T),'pelican':(B,I,W,W,I,W)}
def stripe(s,a,b,t,w,c,r=2):
    u=lerp(a,b,t)
    dx=b[0]-a[0];dy=b[1]-a[1];k=w/(hypot(dx,dy) or 1)
    s.line(c,r,[shift(u,k*dy,-k*dx),shift(u,-k*dy,k*dx)])
def mantle(s,a,g):
    # Wind flares the silk. Eight-point stars and a double gold border echo the independent hat.
    x,y=a['face'];h,v=a['hip'];t=(53,39,57,48,45)[g];u=(150,166,153,159,162)[g]
    lead=[(x+8,y+5)]
    lead+=bow((x+15,y+8),(126,t-12),(u-24,t-6))
    lead+=bow((u-24,t-6),(u-9,t-2),(u,t-11))[1:]
    lead+=[(u-3,t-1),(u+5,t-2),(u,t+8),(u+9,t+13),(u-5,t+14)]
    lead+=bow((u-5,t+14),(u-18,t+7),(h+15,69))[1:]
    lead+=[(h-9,71),(x-10,y+15)]
    s.polygon(N,lead,2)
    silk=bow((x+10,y+11),(126,t-11),(u-24,t-5))
    silk+=bow((u-24,t-5),(u-7,t-1),(u-1,t-8))[1:]
    silk+=[(u-6,t+1),(u+3,t),(u-3,t+6)]
    silk+=bow((u-3,t+6),(138,t-5),(h+12,v-2))[1:]
    s.polygon(V,silk)
    s.l(U,2,x+17,y+9,128,t-6,u-17,t-4,u-8,t-5,u-3,t-8)
    s.p(N,116,56,u-19,t-2,u-10,t+1,u-26,t+1,129,56)
    s.p(V,129,t+4,u-9,t+4,u-3,t+11,u-14,t+7,126,61)
    s.l(O,3,u-4,t-4,u-7,t+2,u-1,t+2,u-4,t+7,u+2,t+11,u-15,t+9,h+16,67)
    s.l(Y,1,u-4,t-5,u-7,t+1,u-1,t+2,u-4,t+7,u+2,t+11,u-15,t+8,h+16,66)
    s.star(Y,u-16,t+1,3);s.e(W,u-16,t+1,1);s.e(U,u-23,t+5,1)
    # A tall split collar and belted trunk.
    s.p(V,x-11,y+12,x+17,y+8,h+19,v-3,h+15,74,h-18,74,h-16,v-9,ink=2)
    s.p(U,x-13,y+10,x+10,y+15,h+2,v-4,h-11,v+5)
    s.p(N,x+16,y+7,x+24,y+3,h+15,v-4,h+7,v-5,ink=1)
    s.l(U,2,x+12,y+8,x+23,y+4,h+15,v-6)
def tail(s,a,d,g):
    x,y=a['hip'];under,base,lit,hi,_,_=PLUMAGE[d]
    if d in ('wizard','toad','robot'):return
    if d=='rabbit':
        s.e(I,x+22,y-8,10,9,2);s.e(W,x+20,y-10,7)
        s.e(W,x+25,y-14,4);s.e(T,x+28,y-6,3);return
    if d=='bear':
        s.e(M,x+21,y-5,6,5,1);s.e(O,x+19,y-8,4,3);return
    if d=='fox':
        endX=(155,166,151,158,164)[g]
        endY=(31,39,25,23,29)[g]
        # Raised, windblown brush with a forked white tip.
        a0=(x+9,y-8);h=endX;v=endY
        outline=bow(a0,(x+20,v+11),(h-19,v+8))+[(h-20,v+3),(h-11,v+6),(h,v),(h-1,v+15),(h+3,v+12)]
        outline+=bow((h+3,v+12),(h-4,y+5),(x+11,y+2))
        s.polygon(M,outline,2)
        s.p(R,x+14,y-10,h-23,v+11,h-7,v+7,h-3,v+17,h-16,v+26,x+19,y-3)
        s.p(O,x+18,y-13,h-20,v+9,h-17,v+5,h-5,v+9,h-18,v+16)
        s.p(I,h-20,v+5,h-11,v+6,h,v,h-1,v+15,h+2,v+13,h-6,v+22,h-8,v+17,h-15,v+22,h-13,v+13,h-20,v+14,h-15,v+10)
        s.p(W,h-18,v+6,h-11,v+7,h-2,v+3,h-4,v+11,h-10,v+15,h-11,v+11,h-16,v+12,h-14,v+9)
        return
    if d in ('bird','pelican'):
        h=x+(55 if d=='bird' else 45);v=y-(19,11,24,15,10)[g]
        for i in range(3):
            s.p(under,x+9,y-9,x+18,y-14,h-i*6,v+i*7,h-13-i*5,v+i*7+5,x+13,y,ink=1)
            s.l(base,3,x+17,y-11,h-i*6-5,v+i*7+1);s.l(lit,1,x+20,y-10,h-i*6-6,v+i*7)
        return
    # Feline curling tip, striped panda tail and the tapered hound tail.
    x0=x+12;y0=y-6
    h=x+(46,54,44,43,52)[g];v=y-(24,13,27,25,18)[g]
    pieces=bow((x0,y0),(h,y0+6),(h,v),8)+bow((h,v),(h-1,v-12),(h-10,v-11),4)[1:]
    w=9 if d=='red panda' else (4 if d=='cat' else 6)
    s.flow(under,pieces,w,2)
    s.flow(base,[shift(p,0,-1) for p in pieces],w-2)
    s.line(lit,2,[shift(p,-1,-w+2) for p in pieces[:8]])
    if d=='red panda':
        for i in (2,6,9):
            s.flow(N,pieces[i:i+2],8);s.flow(M,[shift(p,-1,-3) for p in pieces[i:i+2]],5)
        s.e(O,*pieces[-1],8);s.e(Y,*shift(pieces[-1],-2,-3),4)
    else:
        col=M if d=='cat' else I
        s.flow(col,pieces[-4:],w)
        s.line(O if d=='cat' else W,2,[shift(p,1,-2) for p in pieces[-4:]])
        if d=='cat':
            s.flow(M,pieces[4:6],4);s.e(M,*pieces[2],4)
def trunk(s,a,d,g):
    x,y=a['face'];h,v=a['hip'];under,base,lit,hi,gl,gloss=PLUMAGE[d]
    if d=='wizard':
        mantle(s,a,g);return
    if d=='robot':
        # Telescoping bronze and teal bellows mount the independent visor.
        s.r(B,x-13,y+4,x+5,y+18,4,2)
        for turn in range(3):s.l(A if turn==0 else O,2,x-12,y+7+turn*4,x+4,y+7+turn*4)
        s.p(B,x-10,y+12,x+10,y+10,x+16,y+14,h+14,v,h+7,v+6,h-12,v+6,h-17,v,x-15,y+16,ink=2)
        s.p(A,x-9,y+11,x+7,y+10,h,v+2,h-11,v+3,x-13,y+16)
        s.l(I,2,x-11,y+14,x-7,y+12,x+4,y+11)
        s.r(N,h-9,v-8,h+4,v+3,2,1);s.e(O,h-3,v-3,3);s.e(Y,h-4,v-4,1)
        return
    wide=d in ('toad','bear','red panda')
    w=23 if wide else 19
    p=(h+2,v-5)
    outline=bow((x-12,y+9),(h-20,y+18),(h-w,v+1))
    outline+=bow((h-w,v+1),(h-7,v+18),(h+w,v+5))
    outline+=bow((h+w,v+5),(h+w,y+15),(x+10,y+8))
    s.polygon(under,outline,2)
    s.e(base,h,v-4,w-3,12)
    s.p(lit,x-11,y+11,x+8,y+11,h+12,v-9,h-6,v+3,h-w+3,v+2)
    s.p(I if d in ('rabbit','pelican','dog') else Y,x-12,y+12,x+1,y+9,h+4,v-10,h-11,v+5,h-16,v+2,h-14,v-4)
    if d in ('fox','rabbit','pelican','cat','bird'):
        s.p(W,x-11,y+14,x+3,y+15,h,v-7,h-9,v+4,h-8,v-1,h-16,v+3)
    if d=='toad':
        for i,j in [(15,1),(17,-3),(11,-5)]:s.e(L,h+i,v+j,2)
    if d=='red panda':s.p(N,x-9,y+15,x+9,y+16,h+4,v+3,h-13,v+6)
def far_leg(s,a,d):
    # This upper leg disappears behind the independently inserted mount.
    foot=a['farFoot'];knee=a['farKnee'];hip=a['hip']
    under,base,lit,hi,glove,top=PLUMAGE[d]
    s.flow(under,[hip,knee,foot],[8,6,4],1)
    s.e(under,foot[0]-2,foot[1],7,3,1)
    s.l(base,2,foot[0]-7,foot[1]-1,foot[0]+1,foot[1]-2)
def near_leg(s,a,d,g):
    x,y=a['hip'];knee=a['nearKnee'];foot=a['nearFoot'];kx,ky=knee;u,v=foot
    ankle=(u+3,v-4)
    under,base,lit,hi,paw,top=PLUMAGE[d]
    if d=='wizard':
        # Bent knee beneath velvet, contrast boots, belt, cuff and a star worked into the hem.
        s.flow(K,[knee,ankle],[7,6],1)
        s.flow(N,[knee,ankle],[6,4])
        s.p(M,u+6,v-7,u+7,v+3,u-7,v+4,u-14,v+1,u-14,v-2,u-9,v-1,u-1,v-6,ink=2)
        s.p(R,u+3,v-4,u+4,v+1,u-7,v+2,u-11,v,u-5,v)
        s.l(O,2,u-12,v-1,u-9,v,u-4,v-1)
        s.l(N,1,u-11,v+2,u+4,v+3)
        s.r(Y,u-1,v-6,u+5,v-4,0,1)
        h=x+20
        s.p(N,x+7,y-6,h,y+2,h+9,y+10,h-3,y+11,h+3,y+16,x-9,y+16,kx-6,ky+7,kx-8,ky-3,x-11,y-5,ink=2)
        s.p(V,x+5,y-4,h,y+4,h-5,y+7,h-2,y+11,x-10,y+12,kx-6,ky+4,kx-6,ky-2,x-11,y-3)
        s.p(U,kx-6,ky-3,x-10,y-4,x+5,y-3,x-9,y+5,x+1,y+7,kx-5,ky+1)
        s.p(N,x+5,y+1,h,y+9,x+4,y+7,x-5,y+8)
        s.l(O,2,kx-6,ky+5,x-7,y+14,h-1,y+14)
        s.l(Y,1,kx-6,ky+4,x-8,y+13,h-3,y+13)
        s.star(Y,x+5,y+7,3);s.e(W,x+5,y+7,1)
        s.p(M,x-10,y-5,x+8,y-6,x+13,y-3,x+6,y+1,x-8,y+1,ink=1)
        s.l(O,1,x-8,y-4,x+7,y-5)
        s.r(Y,x-7,y-5,x-1,y,1,1);s.e(A,x-4,y-2,2);s.e(I,x-5,y-3,1)
        return
    if d=='robot':
        s.flow(N,[(x,y),knee,ankle],[8,6,5],2)
        s.flow(B,[(x,y),knee],[7,5])
        s.line(A,5,[(x+2,y-3),shift(knee,1,-2)])
        s.line(I,2,[(x+1,y-4),shift(knee,2,-3)])
        s.line(A,5,[knee,ankle]);stripe(s,knee,ankle,.75,6,O,2)
        s.e(N,*knee,7,6,1);s.e(A,kx-1,ky-2,5,4);s.e(I,kx-2,ky-3,2)
        s.e(B,x,y,6,6,1);s.e(T,x-1,y-1,3);s.e(W,x-2,y-2,1)
        s.r(B,u-9,v-5,u+8,v+3,3,2);s.r(N,u-11,v+1,u+7,v+4,1,1)
        s.r(A,u-9,v-4,u+3,v,2);s.l(I,1,u-7,v-4,u-2,v-4);s.l(Y,2,u+5,v-3,u+6,v-3)
        return
    if d in ('bird','pelican'):
        s.flow(M,[(x,y),knee,ankle],[6,4,3],2)
        s.flow(O,[knee,ankle],[3,2]);s.line(Y,1,[shift(knee,-1,0),shift(ankle,-1,0)])
        s.e(under,x-3,y+4,11,9,2);s.e(base,x-4,y+1,10,7)
        s.p(lit,x-14,y,x-2,y-5,x+6,y-3,x-7,y+3,x+1,y+3,kx,ky)
        s.p(O,u+4,v-6,u+6,v+2,u-7,v+5,u-12,v+3,u-8,v+1,u-14,v-1,u-6,v-2,u-10,v-4,u+1,v-3,ink=1)
        s.l(Y,2,u-10,v-1,u+1,v-2,u+3,v-5);s.l(M,1,u-8,v+2,u+1,v)
        return
    # Taper under the knee, with a heavier haunch for frogs and hares.
    radius=12 if d in ('rabbit','toad','bear') else 10
    width=8 if d=='toad' else 6
    s.flow(under,[(x,y+1),knee,ankle],[radius,width,4],2)
    s.flow(base,[(x-2,y),knee,ankle],[radius-2,width-1,3])
    s.flow(lit,[(x-3,y-3),shift(knee,-2,-2)],[radius-5,width-3])
    s.line(under,2,[shift(knee,3,2),shift(ankle,3,-2)])
    if d=='cat':
        s.l(M,2,x+6,y-5,x+3,y-1,x+1,y-1)
        s.l(M,2,x+9,y,x+6,y+3,x+3,y+3)
    if d in ('fox','red panda','dog'):
        s.flow(paw,[lerp(knee,ankle,.5),ankle],[5,4])
        s.line(top,2,[lerp(knee,ankle,.5),shift(ankle,-2,0)])
    if d=='toad':
        s.e(L,x-1,y+1,5,4);s.e(G,x-2,y,2)
        for h,j in [(-12,-3),(-14,1),(-9,5)]:
            s.flow(G,[ankle,(u+h,v+j)],[3,1],1)
            s.e(L,u+h,v+j,2,2,1)
        s.e(G,u,v,4,3);s.l(L,2,u-3,v-2,u+2,v-4)
        return
    reach=14 if d=='rabbit' else (11 if d=='bear' else 9)
    s.e(paw,u-2,v,reach,5,2)
    s.e(top,u-5,v-2,reach-4,3)
    s.l(under,1,u-reach+2,v,u-reach+2,v+3);s.l(under,1,u-reach+5,v+1,u-reach+5,v+4)
    if d=='rabbit':s.l(I,2,u-10,v-3,u-3,v-4)
    if d in ('dog','fox','red panda'):
        s.l(R,1,u-7,v-3,u-4,v-4,u-1,v-4);s.l(K,2,u-7,v+4,u+2,v+4)
def arms(s,a,d,near,g):
    side='near' if near else 'far'
    shoulder=a[side+'Shoulder'];elbow=a[side+'Elbow'];grip=a[side+'Grip']
    sx,sy=shoulder;ex,ey=elbow;x,y=grip
    under,base,lit,hi,glove,top=PLUMAGE[d]
    path=[shoulder,elbow,grip]
    if not near:
        s.flow(under,path,[7,6,4],2)
        s.flow(base,[shift(p,0,-1) for p in path],[6,4,3])
        s.e(glove,x,y,5,5,1)
        if g==2:
            # A raised free hand marks the balancing pose. Keep the other hand on the neck.
            if d=='wizard':
                s.flow(N,[shoulder,elbow,lerp(elbow,grip,.55)],[8,8,10],2)
                s.flow(V,[shift(shoulder,0,-1),shift(elbow,-2,-2),shift(lerp(elbow,grip,.55),-2,0)],[7,6,7])
                stripe(s,elbow,grip,.58,10,O,4);stripe(s,elbow,grip,.63,10,Y,2)
                s.star(Y,ex-1,ey-1,3)
            elif d=='robot':
                s.flow(B,[elbow,lerp(elbow,grip,.65)],[7,6],1)
                s.l(A,4,ex-2,ey-2,x,ey-10);stripe(s,elbow,grip,.65,6,O,2)
            elif d in ('bird','pelican'):
                # Wingtip with a fan of articulated primaries.
                s.flow(under,path,[8,9,5],1)
                for n in range(4):
                    tip=(x+6-n*7,y-9+n*n)
                    root=(ex+5-n*2,ey-4+n)
                    bend=(x-6-n*3,y+7+n*3)
                    s.flow(under,[root,bend,tip],[6,5,1],1)
                    s.flow(base,[shift(root,0,-2),shift(bend,0,-2),tip],[4,3,1])
                    s.line(lit,2,[shift(root,0,-4),shift(bend,0,-4),tip])
                s.e(base,ex+3,ey-2,7,6);s.e(lit,ex+3,ey-4,5,4)
                s.p(hi,ex-3,ey-4,ex+1,ey-8,ex+11,ey-2,ex+3,ey-2)
                return
            elif d in ('fox','red panda','dog','cat','rabbit','bear'):
                # A soft paw with a central pad and rounded toes, separate from articulated fingers.
                wrist=lerp(elbow,grip,.6)
                s.flow(glove,[wrist,grip],[5,6],1)
                s.e(glove,x,y,7,6,1)
                for n in range(3):
                    q=(x-6+n*5,y-5-2*(n==1))
                    s.e(glove,*q,3,3,1);s.e(top if d!='rabbit' else P,*q,1,1)
                s.e(P if d in ('cat','rabbit') else R,x-1,y,3,2)
                s.e(glove,x+6,y+2,3,3,1)
                return
            s.e(glove,x,y,6,5,1)
            for i in range(3):
                hand=(x-6+5*i,y-7-2*(i==1))
                s.flow(glove,[(x-3+3*i,y),hand],[2,2],1)
                s.e(top,*hand,1)
            s.flow(glove,[(x+3,y+1),(x+8,y-2)],[2,2],1)
        return
    if d=='wizard':
        wrist=lerp(elbow,grip,.68)
        s.flow(M,[wrist,grip],4,1)
        s.flow(N,[shoulder,elbow,wrist],[8,7,9],2)
        s.flow(V,[shift(shoulder,0,-1),shift(elbow,0,-2),shift(wrist,0,-1)],[7,5,7])
        s.flow(U,[(sx-1,sy-4),(ex,ey-5),shift(wrist,0,-4)],[3,1,3])
        s.l(N,2,sx+4,sy+2,ex+3,ey+3,ex-4,ey+2)
        s.star(Y,sx+2,sy-1,3);s.e(W,sx+2,sy-1,1)
        stripe(s,elbow,grip,.75,9,K,7);stripe(s,elbow,grip,.75,8,O,5)
        stripe(s,elbow,grip,.78,8,Y,2);stripe(s,elbow,grip,.48,7,U,2)
    elif d=='robot':
        s.flow(N,path,[8,6,4],2);s.line(A,5,path)
        s.e(B,sx,sy,9,8,1);s.e(A,sx-1,sy-2,7,6);s.e(I,sx-3,sy-4,4,2)
        s.e(N,sx,sy,4);s.e(Y,sx,sy,2)
        s.flow(B,[elbow,lerp(elbow,grip,.75)],[6,5],1)
        s.line(A,3,[shift(elbow,0,-2),shift(lerp(elbow,grip,.71),0,-2)])
        stripe(s,elbow,grip,.75,5,O,2)
    elif d in ('bird','pelican'):
        s.flow(under,path,[9,7,4],2)
        s.flow(base,[shift(p,0,-2) for p in path],[7,5,3])
        for i in range(3):
            c=I if d=='pelican' else (A if i else T)
            s.flow(c,[(sx+2,sy+3*i-4),(ex+1,ey+3*i-3),shift(lerp(elbow,grip,.84-i*.13),0,i*2-2)],[3,2,1],1)
        s.flow(hi,[(sx+2,sy-6),(sx-4,sy-3),lerp(elbow,shoulder,.4)],[3,3,1])
        for i in range(3):
            q=(x-3+i*3,y-3+i*3)
            s.flow(glove,[(x+5,y-1),q],[4,2],1)
            s.line(top,1,[(x+5,y-1),q])
        return
    else:
        s.flow(under,path,[8,6,4],2)
        s.flow(base,[shift(p,0,-1) for p in path],[7,5,3])
        s.flow(lit,[(sx-2,sy-3),(ex-1,ey-3),lerp(elbow,grip,.45)],[4,2,1])
        if d in ('fox','red panda','dog'):
            s.flow(glove,[lerp(elbow,grip,.5),grip],[5,4])
            s.line(top,2,[shift(lerp(elbow,grip,.54),0,-3),shift(grip,0,-2)])
        if d=='cat':
            stripe(s,shoulder,elbow,.34,5,M,2);stripe(s,shoulder,elbow,.6,4,M,2)
        if d=='toad':
            s.e(L,sx+2,sy-2,3);s.e(B,sx+1,sy-3,1)
            for i in range(3):
                p=(x-5+i*4,y+2+i)
                s.flow(G,[grip,p],[4,2],1);s.e(L,*p,2,2,1)
            return
    # Curled fingers in front of the contact. Highlights are strongest on the upper knuckle.
    s.e(glove,x,y,6,5,1)
    for i in range(3):
        v=x-4+i*4
        s.r(glove,v-2,y-2,v+2,y+4-i//2,2,1)
        s.l(top,2,v-1,y-2,v+1,y-2)
    s.e(top,x-2,y-4,3,2)
def render(row=None,seed=0,**kw):
    r=controls(row,seed,**kw);a=r['anchors'];d=r['design'];g=r['gesture']
    rear,front=Plane(),Plane()
    tail(rear,a,d,g)
    far_leg(rear,a,d);arms(rear,a,d,False,g)
    trunk(rear,a,d,g)
    near_leg(front,a,d,g);arms(front,a,d,True,g)
    return rear.output(),front.output()

