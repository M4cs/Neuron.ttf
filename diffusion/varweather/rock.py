"""Original cold and warm mountain landscape layouts."""
from math import sin, cos, exp, pi

def mountain(a,x,y,left,right,base,shade=False):
    far=a.c((10,11,12,12,8),(2,3,15,15,7))
    near=a.c((9,10,11,12,8),(1,2,3,15,8))
    dark,mid,blue,ice,snow=far if shade else near
    # The main spine breaks into two asymmetric buttresses under the snow cap.
    sign=1 if x<a.sunX else -1
    w,h=(left if sign>0 else right),base-y
    z=(right if sign>0 else left)
    kx=a.f(-.17,.19) if not shade else 0
    def f(c,*t):
        k=[]
        for u,v in zip(t[::2],t[1::2]):k.extend((x+(u+kx*v)*sign*(w if u<0 else z),y+v*h))
        a.p(c,*k)
    cut=a.f(.13,.38)
    f(mid,-1,1,-.60,.53,-.41,.44,-.26,.22,-.21,.24,0,0,.12,.16,.17,.15,.43,.48,.55,.49,.72,.67,1,1)
    f(dark,-.98,1,-.55,.60,-.4,.46,-.23,.28,-.36,.55,-.06,.28,.13,.58,.44,1)
    f(blue,-.2,1,-.06,.52,0,.25,.08,.21,.44,.5,.52,.52,.74,.88,.85,1)
    f(ice,-.46,.5,-.27,.23,-.22,.24,0,0,.08,.34,-.04,.29,-.18,.49,-.17,.36,-.39,.6,-.32,.45)
    f(snow,0,.01,.12,.16,.17,.15,.43,.48,.55,.49,.83,.83,.61,.65,.48,.62,.3,.39,.36,.58,.18,.37,.15,.45,.07,.29,.08,.53,-.02,cut)
    f(ice,.10,.37,.28,.58,.26,.52,.55,.86,.47,.82,.48,.96,.2,.63)
    f(blue,-.78,.88,-.45,.48,-.38,.46,-.55,.7,-.42,.64,-.61,.88,-.54,.72)
    f(dark,.28,.69,.51,.85,.61,1,.41,.98)
    f(snow,.53,.5,.63,.57,.78,.74,.65,.66)
    for k in range(6):
        dx=a.f(-.5,.6);dy=abs(dx)+a.f(.24,.55)
        if dy>.94:continue
        a.l(blue if dx<0 else ice,1,x+(dx+kx*dy)*w*sign,y+dy*h,x+(dx+kx*dy)*w*sign+(3 if dx*sign>=0 else -3),y+dy*h+4)

def fir(a,x,y,h,near=True):
    # Shelf branches with exposed needles below each scalloped snow cap.
    w=max(3,round(h*a.f(.153,.231)));top=y-h
    dark,mid,edge,ice,light=a.c((0,9,10,12,8),(0,1,2,3,15))
    if not near:
        dark,mid,edge,ice,light=a.c((9,10,11,12,12),(1,2,3,15,15))
    a.r(dark,x-h//45,top,1+2*(h//45),h)
    sign=1 if x<a.sunX else -1
    n=7 if h>44 else 5
    for j in reversed(range(n)):
        y0=top+round(j*h*.71/n)
        w0=max(2,round((j+1)*w/n));h0=max(4,round(.21*h))
        a.p(dark,x,y0,x-w0,y0+h0,x-w0*.45,y0+h0-1,x-w0*.55,y0+h0+2,x,y0+h0,x+w0*.39,y0+h0+3,x+w0*.42,y0+h0,x+w0,y0+h0+1)
        a.p(mid,x,y0,x-w0*.81,y0+h0*.85,x,y0+h0*.78,x+w0*.76,y0+h0*.89)
        a.p(edge,x,y0+1,x+sign*w0*.82,y0+h0*.76,x+sign*2,y0+h0*.72)
        if near or j%2==0:
            a.p(ice,x,y0,x-w0*.9,y0+h0*.75,x-w0*.58,y0+h0*.68,x-w0*.55,y0+h0*.78,x,y0+h0*.5,x+w0*.76,y0+h0*.78)
            a.l(light,1 if h<50 else 2,x,y0,x+sign*w0*.78,y0+h0*.72)
            if w0>=6:a.r(ice,x-sign*round(w0*.5),y0+h0*.82,2)
    a.r(ice,x,top-1,1,2)

def snow(a):
    j=a.j
    a.air((9,10,11,12),(1,2,3,15),63)
    sx=[139,85,54,120][j]+a.i(-18,15)
    a.sun(sx,a.i(17,25)+a.s*8,a.i(8,12))
    a.clouds(4,15,36,a.c((12,11),(15,3)))
    a.stage(1)
    for x in range(-15,240,39):mountain(a,x+a.i(-9,11),a.i(32,54),49,55,82,True)
    a.stage(2)
    ranges=[
        [(144,36,41,60),(98,29,61,56),(53,14,81,66)],
        [(33,19,62,61),(169,9,73,62)],
        [(38,39,59,57),(159,35,46,42),(102,8,59,42)],
        [(36,31,53,79),(121,15,73,72),(170,29,39,59)]]
    for x,y,l,r in ranges[j]:
        mountain(a,x+a.i(-13,13),y+a.i(-6,6),l+a.i(-8,9),r+a.i(-9,11),a.i(77,87))
    a.stage(3)
    a.horizon=77
    for n,y in enumerate([76,86]):
        line=a.rolling(y,8,4,.8)
        k=a.c((10,9),(3,2))[n]
        a.fill(k,line)
        for x in range(0,192,2):
            yy=line[x]+3;w=a.i(2,5)
            a.p(k,x-w,yy,x,yy-a.i(5,15),x+w,yy)
    slab=a.rolling(83,7,4,.7)
    a.fill(a.c(11,3),slab)
    a.streaks(a.c(12,15),83,94,48,16)
    a.stage(4)
    for x in range(-8,209,10):
        if x<51 or x>138 or (j==1 and x<68):fir(a,x+a.i(-3,3),a.i(82,94),a.i(17,37),False)
    a.fill(a.c(12,15),a.rolling(91,5,5,.4))
    a.fill(8,a.rolling(99,5,4,.3))
    a.stage(5)
    a.streaks(a.c(11,3),91,99,25,8)
    a.streaks(a.c(12,15),104,126,43,10)
    a.pad()
    for x,h in [[(13,69),(39,40),(171,52),(193,80)],[(2,89),(24,69),(48,46),(164,46),(186,63)],[(19,57),(160,37),(179,80)],[(2,43),(26,75),(46,33),(166,50),(189,35)]][j]:
        x+=a.i(-5,6);y=a.i(93,108)
        a.shadow(x,y,17,a.c(11,3));fir(a,x,y,h+a.i(-8,9))
        a.e(a.c(12,15),x,y,10,2)
    a.fill(a.c(12,15),a.rolling(122,6,4,.2))
    for x in (5,18,174,187):
        y=a.i(113,130)
        a.stone(x,y,10,7,a.c((1,9,10),(1,2,3)))
        a.e(8,x,y-6,6,2)
        a.tuft(x+5,y+1,7,a.c((9,10),(1,2)),4)
    a.stage(6)
    for _ in range(174):
        x=a.i(0,191);y=a.i(0,112)
        if 60<=x<=132 and 100<=y<=109:continue
        if 49<x<144 and 37<y<104 and a.i(0,2):continue
        a.d(8,x,y)
        if a.i(1,13)==1:
            a.d(8,x-1,y);a.d(8,x+1,y);a.d(8,x,y-1);a.d(8,x,y+1)
        elif a.i(1,8)==1:a.d(8,x+1,y+1)

def butte(a,x,y,w,base):
    face,lit,shade,band=a.c((5,6,4,7),(4,5,1,6))
    h=base-y
    a.p(face,x-w*1.8,base,x-w*.82,y+.53*h,x-w*.67,y+1,x+w*.44,y,x+w*.58,y+.56*h,x+w*.76,y+.52*h,x+w*.88,y+.77*h,x+w*1.75,base)
    a.p(shade,x-w*1.75,base,x-w*.8,y+h*.58,x-w*.65,y+1,x-w*.04,y+1,x+w*.07,y+.57*h,x+w*.31,base)
    a.r(lit,x-w*.7,y,w*1.25,3)
    a.r(band,x-w*.55,y,w*.79)
    for i in range(3):
        yy=y+h*(.24+.14*i)
        a.r(lit,x+w*.13,yy,w*.38)
        a.r(face,x-w*.59,yy,w*.27)
    a.p(lit,x+w*.18,y+2,x+w*.44,y+5,x+w*.48,y+h*.66,x+w*.75,y+h*.79,x+w*.26,y+h*.7)

def cactus(a,x,y,h):
    w=max(2,h//13)
    dark,shade,green,light=a.c((1,9,13,14),(0,1,9,13))
    side=1 if x<a.sunX else -1
    def stem(u,v,h,r,flower=False):
        top=v-h
        a.r(dark,u-r,top,2*r+1,h+1)
        a.e(dark,u,top,r)
        a.r(green,u-r+1,top,2*r-1,h)
        a.e(green,u,top,r-1)
        a.r(shade,u-side*(r-1)-(r-2 if side<0 else 0),top+1,r-1,h-1)
        a.r(light,u+side*(r-1),top,1,h-2)
        for k in range(3,h,6):
            a.d(dark,u,top+k)
            a.d(dark,u-side*(r+1),top+k+1)
            a.d(light,u+side*r,top+k+3)
        if flower:
            a.e(5,u,top-r,2,1)
            a.r(15,u-1,top-r-2,2,2)
            a.d(8,u,top-r-1)
    for s in (-1,1):
        yy=y-round(h*a.f(.3,.64))
        u=x+s*(w*3+a.i(-1,3))
        r=max(1,w-1)
        a.l(dark,r*2+1,x,yy,u-s*2,yy,u,yy-3)
        a.l(green,r*2-1,x,yy,u-s*2,yy,u,yy-4)
        a.l(light,1,x,yy-r,u-s*3,yy-r,u,yy-r-4)
        stem(u,yy-3,round(h*a.f(.13,.32)),r,a.i(0,2)==0)
    stem(x,y,h,w,h>37)

def desert(a):
    j=a.j
    a.air((10,11,12,7),(1,2,5,6),69)
    a.sun([127,76,150,58][j]+a.i(-15,16),a.i(16,29)+a.s*14,a.i(10,15))
    a.clouds(3,14,40,a.c((8,12),(7,6)))
    a.birds(a.i(54,111),a.i(17,32),3,a.c(9,1))
    a.stage(1)
    a.horizon=65
    a.fill(a.c(6,5),a.rolling(64,9,9,.6))
    forms=[[(21,40,13),(64,31,18),(171,54,14)],[(112,33,14),(145,25,14),(171,51,8)],[(12,41,13),(39,50,20)],[(77,40,8),(92,35,6),(162,34,29),(190,21,16)]][j]
    if j==0:
        a.l(a.c(4,1),8,26,46,38,37,56,35,69,41)
        a.l(a.c(6,5),3,26,43,38,33,56,31,69,37)
    for x,y,w in forms:butte(a,x+a.i(-4,4),y+a.i(-4,5),w+a.i(-2,3),78)
    a.stage(2)
    for layer in range(3):
        center=[144,42,84,155][j] if layer==1 else a.i(42,154)
        cx=center+a.i(-25,25)
        sign=1 if cx<a.sunX else -1
        y0=69+layer*12
        amp=a.i(11,20)
        width=a.i(26,54)
        h=[y0-amp*exp(-((x-cx)/width)**2)+4*sin(x/28+layer+j) for x in range(192)]
        bright,lit,shadow,deep=a.c((8,7,6,5),(7,6,5,4))
        a.fill(lit,h)
        for x in range(192):
            u=(cx-x)*sign
            if u<=0:continue
            delta=min(15,round(u*.29+6*sin(u/17)))
            for t in range(1,max(0,delta)):
                a.d(deep if u<36 and t in (2,5,9) else shadow,x,h[x]+t)
        a.curve(bright,enumerate(h))
    a.fill(a.c(7,6),a.rolling(97,3,3,.3))
    a.streaks(a.c(8,7),86,126,42,10)
    a.streaks(a.c(6,5),106,127,41,8)
    a.stage(3)
    a.pad()
    for x,h in [[(22,61),(43,31),(156,27),(180,45)],[(3,48),(34,43),(167,67)],[(15,61),(42,29),(153,32),(183,78)],[(27,68),(151,37),(175,45)]][j]:
        x+=a.i(-5,5);y=a.i(94,106)
        a.shadow(x,y,h//3,a.c(6,5))
        cactus(a,x,y,h+a.i(-6,6))
    for x in (7,21,39,151,171,189):
        y=a.i(110,127)
        a.stone(x,y,a.i(5,12),a.i(4,9),a.c((4,5,6),(1,4,5)))
        a.tuft(x+3,y+4,a.i(9,19),a.c((9,13,14),(1,9,13)))
    for _ in range(21):
        x=a.i(0,190);y=a.i(115,128)
        a.e(a.c(6,5),x,y,a.i(1,5),1)
        a.r(a.c(8,7),x,y-1,2)
