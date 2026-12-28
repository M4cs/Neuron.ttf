"""Integer 192 x 128 painting primitives, deterministic daylight/sunset geometry."""
from PIL import Image, ImageDraw
from random import Random
from math import cos,sin,pi,sqrt,exp
import numpy as np
W,H=192,128

class Art:
    def __init__(self,row):
        self.row=row
        self.j=row['layout']
        self.v=row['variant']
        self.s=row['tone']
        self.seed=row['seed']
        self.canvas=Image.new('L',(W,H),0)
        self.draw=ImageDraw.Draw(self.canvas)
        self.pix=self.canvas.load()
        self.horizon=None
        self.stage(0)
    def stage(self,n):
        rng=Random((self.seed<<16)^n)
        self.i=rng.randint
        self.f=rng.uniform
        self.pick=rng.choice
        self.rng=rng
    def c(self,day,dusk):return dusk if self.s else day
    def d(self,c,x,y):
        x,y=round(x),round(y)
        if 0<=x<W and 0<=y<H:self.pix[x,y]=c
    def r(self,c,x,y,w,h=1):
        x,y,w,h=map(round,(x,y,w,h))
        if w>0 and h>0:self.draw.rectangle((x,y,x+w-1,y+h-1),fill=c)
    def e(self,c,x,y,rx,ry=None):
        if ry is None:ry=rx
        self.draw.ellipse((round(x-rx),round(y-ry),round(x+rx),round(y+ry)),fill=c)
    def l(self,c,w,*p):
        self.draw.line([round(v) for v in p],fill=c,width=w)
    def p(self,c,*p):
        self.draw.polygon([round(v) for v in p],fill=c)
    def curve(self,c,pts,w=1):
        self.draw.line([(round(x),round(y)) for x,y in pts],fill=c,width=w)
    def fill(self,c,top,bottom=128):
        self.draw.polygon([(0,bottom)]+[(x,round(y)) for x,y in enumerate(top)]+[(191,bottom)],fill=c)
    def air(self,high=(10,11,12,8),low=(1,2,5,6),end=63):
        # Narrow horizontal transition bands, not a uniform point-noise overlay.
        colors=self.c(high,low)
        self.r(colors[0],0,0,W,H)
        for t,k in enumerate(colors[1:],1):
            y=round(t*end/len(colors))
            self.r(k,0,y,W,H)
            for _ in range(30):
                x=self.i(-14,190)
                h=self.i(-3,2)
                self.r(k if h<0 else colors[t-1],x,y+h,self.i(3,15))
    def sun(self,x,y,r):
        self.sunX=x
        self.sunY=y
        self.e(self.c(12,6),x,y,r+3)
        self.e(self.c(8,7),x,y,r)
        self.e(8,x,y-1,r-1)
    def cloud(self,x,y,w,h,lit=8,base=12):
        # Low asymmetric banks, scalloped lit upper edge, narrow flat base.
        self.e(base,x,y,w,h*.35)
        self.r(base,x-w-3,y,w*2+6,2)
        for a,b in ((-.55,.45),(-.24,1),(.14,.7),(.45,.5),(.7,.27)):
            u=x+w*a
            rr=max(2,h*b*self.f(.8,1.2))
            self.e(base,u,y-rr*.4,rr*1.4,rr*.75)
            self.e(lit,u,y-rr*.65,rr*1.2,rr*.68)
        self.r(lit,x-w-2,y-1,w*2+2)
        self.r(base,x+w*.3,y+4,w*.7)
        self.r(base,x-w-8,y+2,5)
    def clouds(self,n=6,high=3,low=37,colors=None):
        lit,base=colors or self.c((8,12),(7,15))
        for k in range(n):
            x=(k*87+self.i(-16,16))%212-10
            y=self.i(high,low)
            w=self.i(12,30);h=self.i(4,10)
            if abs(x-self.sunX)<22 and abs(y-self.sunY)<11:y+=13
            self.cloud(x,y,w,h,lit,base)
    def birds(self,x,y,num=3,shade=9):
        for k in range(num):
            u=x+k*8;v=y+self.i(-3,3)-k
            a=3 if k==0 else 2
            self.l(shade,1,u-a,v-1,u-1,v,u,v+1,u+2,v-1)
    def rolling(self,y,amp,steps=4,noise=0):
        pts=[self.f(-amp,amp) for _ in range(steps+1)]
        out=[]
        for x in range(W):
            q=x*steps/W;t=int(q);f=(1-cos((q-t)*pi))/2
            out.append(round(y+pts[t]*(1-f)+pts[t+1]*f+self.f(-noise,noise)))
        return out
    def streaks(self,c,y1,y2,n,w=6,skip=True):
        for _ in range(n):
            x=self.i(-4,191);y=self.i(y1,y2)
            if skip and 48<=x<139 and 94<=y<=110:continue
            self.r(c,x,y,self.i(1,w))
    def blade(self,x,y,dx,dy,c,width=3):
        self.p(c,x,y,x+dx*.2-width*.45,y+dy*.55,x+dx,y+dy,x+dx*.45+width*.55,y+dy*.52,x+2,y)
    def tuft(self,x,y,h,colors=(1,13,14),count=7):
        for _ in range(count):
            dx=h*self.f(-1,1)
            self.blade(x+self.i(-2,2),y,dx,-self.f(.4,1)*h,self.pick(colors),max(2,round(h*.28)))
    def stone(self,x,y,w,h,colors=(1,4,6)):
        a,b,c=colors
        self.p(a,x-w,y-1,x-w*.45,y-h,x+w*.6,y-h*.7,x+w,y,x+w*.3,y+2,x-w*.6,y+1)
        self.p(b,x-w+1,y-1,x-w*.4,y-h,x+w*.5,y-h*.75,x+w*.25,y-1,x-w*.3,y)
        self.l(c,1,x-w*.7,y-h*.5,x-w*.4,y-h,x+w*.4,y-h*.75)
    def shadow(self,x,y,w,k):
        self.e(k,x+(6 if x>self.sunX else -6),y,w,max(1,int(w*.16)))
    def pad(self):
        self.ground=self.result()[102:107,64:129].copy()
    def result(self):
        return np.asarray(self.canvas,dtype='u1')
