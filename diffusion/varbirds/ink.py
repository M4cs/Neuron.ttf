"""Integer ink paths and semantic landmarks in local 192-grid offsets."""
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

K,N,V,U,M,R,O,Y,W,B,A,T,I,G,L,P=range(16)
HEAD,BILL,EYE,NECK,BODY,WING,TAIL,FEET=range(1,9)
class Ink:
    def __init__(self,j,x=96,y=48):
        self.j=j
        self.x=x;self.y=y
        self.image=Image.new('L',(192,128),16)
        self.parts=Image.new('L',(192,128),0)
        self.draw=ImageDraw.Draw(self.image)
        self.mark=ImageDraw.Draw(self.parts)
        self.which=HEAD
        self.anchors={}
    def at(self,name,x,y):
        self.anchors[name]=[(self.x+x)/2,(self.y+y)/2]
    def layer(self,n):self.which=n
    def select(self,*options):return options[self.j]
    def args(self,p):
        return [(round(self.x+x),round(self.y+y)) for x,y in zip(p[::2],p[1::2])]
    def p(self,c,*p):
        u=self.args(p)
        self.draw.polygon(u,fill=c);self.mark.polygon(u,fill=self.which)
    def l(self,c,w,*p):
        u=self.args(p)
        self.draw.line(u,fill=c,width=w);self.mark.line(u,fill=self.which,width=w)
    def e(self,c,x,y,w,h=None):
        h=w if h is None else h
        u=self.args([x-w,y-h,x+w,y+h])
        self.draw.ellipse(u,fill=c);self.mark.ellipse(u,fill=self.which)
    def d(self,c,x,y):
        p=(round(self.x+x),round(self.y+y))
        self.draw.point(p,fill=c);self.mark.point(p,fill=self.which)
    def finish(self):
        mask=self.parts.point(lambda t:255 if t else 0)
        rim=np.asarray(mask.filter(ImageFilter.MaxFilter(3)))>0
        ink=np.array(self.image)
        parts=np.array(self.parts)
        ink[(ink==16)&rim]=K
        return ink,parts,dict(self.anchors)
    def eye(self,x,y,r=5,iris=A,high=I,angry=False):
        self.layer(EYE);self.at('eye',x,y)
        self.e(K,x,y,r+1,r+1)
        self.e(W,x,y,r,r)
        self.e(iris,x-1,y+1,r-1,r-1)
        self.e(K,x-1,y,r-2,r-2)
        self.e(W,x-2,y-2,1 if r>=5 else .6)
        self.d(high,x,y+2)
        if angry:self.l(K,2,x-r-2,y-1,x+r,y-r-2)
        self.layer(HEAD)
    def anchor(self):
        self.at('face',0,0);self.at('neck',0,18)
    def neck(self,dark,mid,light):
        self.layer(NECK)
        self.p(K,-8,5,9,5,10,15,8,19,5,20,-6,20,-9,17)
        self.p(mid,-7,7,7,7,9,15,7,18,-5,19,-8,16)
        self.p(dark,6,9,9,11,7,17,4,18,3,14)
        self.p(light,-7,10,-1,12,-3,18,-6,17)
        self.layer(HEAD)
    def skull(self,x,y,w,h,dark,mid,light):
        self.e(dark,x,y,w,h)
        self.e(mid,x-1,y-1,w-1,h-1)
        self.e(light,x-3,y-3,w-4,h-4)
        self.p(mid,x-1,y+h*.72,x+w*.46,y+h*.29,x+w*.7,y-1,x+w*.52,y+h*.52,x+.5,y+h*.81)
