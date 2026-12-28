"""Seven urban silhouettes and seven canal landscapes."""
import math
from .coast import cottage,stone_bridge,boat
def block(g,x,y,w,h,q,c=None,lit=None):
    back=c if c is not None else q.choice([0,1,9,1])
    lit=q.choice([11,6,7,15,3]) if lit is None else lit
    g.r(back,x,y-h,w,h);g.r(0,x+w*.7,y-h,w*.3,h)
    g.r(back,x+2,y-h-2,w*.48,3)
    if q.random()<.36:g.r(1,x+3,y-h-7,1,6);g.d(5,x+3,y-h-8)
    striped=q.random()<.26
    for v in range(y-h+3,y-1,4):
        if striped and q.random()<.55:g.r(lit,x+1,v,w-3)
        else:
            for u in range(x+1,x+w-2,3):
                if q.random()<.43:g.r(lit,u,v,2)
    if q.random()<.18:g.r(lit,x+1,y-h,1,h*.79)
def needle(g,x,y,h):
    def Y(a):return y-h+h*a/74
    for side in (-1,1):
        pts=[n for a,b in [(2,23),(3,38),(5,49),(8,59),(11,66),(17,74)] for n in (x+side*a,Y(b))]
        g.l(0,4,*pts);g.l(5,3,*pts);g.l(7,1,*pts)
        g.l(6,2,x+side*11,y,x+side*7,Y(62),x+side*6,Y(59))
        g.l(5,2,x+side*2,Y(28),x-side*2,Y(35),x+side*3,Y(43))
        g.l(6,1,x+side*4,Y(48),x-side*5,Y(54),x+side*8,Y(60),x-side*10,Y(66))
    g.r(5,x-1,y-h+2,3,h*.32)
    for v in (3,9,15,21):g.r(8,x-1,Y(v),3,h*.043)
    for v,w in [(24,4),(42,8)]:
        g.p(5,x-w,Y(v),x+w,Y(v),x+w-1,Y(v+5),x-w+1,Y(v+5))
        g.r(0,x-w-1,Y(v),2*w+3,3);g.r(7,x-w,Y(v)+1,2*w+1);g.r(8,x-w+1,Y(v),2*w-1)
        for j in range(-w+1,w,3):g.d(5,x+j,Y(v)+2)
    g.p(5,x-12,Y(67),x-8,Y(60),x+8,Y(60),x+12,Y(67),x+6,Y(64),x,Y(63),x-6,Y(64))
    g.l(7,1,x-11,Y(67),x-7,Y(64),x,Y(63),x+7,Y(64),x+11,Y(67))
    g.sparkle(x,y-h,8,5,2)
def bridge(g,x,h,raised=False):
    mid=x-50
    for u in (x-100,x):
        g.r(0,u-3,h-38,7,38);g.r(5,u-2,h-38,4,38)
        for j in range(3):g.r(7,u-1,h-35+9*j,2,6)
        g.d(8,u,h-39)
    for i in range(-100,101):
        d=abs(i)/50
        v=h-14-23*(d if d<=1 else 2-d)**2
        g.d(5,mid+i,v);g.d(6,mid+i,v+1)
        if i%7==0:g.r(4,mid+i,v+1,1,h-v-9)
    g.r(0,0,h-10,192,5);g.r(7,0,h-10,192)
    for u in range(0,192,8):g.r(5,u,h-12,3)
def tower(g,x,y):
    g.r(0,x-8,y-41,16,41);g.r(4,x-7,y-41,12,40)
    g.p(1,x-10,y-40,x,y-57,x+10,y-40)
    g.r(1,x-10,y-41,20,2);g.e(7,x,y-32,5);g.e(8,x,y-32,4)
    g.l(1,1,x,y-35,x,y-32,x+3,y-32)
    for a in [-4,1]:g.r(7,x+a,y-21,2,14)
def frame(g,x,h,left):
    q=g.rng(('shop',x))
    w=22
    block(g,x,h,w,q.randint(32,46),q,0,11 if left else 15)
    u=12 if left else 170
    g.r(0,u-1,h-35,13,28);g.r(11 if left else 15,u,h-34,11,26);g.r(1,u+1,h-33,9,24)
    for j,letters in enumerate([['0001000','1111111','0111110','0101010','0111110','0101010','0111110','0011100','1101011'],['0001000','1111111','0000000','0111110','0100010','0111110','0001000','0101010','1011001']]):
        for b,word in enumerate(letters):
            for a,s in enumerate(word):
                if s=='1':g.d(12 if left else 15,u+a+2,h-31+j*11+b)
def city(g):
    q=g.rng('metro');h=g.h;k=g.idx;x=q.randint(127,157)
    for j in range(2):
        a=-4
        while a<192:
            w=q.randint(6+j*2,12+j*5)
            amp=q.randint(13,31) if j==0 else q.randint(8,26)
            if abs(a-g.sx)<16:amp-=6
            block(g,a,h,w,amp,q,g.far if j==0 else None,g.shine if j==0 else None)
            a+=w-1
    if k==0:
        needle(g,x,h,h-q.randint(4,11))
        frame(g,0,h,True);frame(g,170,h,False)
        g.l(0,1,15,h-40,26,h-42,44,h-51,57,h-66)
        g.l(0,1,12,h-36,26,h-37,45,h-45,57,h-56,62,h-68)
    elif k==1:
        for j in range(2):
            u=x-26+j*31
            block(g,u,h,21,48+j*7,q,9,11)
            g.r(0,u,h-48-j*7,4,49+j*7);g.r(12,u+4,h-47-j*7,1,46+j*7)
            g.p(1,u,h-48-j*7,u+21,h-56-j*7,u+21,h-48-j*7)
        g.r(0,x-19,h-38,38,7);g.r(11,x-18,h-36,36,2)
        for j in range(6):g.r(1,x-16+6*j,h-37,2,5)
    elif k==2:
        for j in range(12):cottage(g,j*17,h,16,q.randint(16,30),j)
        tower(g,x,h)
    elif k==3:bridge(g,x,h)
    elif k==4:
        for j in [0,1,2]:
            u=x+(j-1)*22
            a=[36,57,41][j];g.p(0,u-13,h,u-5,h-a,u,h-a-5,u+7,h-a,u+13,h)
            for v in range(4,a,7):
                g.r(10,u-6,h-v,13,2);g.r(11,u-5,h-v-2,7,1)
                g.r(13,u-6,h-v-1,5)
            g.r(1,u,h-a-9,1,9);g.d(7,u,h-a-9)
    elif k==5:
        g.p(0,x-11,h,x-4,h-51,x+4,h-51,x+12,h)
        g.r(9,x-2,h-40,4,35);g.r(0,x,h-59,1,11)
        g.e(0,x,h-43,24,7);g.e(9,x,h-45,20,5);g.r(11,x-19,h-43,39,2)
        for j in range(8):g.r(0,x-17+5*j,h-44,1,4)
    else:
        y=h-27
        for j in range(20):
            a=j*math.tau/20
            u=x+25*math.sin(a);v=y+25*math.cos(a)
            g.l(1,1,u,v,x,y)
            g.l(5,1,u,v,x+25*math.sin(a+.314),y+25*math.cos(a+.314))
            g.e(7 if j%2 else 15,u,v,2)
        g.l(0,3,x-13,h,x,y,x+13,h);g.e(7,x,y,3)
    g.r(0,0,h-3,192,5)
    if k in (0,4):
        u=q.randint(34,88)
        g.r(1,u,h-8,61,6);g.r(12,u,h-8,61);g.r(5,u,h-4,61)
        for j in range(14):g.r(7 if j%4 else 11,u+2+4*j,h-6,3)
        g.r(8,u+59,h-6,2)
    g.water()
    for j in range(34):
        u=q.randint(1,190);y=q.randint(h+1,h+12);c=q.choice([2,3,6,7,9,11,15])
        for v in range(y,h+23,q.randint(2,6)):g.r(c,u+q.randint(-2,2),v,q.randint(1,6))
def canal(g):
    q=g.rng('canal');h=g.h;k=g.idx
    g.ridge(h+5,11,g.near,27)
    for k0 in range(13):
        u=k0*17-6;z=q.randint(11,28) if k in (0,1,4) else q.randint(8,19)
        if abs(u-g.sx)<21:z-=4
        if k in (0,1,3):
            cottage(g,u,h,15,z,k0)
            if k==0:
                g.p(4,u-7,h-z,u,h-z-9,u+8,h-z)
                g.r(7,u-1,h-z-4,3,3)
                for v in range(h-z+3,h-5,5):
                    for a in [-5,1]:g.r(7 if g.night else 1,u+a,v,3,3)
        else:block(g,u,h,17,z,q,9 if k0%2 else 1)
    if k==2:
        for j in range(7):cottage(g,86+j*15,h-9,14,q.randint(10,18),j)
        stone_bridge(g,58,h-14,130,14,6)
    if k==3:
        tower(g,152,h)
        for u in (27,56):g.r(0,u,h-18,3,18);g.r(5,u-2,h-20,7,3)
        g.r(1,26,h-11,36,6);g.r(6,27,h-11,35)
    if k==4:
        frame(g,0,h,True);frame(g,170,h,False)
        for i in range(82,192):
            y=h-34+round(math.sin((i-82)*math.pi/110)*7)
            g.d(0,i,y)
            if i%9==0:g.e(5,i,y+3,2,3);g.d(8,i,y+2)
    if k==5:
        for j in range(3):block(g,119+j*21,h,20,44-j*8,q,9,12)
    if k==6:bridge(g,156,h)
    g.water()
    g.p(0,0,h+9,18,h+4,68,h+4,54,h+9,23,h+18,0,h+25)
    for j in range(4):g.r(g.shine,3+j*11,h+10-j,9)
    for u in (18,164):
        g.r(0,u,h-21,3,39);g.r(1,u-4,h-22,11,3)
        g.r(0,u-3,h-28,9,8);g.r(7,u-2,h-27,7,5);g.r(8,u,h-27,2,5)
    if k in (1,2,4):boat(g,138,h+14,29,4)
def paint(g):
    (city if g.name=='city' else canal)(g)
