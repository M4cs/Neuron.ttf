"""Ocean margin and timbered interiors."""
from math import cos,sin,pi,exp

def palm(a,x,y,h,lean):
    # Arc the trunk over the shore. Axial bark scales follow the same bend.
    base,bark,warm,edge=a.c((1,4,6,7),(0,1,4,6))
    s=1 if x<96 else -1
    def pos(t):return x+lean*t**1.72, y-h*t
    a.shadow(x,y,22,a.c(6,5))
    for j in range(10):
        u,v=pos(j/10);p,q=pos((j+1)/10)
        r=5-j//4
        a.l(base,2*r+1,u,v,p,q)
        a.l(bark,2*r-2,u,v,p,q)
        a.l(warm,2,u+s*(r-1),v,p+s*(r-1),q)
        a.l(base,1,u-r*.69,v-1,u+r*.5,v-3)
        a.d(edge,u+s*(r-1),v-2)
    u,v=pos(1)
    # Segmented leaves run on a succession of outward parabolas.
    for n,(dx,dy,arch) in enumerate([(-18,24,10),(19,23,10),(-35,13,17),(34,12,16),(-31,-6,15),(29,-8,16),(-13,-23,10),(12,-24,9)]):
        scale=h/74
        dx*=scale*a.f(.86,1.13);dy*=scale*a.f(.85,1.15);arch*=scale
        dark,mid,light=a.c((9,13,14),(1,9,13))
        def fr(t):
            return u+dx*t,v+dy*t-arch*4*t*(1-t)
        pts=[fr(t/14) for t in range(15)]
        a.curve(dark,pts,2)
        for k in range(2,14):
            t=k/14
            p,q=fr(t)
            z=round((2+sin(t*pi)*6)*scale)
            dd=1 if dx>0 else -1
            a.p(dark,p-dd*2,q-2,p+dd*3,q,p+dd*1,q+z,p-dd*2,q+3)
            a.l(mid,2,p,q-2,p+dd,q+z-2)
        a.curve(light if n>=2 else mid,pts[1:13])
    for k in range(3):
        px=u-4+k*4
        a.e(base,px,v+2+(k%2)*4,3)
        a.d(warm,px,v+1+(k%2)*4)

def beach(a):
    j=a.j
    a.air((10,11,12,8),(2,5,6,7),55)
    a.sun([122,58,95,139][j]+a.i(-15,15),a.i(19,28)+a.s*13,a.i(10,15))
    a.clouds(5,13,33,a.c((8,12),(7,15)))
    a.birds(a.i(61,105),a.i(19,42),4,a.c(9,1))
    a.stage(1)
    line=[55,51,58,55][j]+a.i(-3,2)
    a.horizon=line
    for x,w,h in [[(25,39,18),(155,23,10)],[(105,16,8),(136,27,14)],[(21,25,21),(55,9,20),(71,5,9)],[(26,53,22),(180,35,27)]][j]:
        x+=a.i(-6,6)
        shade,mid,lit=a.c((9,10,13),(1,2,4))
        a.p(mid,x-w,line,x-w*.44,line-h*.4,x-w*.24,line-h,x+w*.28,line-h*.84,x+w*.39,line-h*.5,x+w,line)
        a.p(shade,x-w,line,x-w*.45,line-h*.4,x-w*.22,line-h,x+w*.03,line-h*.6,x+w*.31,line)
        for k in range(10):
            u=x+a.f(-.4,.4)*w
            a.e(lit,u,line-h*.85+abs(u-x)*.14,a.f(1,4),a.f(1,3))
    a.stage(2)
    sea=a.c((9,10,11,12),(1,2,3,15))
    a.r(sea[0],0,line,192,128-line)
    a.r(sea[1],0,line+3,192,110-line)
    a.r(sea[2],0,line+13,192,85-line)
    a.streaks(sea[2],line+1,line+12,55,10)
    a.streaks(sea[1],line+12,line+32,55,13)
    for y in range(line,line+32):
        width=round(3+(y-line)*.55)
        u=a.sunX+a.i(-width,width)
        a.r(a.c(8,7),u-width*.4,y,a.i(2,width+3))
    # Waves roll diagonally across the cove in three different planes.
    phase=a.f(0,5)
    for n in range(3):
        coast=[round(line+8+n*10+4*sin(x/35+phase)+sin(x/8+2*n)+x*.01) for x in range(192)]
        if n==2:
            a.fill(a.c(7,6),coast)
            a.curve(a.c(6,5),enumerate(yy+4 for yy in coast),4)
        for x,y in enumerate(coast):
            if n<2 and sin(x/14+phase+n)<-.24:continue
            a.r(sea[1],x,y-2,1,3)
            a.r(sea[3],x,y-1,1,a.i(2,4))
            if a.i(1,10)>1:a.r(8,x,y,1,1+(n==2))
            if a.i(0,6)==1:a.r(a.c(12,15),x,y+a.i(-4,-1),3)
    a.stage(3)
    a.streaks(a.c(8,7),98,127,31,9)
    a.streaks(a.c(6,5),106,127,34,9)
    a.pad()
    palms=[[(11,95,72,21),(179,105,60,-21)],[(11,99,55,-6),(174,96,71,-23),(190,96,50,-12)],[(10,102,61,22),(171,99,82,-31)],[(11,94,73,30),(20,99,63,-10),(186,102,61,1)]][j]
    for x,y,h,lean in palms:
        palm(a,x+a.i(-5,5),y+a.i(-4,5),h+a.i(-4,6),lean+a.i(-6,5))
    a.stage(4)
    for u in (4,21,34,159,175,190):
        v=a.i(115,130)
        a.stone(u,v,a.i(7,16),a.i(5,10),a.c((9,10,11),(1,4,5)))
        a.tuft(u,v+3,a.i(15,25),a.c((9,13,14),(1,9,13)),10)
    for k in range(7):
        x=a.i(44,145);y=a.i(113,126)
        a.e(a.c(6,5),x,y+1,3,1)
        a.e(a.pick((8,15)),x,y,2,1)
        a.d(a.c(5,4),x,y)

def bookcase(a,x,y,w,n,mode):
    dark,wood,amber,lit=a.c((0,4,6,7),(0,1,4,6))
    a.r(dark,x-3,y-n*16-4,w+6,n*16+6)
    a.r(wood,x-2,y-n*16-2,w+4,n*16+3)
    for i in range(n):
        v=y-i*16
        a.r(1,x,v-15,w,13)
        a.r(amber,x-1,v-2,w+2,2)
        a.r(lit,x-1,v-2,w+2)
        u=x+2
        while u<x+w-5:
            t=a.i(2,4);h=a.i(6,11)
            c=a.pick((2,4,5,9,13,6))
            if mode=='books' or a.i(0,1):
                a.r(c,u,v-2-h,t,h)
                a.r(a.c(7,6),u,v-h,t)
                a.r(0,u+t-1,v-h-2,1,h)
            else:
                a.r(a.pick((10,5,13)),u,v-8,t+1,6)
                a.r(7,u+1,v-9,t-1,2)
                a.r(8,u+1,v-7,1,3)
                a.r(4,u,v-10,t+1)
            u+=t+a.i(1,2)

def window(a,x,y,w,h,arch=False):
    cx=x+w//2
    dark,wood,glow=a.c((1,4,7),(0,1,6))
    a.r(dark,x-4,y-4,w+8,h+8)
    a.r(wood,x-2,y-2,w+4,h+4)
    a.r(a.c(11,6),x,y,w,h)
    if arch:
        for r,c in [(w//2+4,dark),(w//2+2,wood),(w//2,a.c(11,6))]:
            ry=round(r*.52)
            a.draw.pieslice((cx-r,y-ry,cx+r-1,y+ry),start=180,end=360,fill=c)
    a.r(a.c(12,7),x,y+h*.29,w,h*.62)
    a.e(8,cx+w*.2,y+h*.37,6)
    a.r(8,x+3,y+h*.26,w*.36,2)
    a.r(8,x+8,y+h*.26-2,w*.18,3)
    for k in range(w):
        v=round(y+h*(.68+sin(k/8)*.08))
        a.r(a.c(10,5),x+k,v,1,y+h-v)
        z=round(y+h*(.86+.07*sin(k/7+2)))
        a.r(a.c(13,4),x+k,z,1,y+h-z)
    for u in ([cx] if w<46 else [cx-w//6,cx+w//6]):
        a.r(wood,u-1,y-(round(w*.22) if arch else 0),3,h+(round(w*.22) if arch else 0))
        a.r(glow,u+1,y,1,h)
    a.r(wood,x,y+h*.48,w,3)
    a.r(glow,x,y+h*.48,w)
    if arch:a.r(wood,x,y-1,w,2)
    a.r(dark,x-7,y+h+2,w+14,6)
    a.r(a.c(6,4),x-6,y+h+2,w+12,4)
    a.r(glow,x-6,y+h+1,w+12,2)

def plant(a,x,y,r=8):
    a.p(4,x-r,y-r,x+r,y-r,x+r*.67,y,x-r*.69,y)
    a.p(5,x-r+1,y-r,x+r*.5,y-r,x+r*.25,y-1,x-r*.57,y-1)
    a.r(6,x-r-1,y-r-2,r*2+2,3)
    a.r(7,x-r,y-r-2,r+2)
    for k in range(9):
        dx=a.f(-1.5,1.5)*r;dy=-a.f(.68,2.3)*r
        a.blade(x,y-r-2,dx,dy,a.pick((9,13,14)),round(r*.6))
        if k%4==0:a.e(a.pick((7,15)),x+dx,y-r-2+dy,1.4)

def lamp(a,x,y):
    a.r(0,x,0,1,y-5)
    a.e(4,x,y,10,5)
    a.e(7,x,y+1,7,4)
    a.e(8,x,y+2,4,4)
    a.p(0,x-12,y,x-3,y-8,x+3,y-8,x+11,y)
    a.p(4,x-10,y-1,x-3,y-7,x+1,y-7,x+3,y-1)
    a.r(6,x-11,y,22)
    a.d(7,x-3,y-5)

def workshop(a):
    j=a.j
    dark,base,warm,shade,glow=a.c((0,4,6,5,7),(0,1,5,4,6))
    hx=[87,82,90,85][j]
    a.horizon=hx
    a.r(base,0,0,192,128)
    for x in range(0,192,14):
        a.r(a.c(1,0),x,0,2,hx)
        a.r(shade,x+2,0,1,hx)
        for _ in range(6):
            a.r(shade,x+a.i(3,11),a.i(0,75),1,a.i(2,13))
    a.r(dark,0,0,192,10)
    a.r(a.c(4,1),0,0,192,7)
    a.r(shade,0,6,192)
    for x in (9,177):
        a.r(0,x,5,8,hx)
        a.r(base,x+1,6,4,hx)
        a.l(0,6,x+3,28,x+(23 if x<96 else -19),6)
    a.r(dark,0,hx-4,192,6)
    a.r(shade,0,hx-4,192)
    a.r(base,0,hx+1,192,127-hx)
    # Floorboards share one vanishing point. Window light crosses center stage.
    center=[90,97,87,101][j]+a.i(-4,4)
    a.sunX=center
    a.p(shade,center-31,hx+3,center+30,hx+3,center+72,128,center-57,128)
    a.p(warm,center-22,hx+6,center+23,hx+6,center+52,128,center-40,128)
    for x in range(-100,300,37):
        u=round(center+(x-center)*.47)
        a.l(base,1,u,hx+2,x,127)
        a.l(a.c(1,0),1,u+1,hx+2,x+1,127)
    for yy in [hx+7,hx+15,hx+26,hx+41]:
        a.r(base,0,yy,192)
        a.r(glow,center-25,yy+1,49)
    a.stage(17)
    for _ in range(40):
        u=a.i(0,191);v=a.i(hx+3,126)
        if 53<u<138 and 97<v<110:continue
        k=a.pix[u,v]
        if k==base:a.r(shade,u,v,a.i(1,5))
        elif k==warm:a.r(glow,u,v,a.i(1,4))
    a.pad()
    a.stage(1)
    if j==0:
        window(a,center-30,18,60,45)
        bookcase(a,5,77,35,4,'jars')
    elif j==1:
        window(a,center-42,22,34,37)
        window(a,center+6,22,34,37)
        bookcase(a,8,75,33,3,'jars')
    elif j==2:
        window(a,center-27,31,54,39,True)
        for x in (24,157):
            a.e(0,x,33,17);a.e(6,x,33,15);a.e(1,x,33,13);a.e(7,x,33,11)
            for n in range(12):
                t=n*pi/6;a.d(1,x+9*cos(t),33+9*sin(t))
            a.l(1,2,x-5,29,x,33,x+3,25);a.e(4,x,33,1)
    else:
        window(a,center-25,23,50,40,True)
        bookcase(a,6,79,43,4,'books')
        bookcase(a,153,85,32,4,'books')
    a.stage(2)
    lamp(a,a.i(39,53),a.i(18,25))
    if j in (0,1):
        a.r(0,142,23,45,38)
        a.r(4,144,25,41,34)
        for u in (150,162,175):
            a.r(1,u-1,31,4,21)
            a.r(6,u,31,2,19)
            if u==150:
                a.r(9,u-6,31,13,5);a.r(12,u-5,31,11)
            elif u==162:
                a.e(0,u,36,5,7);a.e(6,u,36,2,4)
            else:
                for z in (-4,0,4):a.r(0,u+z,28,2,10)
                a.r(10,u-4,36,10,4)
    # Side workbenches, cabinet doors, paneling and shallow drawers.
    for x in (-6,145):
        h=a.i(18,26);y=hx-h+7
        a.r(0,x,y,52,h)
        a.r(base,x+3,y+6,46,h-8)
        for u in (x+4,x+26):
            a.r(shade,u,y+6,20,h-9)
            a.r(base,u+2,y+8,16,h-13)
            a.r(7,u+8,y+9,5,2)
        a.r(0,x-2,y-2,56,7)
        a.r(a.c(6,4),x-2,y-2,56,4)
        a.r(glow,x-2,y-2,56)
        if x>90 or j==1:plant(a,x+21,y-3,9 if j==1 else 6)
        else:
            a.r(8,x+18,y-10,10,7)
            a.e(8,x+27,y-7,4,3);a.e(base,x+28,y-7,2,1)
            a.r(4,x+18,y-10,9)
    if j in (0,2):plant(a,center-19,65+(j==2)*6,5)
    for x in (3,166):
        y=a.i(107,118)
        a.e(0,x+13,y,23,3)
        a.r(0,x-1,y-21,28,22);a.r(base,x,y-20,26,20)
        a.r(shade,x+2,y-18,22,15)
        a.l(base,3,x+2,y-3,x+24,y-18)
        a.r(warm,x,y-21,26,2)
        if j==1:plant(a,x+12,y-22,6)
    a.stage(3)
    for _ in range(22):
        x=a.i(45,147);y=a.i(11,80)
        if abs(x-center)>31:a.d(a.c(7,6),x,y)
