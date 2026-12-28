"""Sakura landscapes and pond architecture."""
import math
from .coast import cottage
from .alpine import peak
def bloom(g,x,y,a,q,dim=False):
    if dim:tones=[1,2,3,15] if g.night else [4,5,15,7]
    else:tones=[1,2,3,15] if g.night else [2,3,15,8] if g.light=='dawn' else [4,5,15,8]
    dark,mid,warm,hit=tones
    g.e(dark,x,y,a,a*.58)
    for j in range(11):
        u=j*math.tau/11
        xx=x+a*.76*math.cos(u);yy=y+a*.41*math.sin(u)
        b=a*q.uniform(.19,.39)
        g.e(mid if yy<y+2 else dark,xx,yy,b,b*.8)
    g.e(mid,x,y-a*.18,a*.76,a*.45)
    for j in range(int(a*1.66)):
        u=x+q.uniform(-.82,.82)*a;v=y+q.uniform(-.68,.23)*a
        g.r(warm if v<y-a*.19 else mid,u,v,q.randint(1,4),q.randint(1,3))
        if j%3==1:g.d(hit,u+1,v-1)
def trunk(g,x,y,h,a=1,tag='tree'):
    q=g.rng(tag)
    def xy(u,v):return x+a*h*u,y-h*v
    c=1 if g.night else 4
    g.p(0,*xy(-.17,0),*xy(-.06,.12),*xy(-.036,.43),*xy(.08,.65),*xy(.11,.54),*xy(.043,.29),*xy(.055,.09),*xy(.18,0))
    for path in [[0,.41,.08,.63,.06,.82,.36,1],[0,.25,.17,.46,.42,.6,.53,.78],[.04,.49,-.28,.71,-.36,.9],[.07,.75,-.15,.88,-.19,1]]:
        curve=[v for i in range(0,len(path),2) for v in xy(*path[i:i+2])]
        g.l(0,max(2,h*.063),*curve)
        g.l(c,max(1,h*.025),*[v-1 for v in curve])
    g.l(c,2,*xy(.058,.06),*xy(.023,.28),*xy(.08,.45))
    for u,v,r in [(-.37,.76,.19),(-.21,.91,.2),(.36,1,.24),(.15,.91,.19),(.56,.76,.17),(.06,.72,.14),(.33,.64,.13),(-.09,1.04,.25)]:
        bloom(g,*xy(u,v),r*h,q)
def pagoda(g,x,y,h):
    g.r(1,x-8,y-h+16,17,h-12)
    for j in range(4):
        b=y-h+11+j*(h-9)/4;w=9+j*3
        g.r(5,x-w*.59,b,w*1.18,9)
        for u in range(-1,2):g.r(7,x+u*w*.31,b+3,2,4)
        g.p(0,x-w-1,b-1,x-w*.48,b-1,x,b-7,x+w*.54,b-1,x+w+2,b-2,x+w-1,b+2,x-w+1,b+2)
        g.l(g.shine,1,x-w-1,b-2,x-w+3,b-1,x-1,b-5)
        g.r(0,x-w*.81,b+7,w*1.62)
    g.r(0,x,y-h-5,1,10);g.r(6,x-1,y-h,3,2);g.d(7,x,y-h-6)
def gate(g,x,y):
    for j in [-1,1]:
        g.l(0,6,x+14*j,y,x+11*j,y-39)
        g.l(5,4,x+14*j,y-3,x+11*j,y-36)
        g.l(6,1,x+14*j-1,y-4,x+11*j-1,y-36)
        g.r(1,x+14*j-3,y-4,7,4)
    g.r(4,x-19,y-31,39,5);g.r(5,x-19,y-31,39,3)
    g.r(5,x-21,y-38,43,4)
    g.p(0,x-24,y-42,x-9,y-39,x+9,y-39,x+24,y-42,x+21,y-37,x-21,y-37)
    g.l(6,1,x-24,y-42,x-9,y-39,x+9,y-39,x+24,y-42)
    g.r(0,x-3,y-35,7,8);g.r(7,x-1,y-34,2,4)
def bridge(g,x,y,w):
    curve=lambda a:y-4-13*(1-a*a)
    for i in range(-w,w):
        a=i/w
        v=curve(a)
        g.r(0,x+i,v,1,6)
        g.r(5,x+i,v,1,3)
        g.d(0,x+i,v-6);g.d(6,x+i,v-7)
        if i%7==0:
            g.r(4,x+i,v-8,2,9);g.d(7,x+i,v-9)
    for u in (x-w,x+w):g.r(1,u-2,y-12,5,14);g.r(7,u-1,y-15,3,3)
def roof(g,x,y,k):
    def a(u,v):return x+u*k,y-v*k
    g.r(0,*a(-19,17),39*k,17*k)
    for u in range(-17,17,6):
        g.r(7 if g.night else 8,*a(u,12),5*k,9*k);g.r(4,*a(u,8),5*k);g.r(4,*a(u+2,12),1,9*k)
    g.r(4,*a(-7,13),8*k,13*k)
    g.p(0,*a(-24,14),*a(-8,33),*a(9,33),*a(24,14))
    g.p(1 if g.night else 4,*a(-8,31),*a(9,31),*a(22,16),*a(3,16))
    for j in range(6):g.l(9 if g.night else 5,1,*a(-5+3*j,29),*a(4+3*j,17))
    g.l(6 if not g.night else 11,1,*a(-24,15),*a(-8,34),*a(9,34),*a(24,15))
    g.r(0,*a(-22,15),45*k,2)
    for u in (-13,-9):
        g.r(7,*a(u,22),2*k,4*k);g.e(5,*a(u+27,12),1.5*k,2.5*k)
def pond(g,x,h,k,q):
    if k==0:
        for j in range(38):
            u=q.choice([q.randint(0,34),q.randint(149,191)])
            g.l(9,1,u,h,u+q.randint(-6,6),h-q.randint(5,17))
    elif k==1:
        cottage(g,x,h,37,21);g.r(1,x-22,h-19,46,3)
        for u in range(-13,15,6):g.r(7,x+u,h-13,4,10)
        g.p(0,x-24,h-20,x-12,h-24,x,h-32,x+21,h-23,x+27,h-25,x+24,h-19)
    elif k==2:bridge(g,x-10,h,38)
    elif k==3:
        for j in range(22):
            u=x+q.randint(-20,22);v=h-q.randint(10,37)
            g.l(9,1,u,v,u+q.randint(-2,1),v-22)
            g.r(10,u-1,v+1,1,4)
        g.l(1,5,x+6,h,x+1,h-17,x+5,h-37)
        for j in range(3):bloom(g,x+j*15-15,h-39,15,q)
    elif k==4:
        g.r(0,x-19,h-3,39,4)
        for i in (-1,1):g.r(5,x+i*14,h-24,3,21)
        g.p(1,x-21,h-21,x,h-36,x+22,h-21)
        g.r(0,x-22,h-22,46,3);g.r(7,x-22,h-23,46)
        g.r(4,x,h-18,1,6);g.e(7,x,h-11,3,4)
    elif k==5:gate(g,x,h)
    else:
        roof(g,x+8,h,1)
        g.e(0,x-12,h-7,11);g.e(4,x-12,h-7,9)
        for j in range(4):g.l(0,1,x-12-10*math.sin(j*.785),h-7-10*math.cos(j*.785),x-12+10*math.sin(j*.785),h-7+10*math.cos(j*.785))
def paint(g):
    q=g.rng('grove');k=g.idx;h=g.h
    grove=g.name=='cherry grove'
    x=q.randint(129,156);side=q.choice([-1,1])
    g.ridge(h+1,18,g.far,18)
    if grove and k in (0,2,4):
        peak(g,q.randint(85,115),q.randint(11,24),75,h-16,cone=True,dim=True)
    if not grove or k!=1:
        for j in range(14):bloom(g,j*15,h-q.randint(4,11),q.randint(8,15),q,True)
    g.r(1,0,h-3,192,4)
    if grove:
        if k==0:
            roof(g,x,h,1.22);roof(g,x-46,h,.73)
        elif k==1:trunk(g,170,h,66,-1)
        elif k==2:gate(g,x,h)
        elif k==3:bridge(g,x-24,h,59)
        elif k==4:pagoda(g,x,h,49)
        elif k==5:roof(g,x,h,.78)
        else:
            for i in range(16):
                u=q.randint(131,190);v=q.randint(-5,34);dx=q.randint(-13,15)
                g.l(1,3,u,h,u+dx,v);g.l(10,1,u-1,h,u+dx-1,v)
                for j in range(3):
                    y=v+9+j*11;a=u+dx*(1-(y-v)/(h-v))
                    g.p(9,a,y,a+10,y-4,a+6,y)
    else:pond(g,x,h,k,q)
    g.water(strength=1.05)
    if not grove and k in (0,5):
        for j in range(29):
            u=q.randint(0,191);y=q.randint(h+2,118)
            if k==0:
                g.e(9,u,y,q.randint(2,5),1)
                if j%3==0:g.r(15,u-1,y-2,3,2);g.d(8,u,y-3)
            else:
                g.r(6,u,y,4,4);g.r(7,u+1,y,2,4);g.r(0,u-1,y+4,6)
                g.r(7,u,y+7,4)
    if grove and k==1:trunk(g,17,h+27,81,1,'large')
    elif k in (2,4,5) or not grove:trunk(g,4,h+14,76,1,'left')
    else:trunk(g,191,h+10,77,-1,'right')
    if grove and k==5:
        for i in range(193):
            y=8+int(16*math.sin(i*math.pi/192))
            g.d(0,i,y)
            if i%18==12:
                g.r(0,i,y,1,6);g.e(5,i,y+7,3,4);g.r(7,i-1,y+4,3,6);g.r(0,i-2,y+11,5)
    for j in range(38 if g.weather!='wind' else 72):
        u=q.randint(0,191);v=q.randint(0,min(116,h+31))
        c=q.choice([15,3,8 if not g.night else 2])
        g.r(c,u,v,q.choice([1,2,3]))
        if j%5==0:g.d(c,u+1,v-1)
