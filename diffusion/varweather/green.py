"""Deciduous canopy and open meadow. Hand-built branch, leaf and flower systems."""
from math import sin, cos, pi

def crown(a,x,y,w,h,colors,lit=True):
    shade,base,mid,top=colors
    a.e(shade,x,y,w,h)
    # Contiguous leaf masses with small staggered rims of backlight.
    for j in range(13):
        angle=2*pi*j/13
        u=x+cos(angle)*w*.76;v=y+sin(angle)*h*.72
        rw=w*a.f(.21,.49);rh=h*a.f(.28,.6)
        a.e(shade,u,v,rw,rh)
        if j>5 or lit:
            a.e(base,u,v-2,rw*.92,rh*.87)
            if j>5:a.e(mid,u,v-rh*.55,rw*.86,rh*.6)
    for k in range(19):
        u=x+a.f(-w,w);v=y+a.f(-h*.9,h*.88)
        c=mid if v<=y or lit else base
        a.e(c,u,v,a.f(.1,.33)*w,a.f(.14,.27)*h)
        if v<y or a.i(0,6)==0:
            a.r(top,u-2,v-1,4)
            a.r(top,u+1,v-2,3)
            a.d(top,u-4,v)

def tree(a,x,y,h,w,colors):
    bark=a.c(4,1)
    a.e(a.c(9,1),x,y,max(3,w*.59),1)
    a.p(bark,x-w*.17,y,x-w*.06,y-h*.65,x+w*.06,y-h*.64,x+w*.16,y)
    a.l(bark,2,x,y-h*.28,x+w*.64,y-h*.68)
    a.l(bark,2,x,y-h*.41,x-w*.45,y-h*.68)
    a.l(a.c(6,5),1,x+1,y-1,x,y-h*.4)
    crown(a,x,y-h*.74,w,h*.28,colors)
    if w>=13:
        crown(a,x-w*.64,y-h*.59,w*.57,h*.16,colors)
        crown(a,x+w*.72,y-h*.6,w*.5,h*.14,colors)

def trunk(a,x,y,w,dx,birch=False):
    dark,base,warm,lit=a.c((0,1,4,6),(0,1,4,5))
    if birch:dark,base,warm,lit=a.c((1,9,12,8),(1,4,6,7))
    s=1 if x<96 else -1
    # Root fan and broken rays of bark on the side towards the clearing.
    for k in range(5):
        u=x+a.i(-2*w,2*w)
        a.p(dark,x-w,y-3,x,y-w,u,y+a.i(1,6),x+w*.38,y-1)
    a.p(dark,x-w*1.6,y,x-w*.64,y-17,x+dx-w,-8,x+dx+w,-8,x+w*.73,y-16,x+1.7*w,y)
    a.p(base,x-s*w*.55,y-3,x+dx-s*w*.74,-7,x+dx+s*w*.9,-7,x+s*w*.61,y-15,x+s*w*1.18,y-1)
    a.p(warm,x+s*w*.46,y-3,x+dx-s*w*.19,-7,x+dx+s*w*.76,-7,x+s*w*.72,y-9)
    for k in range(18):
        v=a.i(0,y-10);u=x+dx*(1-v/y)+a.i(-w+2,w-2)
        if birch:
            a.r(a.pick((dark,warm)),u,v,a.i(1,max(2,w-2)),a.i(1,2))
        else:
            a.l(a.pick((dark,warm,base)),a.i(1,2),u,v,u-dx*.12,v+a.i(5,17))
    a.l(lit,1,x+dx+s*w*.83,5,x+(dx*.5)+s*w*.73,y*.47,x+s*w*.62,y-11)
    branch_y=a.i(33,58)
    a.l(dark,w,x+dx*.5,branch_y,x+s*w*2,branch_y-12,x+s*w*3,branch_y-26)
    a.l(warm,max(1,w//2),x+dx*.5+s*w*.52,branch_y-3,x+s*w*2,branch_y-13,x+s*w*3,branch_y-26)
    crown(a,x+s*w*3,branch_y-26,11,8,a.c((9,10,13,14),(1,4,13,6)))
    for k in range(3):a.e(a.c(13,9),x+a.i(-w,w),y-2,a.i(4,w),2)

def fern(a,x,y,h):
    for side in (-1,1):
        for degree in (1,2,3):
            dx=side*h*(.3+degree*.23);dy=-h*(1.2-degree*.27)
            a.l(9,1,x,y,x+dx*.46,y+dy*.81,x+dx,y+dy)
            for n in range(1,5):
                u=x+dx*n/5;v=y+dy*(n/5)**.58
                c=a.pick(a.c((13,14,11),(9,13,14)))
                a.l(c,1,u,v,u+side*2,v-3)
                a.l(c,1,u,v,u+side*3,v+1)

def mushroom(a,x,y,h):
    a.r(8,x-1,y-h,3,h)
    a.r(7,x-1,y-h,1,h)
    a.e(4,x,y-h,h*.72,h*.28)
    a.e(5,x,y-h-2,h*.61,h*.44)
    a.d(8,x-2,y-h-3);a.d(7,x+1,y-h-1);a.r(8,x,y-h-4,2)

def forest(a):
    j=a.j
    gap=[101,69,117,82][j]+a.i(-14,15)
    a.sunX=gap
    a.horizon=80
    a.r(a.c(12,7),0,0,192,128)
    a.e(8,gap,49,25,38)
    for k,c in enumerate(a.c((11,10,9),(6,5,4))):
        a.stage(1+k)
        for x in range(-5,199,9+7*k):
            u=x+a.i(-5,6)
            if abs(u-gap)<10+10*k:continue
            w=a.i(1,4)+k
            a.l(c,w,u,86,u+a.i(-7,7),0)
            v=a.i(32,67)
            a.l(c,max(1,w-2),u,v,u+a.i(-17,17),v-27)
        a.fill(c,a.rolling(65+k*8,6,5,1.8))
    a.stage(5)
    # Interrupted shafts of sunlight converge at the canopy gap.
    ramp=a.c([0,1,3,3,4,6,7,8,8,10,11,12,8,14,7,7],
             [0,4,3,3,5,6,7,8,8,13,11,12,8,14,7,7])
    for k in (-23,-8,-2,12,28):
        for y in range(18,84):
            x=round(gap+k*.58+(y-18)*(-.46+gap*.002))
            w=round(((y-16)*.065+2)*(1 if k in (-23,12) else .35))
            for u in range(max(0,x-w),min(192,x+w+1)):
                a.pix[u,y]=ramp[a.pix[u,y]]
    a.stage(6)
    back=a.c((9,10,13,14),(1,4,13,6))
    near=a.c((0,9,13,14),(0,1,9,13))
    for x in range(-6,210,16):
        if abs(x-gap)<16:continue
        crown(a,x,a.i(70,82),a.i(10,19),a.i(6,12),back)
    a.fill(a.c(13,13),a.rolling(84,5,4,.6))
    a.fill(a.c(14,7),a.rolling(96,7,3,.6))
    a.fill(a.c(13,13),a.rolling(111,6,4,.5))
    a.stage(8)
    a.pad()
    roots=[
        [(12,99,13,-11),(37,88,6,4),(151,87,6,-13),(175,103,15,12)],
        [(11,90,8,11),(42,98,10,-26),(166,101,17,-18)],
        [(11,101,9,2),(31,90,8,7),(49,86,6,-9),(152,84,6,9),(178,98,12,7)],
        [(2,97,12,1),(32,87,7,9),(146,84,5,-7),(187,90,11,-5)]][j]
    for x,y,w,dx in roots:
        x+=a.i(-5,4)
        a.shadow(x,y,w+15,a.c(9,1))
        trunk(a,x,y,w,dx+a.i(-5,5),j==2)
    if j==3:
        a.l(0,20,135,91,201,76)
        a.l(4,13,135,88,201,74)
        a.l(13,5,139,82,201,69)
        for c,n in ((1,11),(6,8),(4,6),(6,4),(4,1)):a.e(c,139,91,n*.76,n)
    a.stage(9)
    for x in range(-5,215,22):
        h=a.i(9,20) if abs(x-gap)<32 else a.i(20,29)
        crown(a,x,a.i(-2,13),a.i(15,25),h,back)
    for x in [2,27,157,186]:
        crown(a,x,a.i(11,29),a.i(19,27),a.i(14,22),near,False)
        for _ in range(3):
            u=x+a.i(-14,14);v=a.i(35,60)
            a.l(9,1,u,32,u+1,v)
            for y in range(33,v,5):a.e(13,u+a.pick((-1,2)),y,2,1)
    a.stage(10)
    a.streaks(a.c(13,6),86,116,40,9)
    for x in range(-9,207,17):
        y=124 if 35<x<159 else a.i(103,119)
        crown(a,x,y+6,a.i(13,22),a.i(6,12),near,False)
        a.tuft(x,y,a.i(5,13),a.c((9,13,14),(1,9,13)))
    for x in [9,32,153,182]:
        y=a.i(110,123)
        fern(a,x,y,a.i(14,22))
        mushroom(a,x-7,y+3,a.i(5,10))
        mushroom(a,x-1,y+4,4)
    for k in range(36):
        x=a.i(13,175);y=a.i(24,86)
        if 63<x<137 and 45<y<80:continue
        a.r(a.pick((8,7,14)),x,y,a.i(1,2))

def mill(a,x,y,h):
    r=round(.26*h)
    a.e(a.c(9,1),x,y,r,1)
    a.p(4,x-r*.68,y,x-r*.34,y-h*.76,x+r*.39,y-h*.76,x+r*.68,y)
    a.p(8,x-r*.61,y-1,x-r*.3,y-h*.76,x+r*.23,y-h*.76,x+r*.22,y-1)
    a.p(5,x-r*.72,y-h*.7,x,y-h*.9,x+r*.62,y-h*.7)
    a.r(4,x-1,y-5,3,5)
    cy=y-h*.69
    angle=a.f(.25,.93)
    for k in range(4):
        t=angle+k*pi*.5
        dx=cos(t);dy=sin(t)
        a.l(1,1,x,cy,x+dx*r*1.52,cy+dy*r*1.52)
        a.l(4,3,x+dx*r*.68,cy+dy*r*.68,x+dx*r*1.47,cy+dy*r*1.47)
        a.l(7,1,x+dx*r*.77-dy,cy+dy*r*.77+dx,x+dx*r*1.38-dy,cy+dy*r*1.38+dx)
    a.e(1,x,cy,2);a.d(7,x,cy)

def flower(a,x,y,h,shade):
    dx=a.i(-4,4);u=x+dx;v=y-h
    a.l(a.c(9,1),1,x,y,u,v)
    a.l(a.c(14,13),2,x+dx*.32,y-h*.38,x+dx*.32+4,y-h*.38-3)
    if h>12:
        for k in range(5):
            t=k*pi*.4+.3
            a.e(shade,u+cos(t)*2.3,v+sin(t)*2,1.3,1.2)
        a.e(7 if shade!=7 else 4,u,v,1)
    else:
        a.r(shade,u-1,v,3);a.r(shade,u,v-1,1,3)
        a.d(7 if shade!=7 else 4,u,v)

def meadow(a):
    j=a.j
    a.air((10,11,12,8),(2,3,15,7),63)
    a.sun([137,72,110,51][j]+a.i(-19,17),a.i(16,26)+a.s*8,a.i(7,12))
    a.clouds(7,8,41,a.c((8,12),(8,15)))
    a.birds(a.i(65,116),a.i(20,42),4,a.c(9,4))
    a.horizon=64
    a.stage(1)
    for k,col in enumerate(a.c((10,13,14),(2,4,13))):
        h=a.rolling(57+k*11,11,3,.23)
        a.fill(col,h)
        if k==1:
            for x in range(-4,199,5):
                a.e(col,x,h[min(191,max(x,0))],a.i(3,7),a.i(2,5))
    a.stage(2)
    back=a.c((9,13,14,7),(1,9,13,7))
    grass=a.c((14,13),(7,14))
    y0=a.rolling(81,7,4,.3)
    a.fill(grass[0],y0)
    a.fill(grass[1],a.rolling(102,7,3,.4))
    a.fill(a.c(9,13),a.rolling(121,4,5,.2))
    a.pad()
    if j==0:
        mill(a,38+a.i(-9,9),72,a.i(34,45))
        tree(a,165,85,46,20,back)
    if j==1:
        for x in [107,122,136,153,171]:tree(a,x,a.i(66,75),a.i(23,40),a.i(4,7),back)
        tree(a,16,91,72,28,back)
    if j==2:
        for x in (15,39,64,146,178):tree(a,x+a.i(-6,6),a.i(71,86),a.i(18,32),a.i(9,13),back)
        for x in (12,34,160,178):
            a.r(4,x,83,3,13);a.r(7,x,83,3)
            a.r(4,x-19,86,41,2);a.r(6,x-19,90,41,2)
    if j==3:
        tree(a,158+a.i(-7,7),88,78,38,back)
        tree(a,17,75,21,11,back)
    a.stage(3)
    for _ in range(119):
        x=a.i(0,191);y=a.i(76,115)
        if 50<x<138 and 90<y<111:continue
        a.r(a.pick([13,14,7,8,5,15]),x,y,a.i(1,3))
    a.stage(4)
    for x in range(-6,207,6):
        edge=x<45 or x>145
        y=a.i(101,126) if edge else a.i(123,137)
        a.tuft(x,y,a.i(7,16),a.c((9,13,14),(1,9,13)),6)
        if edge or x%3==0:
            flower(a,x,y,a.i(10,21) if edge else a.i(5,11),a.pick((8,7,15,5)))
    for x in [0,13,30,41,147,163,180,190]:
        flower(a,x+a.i(-4,4),a.i(123,131),a.i(13,22),a.pick((8,8,7,15,5)))
