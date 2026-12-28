"""Two native layers, each with a palette image and an independent semantic map."""
from PIL import Image, ImageDraw
import numpy as np

K,N,V,U,M,R,O,Y,W,B,A,T,I,G,L,P=range(16)
# Primaries, mantle shadow, mantle, high edge, throat, wing stripe.
RAMPS={
'white':(N,B,I,W,W,A),'black':(K,N,B,A,I,N),'brown':(N,M,O,Y,W,M),
'golden':(M,O,Y,W,Y,R),'red':(N,M,R,O,O,Y),'blue':(N,B,A,T,I,O),
'green':(N,B,G,L,Y,T),'purple':(N,V,U,P,I,V),'pink':(M,R,P,W,W,O),'silver':(N,B,A,I,W,T)}
def mix(a,b,t):return a+(b-a)*t
def point(a,b,t):return (mix(a[0],b[0],t),mix(a[1],b[1],t))
def curve(a,b,c,n=8):
    return [(a[0]*(1-t)**2+2*b[0]*t*(1-t)+c[0]*t*t,
             a[1]*(1-t)**2+2*b[1]*t*(1-t)+c[1]*t*t) for t in [k/n for k in range(n+1)]]
class Plane:
    def __init__(self,ids):
        self.idx=Image.new('L',(192,128),16);self.parts=Image.new('L',(192,128),0)
        self.d=ImageDraw.Draw(self.idx);self.m=ImageDraw.Draw(self.parts)
        self.ids=ids;self.label=1
    def overlay(self,s,k):
        x=getattr(s,k);p=getattr(s,k+'Parts')
        mask=Image.fromarray((x!=16).astype('u1')*255)
        self.idx.paste(Image.fromarray(x),mask=mask)
        self.parts.paste(Image.fromarray(p),mask=mask)
    def part(self,name):self.label=self.ids[name];return self
    def p(self,c,pts,edge=False):
        z=[(round(2*x),round(2*y)) for x,y in pts]
        if edge:
            self.d.line(z+[z[0]],fill=K,width=3,joint='curve')
            self.m.line(z+[z[0]],fill=self.label,width=3,joint='curve')
        self.d.polygon(z,fill=c);self.m.polygon(z,fill=self.label)
    def poly(self,c,*p,edge=False):self.p(c,zip(p[::2],p[1::2]),edge)
    def l(self,c,w,*p):
        z=[(round(2*x),round(2*y)) for x,y in zip(p[::2],p[1::2])]
        self.d.line(z,c,w);self.m.line(z,self.label,w)
    def oval(self,c,x,y,rx,ry,edge=False):
        z=(round(2*(x-rx)),round(2*(y-ry)),round(2*(x+rx)),round(2*(y+ry)))
        if edge:
            q=(z[0]-1,z[1]-1,z[2]+1,z[3]+1)
            self.d.ellipse(q,K);self.m.ellipse(q,self.label)
        self.d.ellipse(z,c);self.m.ellipse(z,self.label)
    def output(self):return np.asarray(self.idx),np.asarray(self.parts)
