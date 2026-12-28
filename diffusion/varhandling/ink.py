"""Tiny index-only pixel art primitives, with opaque contours and native coordinates."""
import numpy as np
from PIL import Image,ImageDraw
from math import hypot
K,N,V,U,M,R,O,Y,W,B,A,T,I,G,L,P=range(16)
def pt(p):return tuple(round(v) for v in p)
def shift(p,x,y):return p[0]+x,p[1]+y
def lerp(a,b,t):return a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])
def bow(a,b,c,n=7):
    return [lerp(lerp(a,b,j/n),lerp(b,c,j/n),j/n) for j in range(n+1)]
class Plane:
    def __init__(self):
        self.img=Image.new('L',(192,128),16);self.d=ImageDraw.Draw(self.img)
    def polygon(self,k,q,ink=0):
        p=[pt(v) for v in q]
        if ink:self.d.line(p+p[:1],K,ink*2+1,joint='curve')
        self.d.polygon(p,k)
    def p(self,k,*z,ink=0):self.polygon(k,zip(z[::2],z[1::2]),ink)
    def line(self,k,w,q):self.d.line([pt(v) for v in q],k,w,joint='curve')
    def l(self,k,w,*z):self.line(k,w,zip(z[::2],z[1::2]))
    def e(self,k,x,y,u,v=None,ink=0):
        if v is None:v=u
        box=(round(x-u),round(y-v),round(x+u),round(y+v))
        if ink:self.d.ellipse((box[0]-ink,box[1]-ink,box[2]+ink,box[3]+ink),K)
        self.d.ellipse(box,k)
    def r(self,k,x,y,u,v,rad=0,ink=0):
        x,y,u,v=round(x),round(y),round(u),round(v)
        if ink:self.d.rounded_rectangle((x-ink,y-ink,u+ink,v+ink),rad+ink,K)
        self.d.rounded_rectangle((x,y,u,v),rad,k)
    def star(self,k,x,y,s=4):
        self.p(k,x-s,y,x-1,y-1,x,y-s-1,x+1,y-1,x+s,y,x+1,y+1,x,y+s+1,x-1,y+1)
    def flow(self,k,path,width,ink=0):
        # Variable radius swept along a polyline, forming a rounded forelimb or tail.
        if isinstance(width,(float,int)):width=[width]*len(path)
        if ink:self.flow(K,path,[v+ink for v in width])
        for i,(p,r) in enumerate(zip(path,width)):
            if i:
                a=path[i-1];u=width[i-1];dx=p[0]-a[0];dy=p[1]-a[1];length=hypot(dx,dy) or 1
                nx,ny=-dy/length,dx/length
                self.polygon(k,[shift(a,nx*u,ny*u),shift(p,nx*r,ny*r),shift(p,-nx*r,-ny*r),shift(a,-nx*u,-ny*u)])
            self.e(k,*p,r)
    def output(self):return np.asarray(self.img)

