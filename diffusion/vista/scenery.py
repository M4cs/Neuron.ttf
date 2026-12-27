"""Original synthetic scene generator. Produces grids of semantic labels for training.
Models are fitted to arrays in memory. No reference media or asset files.
"""
import numpy as np
W,H=192,108
TW,TH=12,18
subjects=['mountains','city','castle','islands','dunes']
X=np.arange(W);Y=np.arange(H)[:,None]

def landscape(scene,seed):
    r=np.random.default_rng(seed)
    rn=lambda a,b:int(r.integers(a,b+1))
    a=np.zeros((H,W),np.uint8)
    def box(x,y,w,h,c):
        if x<W and y<H and w>0 and h>0 and x+w>0 and y+h>0:
            a[max(0,y):min(H,y+h),max(0,x):min(W,x+w)]=c
    def segment(x1,y1,x2,y2,c):
        n=1+max(abs(x1-x2),abs(y1-y2))
        xs=np.rint(np.linspace(x1,x2,n)).astype(int)
        ys=np.rint(np.linspace(y1,y2,n)).astype(int)
        ok=(xs>=0)&(ys>=0)&(xs<W)&(ys<H)
        a[ys[ok],xs[ok]]=c
    def pine(x,b,h,c,lit=0):
        if h<2:return
        lo=max(0,b-h);hi=min(H,b+1)
        y=np.arange(lo,hi)-b+h
        w=(y*.23*(.6+(y%max(1,h//5))/max(1,h//5))).astype(int)
        for j,width in enumerate(w):
            ax=max(0,x-width);bx=min(W,x+width+1)
            if bx>ax:
                a[lo+j,ax:bx]=c
                if lit and width>=1 and j%3:a[lo+j,bx-1 if x<96 else ax]=lit
        box(x,b,1,3,c)
    def profile(xs,ys,band=2,wave=1):
        v=np.interp(X,xs,ys)
        for period,amt in [(11,band),(5,band*.5),(1,wave)]:
            key=np.arange(0,W+period,period)
            v+=np.interp(X,key,r.uniform(-amt,amt,len(key)))
        return v.round().astype(int)
    def mountain(z,base,side,cap=0):
        # Irregular lit facets follow ridges down the sun-facing slope.
        slopes=(np.roll(z,-3)-np.roll(z,3))*np.where(X<101,1,-1)
        y0=Y-z
        a[y0>=0]=base
        lit=(y0>=0)&(y0<np.clip(slopes*1.7+3,0,22))&((y0+X*3)%19>y0*.5)
        a[lit]=side
        if cap:
            snow=(y0>=0)&(y0<np.clip((44-z)*.5+slopes*.38+r.uniform(-1,1,W),0,12))
            a[snow]=cap
    def glowclouds():
        for k in range(rn(7,18)):
            x=rn(-14,176);y=rn(5,45);w=rn(10,38)
            col=rn(1,2)
            for j in range(rn(3,8)):
                w1=rn(4,w)
                x1=x+rn(0,w-w1)
                y1=y+rn(-2,1)
                box(x1,y1,w1,1,col)
            box(x,y+2,w,1,3)
    def tower(x,y,w,base,roof=True):
        left=x-w//2
        box(left,y,w,base-y,8)
        box(left,y,w//2,base-y,9)
        box(left+w-1,y,1,base-y,7)
        box(left+1,y+1,1,base-y,5)
        if roof:
            h=w+rn(2,6)
            for i in range(h):
                rad=((i+1)*(w+3))//(2*h)
                box(x-rad,y-h+i,2*rad+1,1,8)
                if rad:box(x+rad,y-h+i,1,1,10)
            box(x,y-h-5,1,7,9)
            if rn(0,1):box(x+1,y-h-5,4,2,10)
        else:
            for i in range(left,left+w,3):box(i,y-2,2,2,8)
        for ty in range(y+3,base-2,6):
            for i in range(left+2,left+w-1,3):
                box(i,ty,1,2,rn(0,3) and 10 or 5)
    glowclouds()
    far=profile([0,19,35,58,93,111,134,146,172,191],[36,42,39,47,59,49,50,40,36,40],4)
    mountain(far,4,5)
    if scene=='mountains':
        z=profile([0,17,30,44,62,76,92,115,130,148,161,177,191],
                 [40,32,16,34,43,41,61,55,43,24,35,41,30],4,1)
        mountain(z,5,7,6)
        z=profile([0,26,53,85,107,140,170,191],[43,52,61,64,62,57,45,46],3,1)
        a[Y>=z]=7
        for x in range(0,W,2):pine(x,int(z[x])+3,rn(2,7),7)
        z=profile([0,40,62,106,135,163,191],[55,61,68,70,68,63,56],2,0)
        a[Y>=z]=8
        for x in range(0,W,2):pine(x,int(z[x])+2,rn(1,6),8)
    elif scene=='city':
        for step in (0,1):
            for x in range(0,W,6):
                y=rn(42,61) if step==0 else rn(53,68)
                box(x,y,rn(5,12),78-y,4+step)
        for x in range(0,W,12):
            y=int(np.interp(x,[0,28,55,83,106,138,160,191],[47,28,38,54,57,36,21,37]))+rn(-6,7)
            width=rn(6,12);j=x+rn(0,3)
            box(j,y,width,80-y,8)
            box(j,y,max(2,width//3),80-y,7)
            box(j+width-1,y+1,1,75-y,5)
            box(j+1,y-3,width-2,rn(3,6),8)
            if rn(0,2):box(j+2,y-rn(5,12),1,12,8)
            if rn(0,1):box(j+1,y+1,width-2,1,10)
            for yy in range(y+4,69,3):
                for xx in range(j+1,j+width-1,2):
                    if rn(0,2)>0:box(xx,yy,1,rn(1,2),rn(0,3) and 10 or 6)
        for j in range(0,W,5):
            y=rn(60,71)
            box(j,y,6,74-y,9)
            for v in range(3):box(j+rn(0,4),rn(y,72),1,1,10)
    elif scene=='castle':
        # Towers, arched bridge, and a crag with a path down to the shore.
        mountain(profile([0,38,77,106,140,180,191],[47,56,52,59,52,45,44],3),5,4)
        ground=profile([0,25,42,61,85,100,136,191],[62,57,43,41,50,72,78,56],2)
        a[Y>=ground]=7
        for j,base in enumerate([37,25,32,44]):
            tower(30+j*12+6,rn(base-2,base+3),9,60)
        for j in range(20,90,4):
            box(j,44,2,8,8)
        box(17,47,73,10,8)
        for j in range(20,89,4):box(j,50,1,rn(2,4),10)
        for j in range(90,175,12):
            box(j,56,12,3,8)
            box(j,58,3,15,8)
            box(j+3,58,2,4,8)
            box(j+9,58,3,4,8)
            box(j+2,56,9,1,10)
        tower(88,rn(38,46),8,66)
        tower(162,rn(41,46),8,64)
        c=profile([0,45,84,96,140,172,191],[55,58,60,73,75,54,51],3)
        a[Y>=c]=8
        for j in range(0,192,3):
            if j<28 or j>163:pine(j,int(c[j])+2,rn(3,11),8)
    elif scene=='islands':
        for i,x in enumerate(range(0,192,24)):
            y=[28,14,33,21,32,17,28,35][i]+rn(-3,4)
            for t in range(y,73):
                rad=int((5+(t-y)*.33)*min(1,(t-y)*.45))+rn(-1,2)
                j=x+8+int(3*np.sin(t*.21+x))
                box(j-rad,t,rad*2+2,1,5)
                box(j-rad,t,rad//2,1,7)
        for x,y in [(20,40),(63,52),(122,54),(161,38)]:
            h=rn(3,8)
            for t in range(y+h,80):
                rad=min(int((t-y-h)*.65+7),26)+rn(-2,2)
                box(x-rad,t,2*rad,1,8);box(x-rad+2,t,3,1,7)
            for i in range(3):pine(x+rn(-6,6),y+h,rn(5,15),8)
            box(x+3,y+h+4,2,70-y-h,6);box(x+4,y+h+8,1,68-y-h,3)
    elif scene=='dunes':
        z=profile([0,28,56,72,113,143,182,191],[32,52,43,54,61,42,51,48],1.2,0)
        a[Y>=z]=5
        for k,x in enumerate([17,49,72,136,149,173]):
            y=[32,20,43,33,27,40][k]+rn(-3,3)
            for t in range(y,75):
                width=rn(5,7)+int(max(0,t-y-16)*.8)
                box(x-width,t,width*2,1,7)
                box(x-4,t,3,1,5)
                box(x+width-2,t,2,1,10)
        a[Y>=np.rint(64+7*np.sin(X/18+rn(3,7)*.1))]=5
        a[Y>=np.rint(72+5*np.sin(X/31+rn(1,3)*.2))]=8
    if scene!='dunes':
        # Water inherits a reflection, with broken horizontal highlights.
        rev=a[37:73][::-1].copy()
        a[72:]=11
        shade=np.isin(rev,[7,8,9])
        a[72:][shade]=12
        a[72:][rev==10]=13
        for _ in range(165):
            x=rn(0,191);y=rn(72,107)
            box(x,y,rn(1,7),1,12 if rn(0,4) else 14)
        for k in range(32):
            y=rn(73,106)
            x=106+rn(-8,8)
            w=rn(1,12)
            box(x-w,y,2*w,1,13)
    else:
        a[Y>=np.rint(74+9*np.sin(X/39+.9))]=14
        a[Y>=np.rint(85+12*np.cos(X/34+.5))]=7
    edge=profile([0,21,32,59,88,128,156,172,191],
           [78,86,94,108,119,112,96,88,79],2.0,.3)
    a[Y>=edge]=9
    if scene=='dunes':
        for x in [12,36,166,185]:
            y=int(edge[x])+1
            box(x,y-rn(19,33),3,36,9)
            for sign in [-1,1]:
                h=rn(8,14)
                box(x+5*sign,y-h-8,3,9,9)
                box(min(x+5*sign,x),y-h,7,3,9)
    elif scene=='city':
        for x in range(0,192,12):
            if 49<x<140:continue
            y=int(edge[x])+rn(-7,2)
            box(x,y,12,110-y,9);box(x+1,y,10,1,10)
            for k in range(6):box(x+rn(0,9),y+rn(4,19),2,1,10)
    else:
        for x in range(0,192,4):
            if x>52 and x<140:continue
            pine(x+1,int(edge[x])+3,rn(8,23) if x<32 or x>160 else rn(3,10),9,8)
    return a
