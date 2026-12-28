"""Integer geometry on fresh index planes. No source artwork is loaded."""
import math,random
from PIL import Image,ImageDraw
import numpy as np
STYLES={
# sky stops, distant ridge, near ridge, shadow, water reflection, bright contact edgelight
 'daylight':([9,10,11,12,8],10,9,1,[1,9,9,10,4,5,6,7,12,9,10,11,11,9,13,3],12),
 'sunset':([1,2,3,15,6,7],2,4,1,[0,1,2,2,4,4,5,6,7,9,9,10,11,1,4,5],7),
 'moonlight':([0,0,1,1,9,2],2,9,0,[0,0,1,2,1,4,5,6,11,1,9,10,11,1,9,2],11),
 'dawn':([1,9,10,11,15,7],2,9,1,[0,1,1,2,1,4,6,7,7,9,10,10,11,1,9,3],7)}
def clamp(v,lo,hi):return max(lo,min(hi,v))
def pt(x):return int(x+.5) if x>=0 else int(x-.5)
class Stage:
    def __init__(self,row,seed,design,idx):
        self.name=row['setting'];self.seed=seed;self.design=design;self.idx=idx
        self.action=row.get('action','riding');self.cam=row.get('view','profile')
        self.light=row.get('light','sunset');self.night=self.light=='moonlight';self.day=self.light=='daylight'
        self.sky,self.far,self.near,self.sh,self.lut,self.shine=STYLES[self.light]
        self.image=Image.new('L',(192,128),self.sky[0]);self.g=ImageDraw.Draw(self.image)
        self.cx=clamp(pt(2*row.get('cx',53)),40,159)
        seated=self.action in ('reading','fishing')
        self.floor=clamp(pt(2*row.get('floor',44 if seated else 59)),75,123)
        self.h=clamp(pt(2*row.get('horizon',34)),50,min(86,self.floor-7))
        self.sx=clamp(pt(2*row.get('sunX',18)),7,184)
        self.sy=clamp(pt(2*row.get('sunY',14)),8,self.h-8)
        self.rad=clamp(pt(2*row.get('radius',6)),5,19)
        self.high=self.cam=='high side'
        self.low=self.cam=='low side'
        self.bank=-1 if self.sx>96 else 1
        self.weather=self.rng('air').choice(['clear','clear','cirrus','mist','wind','clear','overcast'])
        self.skyline()
    def rng(self,key):return random.Random(f'Varworld-1/{self.name}/{self.design}/{self.seed}/{key}')
    def pixels(self):return np.asarray(self.image,dtype=np.uint8).copy()
    def d(self,c,x,y):self.g.point((pt(x),pt(y)),c)
    def r(self,c,x,y,w,h=1):
        if w<=0 or h<=0:return
        x=pt(x);y=pt(y)
        self.g.rectangle((x,y,x+max(1,pt(w))-1,y+max(1,pt(h))-1),c)
    def p(self,c,*points):self.g.polygon([pt(v) for v in points],c)
    def l(self,c,w,*points):self.g.line([pt(v) for v in points],c,max(1,pt(w)))
    def e(self,c,x,y,a,b=None):
        if b is None:b=a
        self.g.ellipse((pt(x-a),pt(y-b),pt(x+a),pt(y+b)),c)
    def sparkle(self,x,y,c=8,b=12,a=2):
        self.r(b,x-a,y,2*a+1);self.r(b,x,y-a,1,2*a+1);self.d(c,x,y)
    def cloud(self,x,y,w,h,rng,light=None):
        t=light or ([1,2,3] if self.night else [10,12,8] if self.day else [2,15,7] if self.light=='sunset' else [2,3,15])
        dark,mid,bright=t
        lobes=[]
        for j in range(8):
            q=(j+.5)/8
            b=h*math.sin(q*math.pi)*rng.uniform(.62,1.18)
            lobes.append((x+w*(q-.5),y-b*.5,w*rng.uniform(.09,.16),b*.69))
        for a,b,c,d in lobes:self.e(bright,a,b-1,c,d)
        for a,b,c,d in lobes:self.e(mid,a+1,b+1,c,d)
        for a,b,c,d in lobes:
            if d>2:self.e(dark,a+3,b+2,c*.83,d*.64)
        self.r(dark,x-w*.55,y+2,w*1.1);self.r(mid,x-w*.48,y+3,w*.86)
        self.r(bright,x-w*.36,y+5,w*.28)
    def skyline(self):
        q=self.rng('sky')
        x,y,a=self.sx,self.sy,self.rad
        n=len(self.sky)
        for j,c in enumerate(self.sky):
            v=pt(self.h*j/n)+q.randint(-3,3) if j else 0
            self.r(c,0,v,192,128-v)
            if j>0:
                for k in range(4):self.r(c,q.randint(-8,188),v-q.randint(1,2),q.randint(2,16))
        if self.night:
            for j in range(q.randint(54,102)):
                u=q.randint(1,190);v=q.randint(1,self.h-19)
                if j%18==0:self.sparkle(u,v,8,11,1)
                else:self.d(q.choice([1,2,3,10,12]),u,v)
            self.e(2,x,y,a+2);self.e(12,x,y,a);self.e(8,x-1,y-1,a-2)
            if q.random()<.38:self.e(1,x+4,y-3,a-1)
            else:
                for k in range(3):self.e(12,x+q.randint(-4,3),y+q.randint(-2,4),q.randint(0,1))
        else:
            self.e(7,x,y,a+2);self.e(8,x,y,a)
            if not self.day:
                self.r(7,x-a+1,y+a*.35,2*a)
                self.r(6 if self.light=='sunset' else 15,x-a+3,y+a*.73,2*a-4)
        count={'clear':2,'cirrus':5,'mist':3,'wind':3,'overcast':7}[self.weather]
        for j in range(count):
            w=q.randint(24,66);u=q.randint(-8,200);v=q.randint(4,self.h-15)
            if abs(x-u)<w*.45 and abs(v-y)<a+2:continue
            self.cloud(u,v,w,q.randint(4,13 if self.weather in ('wind','overcast') else 8),q)
        for j in range(17 if self.weather!='wind' else 42):
            u=q.randint(-16,184);v=q.randint(5,self.h-10)
            if abs(x-u)<a+18 and abs(y-v)<a+4:continue
            c=q.choice(self.sky[max(0,int(n*v/self.h)-1):min(n,int(n*v/self.h)+2)])
            self.r(c,u,v,q.randint(3,26))
    def ridge(self,base,amp,c,j=0,step=1):
        q=self.rng(('ridge',j))
        wave=q.random()*5;u=0
        for x in range(0,192,step):
            u=u*.74+q.uniform(-1.7,1.7)
            y=base-amp*(.75+.54*math.sin(wave+x*.042)+.24*math.sin(wave-x*.088))+u
            self.r(c,x,y,step,128-y)
    def rock(self,x,y,w,h,colors=None):
        a,b,c=colors or (0,self.sh,self.near)
        self.p(a,x-w*.58,y,x-w*.44,y-h*.63,x-w*.11,y-h,x+w*.31,y-h*.77,x+w*.51,y-h*.31,x+w*.42,y)
        self.p(b,x-w*.58,y-1,x-w*.44,y-h*.63,x-w*.11,y-h,x+w*.16,y-h*.84,x-w*.11,y-h*.43,x-w*.25,y-h*.38,x-w*.27,y)
        self.l(c,1,x-w*.44,y-h*.63,x-w*.11,y-h,x+w*.14,y-h*.87)
    def water(self,h=None,strength=1.,sea=False):
        h=self.h if h is None else pt(h)
        q=self.rng('ripples')
        data=self.pixels()
        y=np.arange(128-h);x=np.arange(192)
        rows=np.maximum(0,h-1-(y*strength).astype(int))
        shift=np.array([q.randint(-1,1)*(1+i//6) for i in y])
        cols=(x[None,:]+shift[:,None]).clip(0,191)
        data[h:]=np.array(self.lut,'uint8')[data[rows[:,None],cols]]
        if sea:
            color=9 if self.night else 10 if self.day else 2
            data[h:,np.abs(x-self.sx)>self.rad*1.7]=color
        self.image=Image.fromarray(data.copy()).copy()
        self.g=ImageDraw.Draw(self.image)
        tones=([1,9,10,11] if self.night else [9,10,11,12] if self.day else [1,9,10,2,15,6] if self.light=='dawn' else [4,2,5,6,7])
        for j in range(117 if sea else 73):
            u=q.randint(-6,190);v=q.randint(h,127)
            self.r(q.choice(tones),u,v,q.randint(1,9 if sea else 7))
        self.r(self.shine,0,h,192)
        for j in range(h+2,126,2):
            if q.random()<.25:continue
            u=self.sx+q.randint(-5,5)
            width=max(1,int((128-j)*.17))+q.randint(0,3)
            self.r(8 if j%3==0 else self.shine,u-width,j,width*2+1)
            self.r(self.shine,u+width+q.randint(2,8),j,2)
    def gulls(self,n=3):
        q=self.rng('gulls')
        for j in range(n):
            x=q.randint(9,175);y=q.randint(7,self.h-26)
            if abs(x-self.sx)<17 or 69<x<138:continue
            self.l(1,1,x-3,y-1,x-1,y-1,x,y,x+2,y-2,x+3,y-2)

