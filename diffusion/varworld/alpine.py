"""Mountain and forest lake families. Summit outlines and bank construction are drawn from separate controls."""
import math
from .paint import clamp
def pine(g,x,y,h,c=0,rim=None,lean=0,q=None):
    if q is None:q=g.rng(('fir',x,y,h))
    rim=c if rim is None else rim
    g.l(c,3 if h>49 else 2 if h>27 else 1,x,y,x+lean,y-h)
    if h<=10:g.p(c,x-h*.2,y,x+lean,y-h,x+h*.23,y);return
    n=4 if h<20 else 6 if h<43 else 9
    for j in range(n):
        t=.07+.82*j/n;u=x+lean*(1-t);v=y-h*(1-t)
        a=h*(.04+t*.188)*q.uniform(.7,1.22);b=h*1.45/n
        g.p(c,u,v-b*.21,u-a*.64,v+b*.57,u-a,v+b*.88,u-a*.33,v+b*.8,u-a*.6,v+b*1.12,u,v+b*.96,
              u+a,v+b*1.15,u+a*.7,v+b*.74,u+a*1.12,v+b*.91,u+a*.43,v+b*.44)
        if h>24:
            g.l(rim,1,u-.5,v,u-a*.52,v+b*.5,u-a,v+b*.84)
            for k in range(3):g.d(c,u+q.uniform(-.83,.8)*a,v+b*q.uniform(.56,1.14))
def woods(g,x,end,y,lo=6,hi=15,c=None,tag=0,step=4):
    q=g.rng(('woods',x,tag))
    for u in range(x,end,step):
        pine(g,u+q.randint(-2,2),y+q.randint(-1,2),q.randint(lo,hi),g.sh if c is None else c,q=q)
def peak(g,x,y,w,h,shift=0,cone=False,dim=False):
    q=g.rng(('peak',x,y))
    tone={'daylight':(10,9,12,8,11),'dawn':(2,1,15,8,3),'sunset':(2,1,15,8,3),'moonlight':(9,1,10,12,2)}[g.light]
    base,dark,snow,lit,fog=tone
    if dim:base,dark,snow,lit=fog,base,snow,snow
    if cone:
        profile=[(-1,.98),(-.66,.79),(-.38,.51),(-.19,.22),(-.095,0),(-.02,.022),(.086,0),(.23,.29),(.38,.49),(.59,.76),(1,1)]
    else:
        profile=[(-1,1),(-.78,.72),(-.71,.75),(-.63,.61),(-.52,.49),(-.45,.52),(-.27,.26),(-.23,.29),(-.1,.13),(0,0),(.065,.09),(.13,.11),(.23,.28),(.31,.25),(.5,.47),(.55,.58),(.78,.75),(1,.96)]
    flip=1 if g.sx<x else -1
    points=[]
    for a,b in profile:
        if b>.09 and not cone:b+=q.uniform(-.038,.045)
        points.extend((x+flip*w*a+shift*b,y+h*b))
    g.p(base,*points,x+w*flip+shift,y+h+10,x-w*flip+shift,y+h+10)
    j=10 if cone else 18
    g.p(dark,*points[j:],x+w*flip+shift,y+h+8,x+shift,y+h+8,x+flip*w*.08,y+h*.71,x-flip*w*.02,y+h*.62,x+flip*w*.13,y+h*.56,x,y+h*.21)
    def at(u,v):return (x+flip*w*u+shift*v,y+v*h)
    a=4 if cone else 10;z=18 if cone else 28
    g.p(snow,*points[a:z],*at(.26,.37),*at(.15,.23),*at(.23,.48),*at(.05,.23),*at(.06,.4),*at(-.067,.26),*at(-.23,.47),*at(-.16,.28),*at(-.37,.52))
    g.p(lit,*points[a:j+2],*at(.014,.16),*at(-.11,.12),*at(-.27,.34),*at(-.21,.23))
    for j in range(14):
        side=q.choice([-1,-1,1]);v=q.uniform(.3,.81);u=q.uniform(.25,.88)*v*side
        length=q.uniform(.09,.2)
        g.l(fog if side<0 else base,1,*at(u,v),*at(u+length*.41*side,v+length*.48),*at(u+length*side,v+length))
        if j%4==0:g.l(snow,1,*at(u,v),*at(u+length*.35*side,v+length*.31))
def cabin(g,x,y,size=1,kind=0):
    k=size
    roof=4 if not g.night else 1
    def at(u,v):return x+k*u,y+k*v
    g.r(0,*at(-11,-12),24*k,12*k);g.r(4,*at(-10,-10),21*k,9*k)
    g.r(0,*at(5,-22),3*k,13*k)
    for j in range(2):g.r(1,*at(-10,-3-j*4),22*k)
    g.p(0,*at(-15,-10),*at(-6,-20),*at(6,-20),*at(15,-10))
    g.p(roof,*at(-6,-19),*at(6,-19),*at(13,-11),*at(1,-11))
    g.l(g.shine,1,*at(-15,-10),*at(-6,-20),*at(6,-20),*at(15,-10))
    for u in (-9,-2,5):
        g.r(7,*at(u,-8),4*k,4*k);g.r(6,*at(u+1,-8),k,4*k)
    g.r(0,*at(-13,-1),27*k,2*k);g.d(7,*at(-6,-14))
    if kind:
        for j in (-11,11):g.r(0,*at(j,0),3*k,8*k)
        g.r(4,*at(-17,2),39*k,3*k)
        g.r(g.shine,*at(-17,2),39*k)
def falls(g,x,y,bottom,w=11):
    q=g.rng(('falls',x))
    for j in range(-w,w):
        tone=[9,10,11,12] if not g.night else [1,9,10,11]
        c=tone[q.choice([0,1,1,2,3])]
        g.r(c,x+j,y,1,bottom-y+1)
        g.r(tone[3],x+j,y,1,q.randint(0,8))
    for j in range(13):g.e(q.choice([10,11,12] if not g.night else [9,10,11]),x+q.randint(-w-2,w+2),bottom-q.randint(0,3),q.randint(1,4),q.randint(1,2))
def shelf(g,x,base,w,h,c):
    top=base-h
    g.p(c,x-w,base,x-w*.8,top+h*.4,x-w*.62,top+h*.31,x-w*.62,top+2,x-w*.37,top,x+w*.6,top,x+w*.82,top+3,x+w*.8,top+h*.53,x+w,base)
    for j in range(5):
        u=x+w*(j-2)*.27
        g.r(0 if c==1 else 1,u,top+4,w*.09,(.3+j%2*.4)*h)
    g.r(g.shine,x-w*.54,top,w*1.1)
def trestle(g,x,y,end,h):
    g.r(0,x,y,end-x,4);g.r(g.shine,x,y,end-x)
    for u in range(x,end-9,13):
        g.r(0,u,y+2,3,h);g.r(4,u+1,y+3,1,h-3)
        g.l(0,1,u,y+4,u+12,y+h,u+12,y+3,u,y+h)
    g.r(1,x,y-4,end-x)
    for u in range(x,end,9):g.r(1,u,y-4,1,5)
def mountain(g):
    q=g.rng('mountains');k=g.idx;h=g.h;x=q.randint(122,162) if g.bank>0 else q.randint(30,72)
    y=q.randint(5,19)+(5 if g.high else 0)
    g.ridge(h,14,g.far,0)
    if k in (0,1,3,4):
        if k==1:
            peak(g,x,y,94,h-y,cone=True)
            for v in [h-13,h-9,h-6]:g.r(12 if g.day else g.far,q.randint(-7,71),v,q.randint(80,149))
        else:
            for j in range(4):
                a=q.randint(-12,28)+52*j;b=q.randint(17,37)
                if abs(a-x)<22:continue
                peak(g,a,b,q.randint(29,56),h-b,dim=True)
            peak(g,x,y,q.randint(47,66),h-y,shift=q.randint(-8,8))
            if k==0:
                u=x-32*g.bank
                peak(g,u,y+9,40,h-y-7)
        g.ridge(h+5,10,g.near,1)
        woods(g,-3,197,h,4,13,g.sh,1)
        if k==3:
            lft=q.randint(7,18);right=q.randint(157,176)
            line=lambda x:19+.13*x+13*math.sin(x*.016)
            for u in (lft,right):
                a=line(u)
                g.l(0,2,u-6,h,u,a,u+6,h);g.r(0,u-6,a,13,2)
                for j in range(3):g.l(1,1,u-4,a+4+j*9,u+3,a+13+j*9,u-4,a+13+j*9)
            g.l(0,1,*[v for u in range(-3,196,6) for v in (u,line(u))])
            for u in (q.randint(20,49),q.randint(136,164)):
                a=line(u);g.r(0,u,a,1,6);g.r(0,u-6,a+5,13,10);g.r(5,u-5,a+9,11,5)
                g.r(7,u-4,a+6,4,3);g.r(7,u+1,a+6,4,3)
        if k==4:
            side=20 if g.bank<0 else 172
            shelf(g,side,h,39,34,1);woods(g,side-17,side+17,h-33,6,15,0,34)
            falls(g,side-4,h-33,h,6)
    elif k==2:
        for j in range(7):
            u=q.randint(3,26)+j*30
            shelf(g,u,h,q.randint(7,21),q.randint(9,28),2 if g.night else 4)
        for j in range(3):
            a=x+(j-1)*q.randint(18,30)
            shelf(g,a,h,q.randint(9,19),h-y-q.randint(1,18),1 if g.night else 5)
        g.ridge(h+3,8,g.sh,2)
    elif k==5:
        for j in range(9):g.e([1,2,4][j%3],x+j*3,y-3-j*2,4+j*.6,2+j*.42)
        g.p(1,x-75,h,x-26,y+16,x-9,y,x+7,y,x+32,y+22,x+84,h)
        g.l(5,4,x-32,y+24,x-9,y,x+5,y,x+10,y+14,x+25,y+23)
        g.l(6,2,x-32,y+24,x-9,y,x+5,y,x+10,y+14,x+25,y+23)
        g.l(7,1,x-9,y,x+5,y)
        for j in range(24):g.d(q.choice([5,6,7]),x+q.randint(-13,15),y+q.randint(-7,3))
        g.ridge(h,10,g.sh,2)
    else:
        for j in range(13):
            xx=18*j+q.randint(-9,4);w=q.randint(8,13);yy=q.randint(10,50)
            g.p(g.near,xx-w,h,xx-w*.7,yy+9,xx-2,yy,xx+3,yy,xx+w*.6,yy+3,xx+w,h)
            g.p(g.sh,xx,yy+2,xx+w*.6,yy+3,xx+w,h,xx-1,h,xx+2,yy+18)
            g.r(g.shine,xx-3,yy,6)
        for j in range(8):g.r(g.far,q.randint(-20,170),q.randint(h-19,h-5),q.randint(15,59))
    g.water(strength=1.28)
    if k in (0,1,3,4,6):
        for side in (1,-1):
            a=1 if side==1 else 191
            g.p(g.sh,a,h-10,a+side*24,h-3,a+side*41,h+10,a,h+15)
            for j in range(5):pine(g,a+side*q.randint(1,25),h+q.randint(3,11),q.randint(17,39),0,g.near,q=q)
    else:
        for j in range(5):g.rock(q.choice([q.randint(1,25),q.randint(162,188)]),h+15,30,q.randint(12,28))
    g.gulls()
def lake(g):
    q=g.rng('lake');h=g.h;k=g.idx
    x=q.randint(143,166) if g.bank>0 else q.randint(22,45)
    g.ridge(h-4,16,g.far,6)
    if k in (0,2,6):
        for j in range(3):
            a=q.randint(-26,30)+82*j;y=q.randint(14,33)
            peak(g,a,y,q.randint(42,86),h-y,dim=j==0)
    g.ridge(h+2,13,g.near,9)
    woods(g,0,193,h-1,6,16,g.sh,1,3)
    if k in (1,5):
        g.e(g.sh,x,h-2,36,7)
        for j in range(5):pine(g,x+q.choice([-1,1])*q.randint(14,29),h,q.randint(17,43),0,g.near,q=q)
        cabin(g,x,h-4 if k==1 else h-5,q.uniform(1,1.34),k==5)
    elif k==2:
        shelf(g,x,h,52,28,1)
        woods(g,x-25,x+21,h-27,7,17,0,32)
        falls(g,x+6,h-28,h,9);falls(g,x-16,h-17,h,2)
    elif k==4:
        trestle(g,x-46,h-14,x+49,16)
        pine(g,x-32,h-14,31,1,g.near,q=q)
    elif k==3:
        for j in range(2):
            u=[21,171][j]
            for a in range(6):pine(g,u+q.randint(-21,21),h,q.randint(19,42),1,g.near,q=q)
    g.water(strength=1.)
    if k in (0,6):
        center=x-17*g.bank
        g.e(1,center,h+8,31,4)
        for j in range(4):
            u=center+q.randint(-20,17)
            pine(g,u,h+7,q.randint(22,49),0,g.near,lean=q.randint(-7,9) if k else 0,q=q)
            g.rock(u,h+10,11,q.randint(3,6))
        g.r(0,center-29,h+9,57,2)
        for j in range(10):g.r(1,center+q.randint(-20,16),h+13+j*2,q.randint(5,16))
    for side in (0,1):
        a=0 if side==0 else 191;direction=1 if side==0 else -1
        for j in range(q.randint(2,4)):
            v=a+direction*q.randint(0,17)
            pine(g,v,h+19,q.randint(37,66),0,9,q=q)
        g.p(0,a,h+5,a+direction*17,h+12,a+direction*41,h+24,a,h+30)
        if k==3:
            for j in range(25):
                v=a+direction*q.randint(0,38)
                g.l(0,1,v,h+25,v+q.randint(-6,6),h+q.randint(3,21))
    g.gulls()
def paint(g):
    if g.name=='mountains':mountain(g)
    else:lake(g)

