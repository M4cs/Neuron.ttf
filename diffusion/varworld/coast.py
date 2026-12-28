"""Coastal cliffs and harbor architecture with seven authored staging plans each."""
import math
from .alpine import falls,trestle
def tower(g,x,y,h=34,red=False):
    w=h*.14;t=y-h
    body=5 if red else 12 if g.night else 8
    shadow=4 if red else 9 if g.night else 15 if not g.day else 11
    g.p(0,x-w-2,y,x-w+1,t,x+w-1,t,x+w+2,y)
    g.p(body,x-w-1,y,x-w+2,t,x+w-2,t,x+w+1,y)
    g.p(shadow,x+w*.25,y,x+w*.4,t,x+w-2,t,x+w+1,y)
    for f in [.32,.61]:
        g.r(8 if red else 5,x-w,t+f*h,w*2+1,h*.12)
        g.r(1,x-1,t+f*h-4,2,3)
    g.r(0,x-w-2,t-2,w*2+5,4)
    g.r(0,x-w,t-8,w*2+1,7)
    g.r(7,x-w+1,t-7,w*2-1,4)
    g.r(8,x-2,t-7,3,4)
    g.p(0,x-w-2,t-8,x,t-14,x+w+3,t-8)
    g.l(5,2,x-w-2,t-8,x,t-13,x+w+1,t-8)
    g.r(0,x,t-18,1,6);g.d(7,x,t-18)
    if g.night:
        dx=-1 if x>96 else 1
        g.l(7,1,x+dx*(w+3),t-5,x+dx*24,t-5)
        g.l(11,1,x+dx*26,t-5,x+dx*44,t-6)
def cottage(g,x,y,w,h,k=0):
    a=5 if k%2 else 4
    body=[1,9,2][k%3] if g.night else [12,7,15,8][k%4]
    roof=5 if not g.night else 0
    g.r(1,x-w*.5-1,y-h,w+2,h)
    g.r(body,x-w*.5,y-h+1,w,h-2)
    g.r(a,x+w*.19,y-h+1,w*.31,h-1)
    g.p(roof,x-w*.5-2,y-h+1,x-w*.17,y-h-w*.33,x+w*.54,y-h+1)
    g.l(7 if not g.day else 4,1,x-w*.5-2,y-h,x-w*.17,y-h-w*.33,x+w*.54,y-h)
    g.r(0,x-2,y-4,3,4)
    if h>7:
        g.r(6 if g.night else 1,x-w*.3,y-h+2,2,3)
        g.r(8 if g.night else 9,x+2,y-h+2,2,3)
def cliff(g,x,y,w,h,q,green=False):
    a=x-w*.5;end=x+w*.5
    dark=0 if g.night else 1
    stone=g.near
    top=13 if green and g.day else 9 if g.night else 4
    pts=[]
    for u in range(9):
        v=math.sin((u+.1)*.342)
        z=y-h*(.26+.7*math.sqrt(v))-q.randint(0,4)
        pts.append((round(a+w*.125*u),round(z)))
    g.p(dark,a-4,y,*[n for p in pts for n in p],end+5,y)
    for j,((u,v),(s,t)) in enumerate(zip(pts,pts[1:])):
        g.p(stone if j%2 else dark,u,v,s,t,s+2,y-2,u+1,y-1)
        if j%2==0:g.l(0,1,u,v+2,u+2,y-1)
        g.l(top,3,u,v,s,t)
        if j<4:g.l(14 if green and g.day else g.shine,1,u,v-1,s,t-1)
    g.r(dark,a,y-2,w,4)
def boat(g,x,y,w,c=1,kind=0,flag=True):
    h=w*.78;roof=5 if not g.night else 2
    g.p(0,x-w*.58,y-6,x+w*.52,y-6,x+w*.3,y,x-w*.39,y)
    g.r(c,x-w*.48,y-5,w*.91,2);g.r(g.shine,x-w*.51,y-6,w)
    if kind==0:
        g.r(0,x,y-h,1,h-5)
        g.p(8 if not g.night else 12,x-1,y-h+2,x-1,y-9,x-w*.46,y-9)
        g.p(15 if not g.day else 11,x+2,y-h+6,x+2,y-8,x+w*.36,y-8)
        g.l(1,1,x-w*.47,y-8,x,y-h,x+w*.39,y-7)
        g.r(0,x-w*.5,y-8,w,1)
        if flag:g.p(5,x,y-h,x+8,y-h+2,x,y-h+4)
    else:
        g.r(1,x-w*.26,y-17,w*.43,11);g.r(8,x-w*.23,y-16,w*.39,8)
        g.r(roof,x-w*.31,y-19,w*.52,3)
        for j in range(3):g.r(7 if g.night else 9,x-w*.2+j*w*.11,y-15,w*.09,4)
        g.l(0,2,x+w*.23,y-6,x+w*.23,y-32)
        g.l(0,1,x+w*.23,y-31,x+w*.5,y-7)
        g.r(5,x+w*.23,y-30,7,3)
def stone_bridge(g,x,y,w,h,n):
    g.r(1,x,y,w,5);g.r(g.shine,x,y,w)
    for j in range(n):
        a=x+w*j/n;b=x+w*(j+1)/n;m=(a+b)/2
        g.r(1,a,y,4,h)
        g.p(1,a,y+4,b,y+4,b,y+h*.63,b-4,y+h*.48,b-8,y+7,m,y+5,a+8,y+7,a+4,y+h*.56,a,y+h*.69)
        g.l(g.near,1,a+4,y+h*.47,a+8,y+6,m,y+4,b-8,y+6,b-4,y+h*.45)
    g.r(1,x+w-3,y,4,h)
def coast(g):
    q=g.rng('shore');h=g.h;k=g.idx
    x=q.randint(139,162) if g.bank>0 else q.randint(28,53)
    far=194 if x<96 else -2
    cliff(g,far,h,78,q.randint(10,23),q,True)
    if k==0:
        cliff(g,x,h,72,15,q,True)
        tower(g,x,h-16,q.randint(21,32))
        cottage(g,x+14,h-14,13,9);g.rock(x+35,h+1,20,8)
    elif k==1:
        # One continuous cliff creates an opening looking back out to the horizon.
        y=h-q.randint(32,44)
        g.p(g.sh,x-40,h,x-37,y+14,x-26,y+5,x-12,y+4,x-6,y,x+26,y+4,x+40,h,
              x+17,h,x+14,y+20,x+5,y+12,x-4,y+12,x-12,y+17,x-17,y+25,x-17,h)
        g.p(g.near,x-40,h,x-37,y+14,x-26,y+5,x-12,y+4,x-19,y+17,x-27,h)
        g.l(10 if g.night else 7,2,x-37,y+14,x-26,y+5,x-10,y+4,x-6,y,x+26,y+4)
        g.l(g.near,2,x+17,h,x+14,y+19,x+5,y+11,x-4,y+11)
        cliff(g,42,h,22,23,q)
    elif k==2:
        cliff(g,x,h,95,23,q,True)
        for j in range(3):
            for u in range(j+3):
                a=x+(u-(j+2)*.5)*13+j*4
                cottage(g,a,h-28+j*9,q.randint(10,15),q.randint(7,14),u+j)
        g.r(1,x-10,h-51,8,28);g.p(5,x-11,h-51,x-6,h-59,x-1,h-51);g.r(7,x-8,h-48,3,5)
    elif k==3:
        t=q.randint(29,42)
        cliff(g,x,h,92,t,q,True)
        for j in range(9):
            a=x-33+8*j;z=q.randint(12,t)
            g.r(1,a,h-z,7,z);g.r(g.near,a,h-z,4,z);g.r(11 if g.night else 14,a,h-z,7,2)
        falls(g,x,h-t+5,h,6)
    elif k==4:
        cliff(g,x+20,h,44,32,q,True);cliff(g,x-83,h,39,21,q,True)
        stone_bridge(g,x-86,h-19,107,20,4)
        g.r(0,x-70,h-25,59,6);g.r(5,x-70,h-24,59,2)
        for j in range(9):g.r(7,x-68+6*j,h-23,4,2)
    elif k==5:
        cliff(g,x+8,h,60,13,q);boat(g,x-30,h,52,4,1)
        g.l(4,3,x-19,h-12,x+8,h-33);g.r(1,x+1,h-34,8,7)
    else:
        cliff(g,x,h,80,22,q)
        g.r(g.sh,x-24,h-36,52,21)
        for a in (x-22,x+19):
            g.r(1,a-6,h-46,14,33)
            for j in range(3):g.r(1,a-7+j*6,h-50,5,6)
            g.r(7,a-2,h-39,3,7)
        g.p(0,x-6,h-15,x-6,h-28,x,h-33,x+5,h-28,x+5,h-15)
        g.l(5,1,x-23,h-54,x-23,h-62,x-14,h-60,x-22,h-58)
    g.water(strength=1.22)
    for j in range(59):
        v=q.randint(h+3,min(123,h+39));u=q.randint(-5,192)
        g.r(q.choice([9,10,11] if g.day else [1,g.near,g.shine]),u,v,q.randint(2,11))
    for side in (1,-1):
        a=0 if side>0 else 191
        for j in range(4):
            u=a+side*q.randint(-1,28);v=h+q.randint(6,26)
            g.rock(u,v,q.randint(13,28),q.randint(7,16),[0,g.sh,g.near])
            g.r(g.shine,u-7,v,14)
    g.gulls(6)
def harbor(g):
    q=g.rng('harbor');h=g.h;k=g.idx;x=q.randint(133,163)
    g.ridge(h+4,8,g.near,34)
    if k in (0,3,6):
        for u in range(123,198,14):cottage(g,u,h,15,q.randint(7,14),u%3)
    if k==1 or k==3:
        cliff(g,x,h,72,13,q,True);tower(g,x,h-13,29,k==3)
        if k==1:
            trestle(g,49,h-7,x,8);g.r(7,53,h-11,2,4)
    elif k==2:
        for u in [124,163]:
            g.r(0,u,h-36,5,36);g.r(6,u,h-35,2,34)
            g.l(0,3,u-17,h-35,u+26,h-35);g.l(6,1,u-14,h-35,u+23,h-35)
            g.l(1,1,u-16,h-36,u,h-47,u+26,h-36,u+22,h-36,u+22,h-17)
            g.r(5,u+19,h-17,6,6)
        for j in range(10):g.r(q.choice([4,5,9,1]),110+11*j,h-q.randint(4,12),10,12)
    elif k==4:
        for j in range(9):
            u=8+q.randint(1,18)+21*j;a=q.randint(25,43)
            g.r(1,u,h-a,1,a);g.l(1,1,u-9,h-6,u,h-a,u+7,h-6)
            g.r(q.choice([5,6,15]),u,h-a,6,3);g.r(0,u-9,h-6,18,6)
    elif k==6:
        tower(g,x-22,h-5,22)
        for v in range(2):
            for a in range(6):cottage(g,116+a*14,h-11+10*v,13,q.randint(10,18),a+v)
    if k in (0,2,4,5):
        boat(g,x,h,49 if k==0 else 38,5 if k==5 else 4,int(k in (2,5)))
    g.water()
    if k not in (1,4):
        u=q.randint(15,43);v=h+q.randint(7,13)
        boat(g,u,v,q.randint(18,25),9)
        g.r(0,u-12,v,26)
    for j in range(3):
        u=12+j*26;g.p(6,u,h+22,u-2,h+28,u+2,h+28);g.r(8,u-2,h+25,5)
    g.gulls(5)
def paint(g):
    (coast if g.name=='sea cliffs' else harbor)(g)
