"""Native 192 px drawing. All paths authored here. Part IDs follow plan.json."""
from PIL import Image,ImageDraw
import numpy as np

class Pen:
    def __init__(self):
        self.im=Image.new('I',(192,128),16)
        self.g=ImageDraw.Draw(self.im)
        self.at(0)
    def at(self,k,x=0,y=0):self.k=k*32;self.x=x;self.y=y
    def pts(self,v):return [(self.x+x,self.y+y) for x,y in zip(v[::2],v[1::2])]
    def p(self,c,*v):self.g.polygon(self.pts(v),fill=self.k+c)
    def l(self,c,w,*v):self.g.line(self.pts(v),fill=self.k+c,width=w,joint='curve')
    def r(self,c,x,y,w,h):self.g.rectangle((x+self.x,y+self.y,x+self.x+w-1,y+self.y+h-1),fill=self.k+c)
    def e(self,c,x,y,w,h):self.g.ellipse((x+self.x-w,y+self.y-h,x+self.x+w,y+self.y+h),fill=self.k+c)

FUR={'blue':(9,10,11,12),'golden':(4,6,7,8),'red':(4,5,6,7),'purple':(1,2,3,15)}
GEAR=[(4,5,6,7),(9,10,11,12),(1,2,3,15),(9,13,14,7)]
def head(g,m,x,y,f,acc,glow):
    s,b,t,h=f;dark,a,finish,light=acc
    p,l,e,r=g.p,g.l,g.e,g.r
    # Rear ear, angular wedge, inner velvet and back-lit guard hair.
    g.at(14,x,y)
    ea=[(-17,-26),(-20,-31),(-14,-21),(-18,-26),(-13,-29),(-16,-21)][m]
    ex,ey=ea
    p(0,-15,-4,ex-1,ey,ex+2,ey,-1,-13,0,-7)
    p(b,-13,-6,ex+2,ey+4,-4,-11,-5,-6)
    p(s,-13,-7,ex+4,ey+9,-6,-10)
    # Ears and cheek markings intentionally use different contours and proportions.
    g.at(1,x,y)
    nose=[-24,-21,-26,-23,-25,-20][m]
    e(0,0,-2,18 if m!=5 else 16,16)
    p(0,nose,5,-16,-2,-12,-11,5,-17,15,-11,18,-4,22,0,18,1,23,7,16,7,19,11,11,11,5,16,-10,15,nose,9)
    p(b,nose+3,6,-15,0,-11,-10,4,-15,13,-10,16,-3,19,-1,15,0,19,5,13,5,15,9,8,9,3,14,-11,12)
    p(t,-16,0,-12,-10,-4,-14,8,-14,13,-9,6,-7,1,-3,-4,-5,-10,1)
    p(s,3,-4,13,-7,14,-2,17,-1,10,0,17,5,10,4,12,8,2,13)
    p(h,-14,-6,-10,-12,-5,-13,-10,-8)
    # Deliberate cream muzzle under the cheek, with a curved smile.
    p(12 if m==4 else 8,nose+2,7,-14,2,-6,3,2,0,12,-1,7,3,15,4,9,6,13,7,3,12,-9,12,nose+3,9)
    p(7 if m not in (1,4) else 12,-14,11,-4,12,6,8,2,13,-9,13)
    p(0,nose-1,6,nose+2,4,nose+6,5,nose+5,8,nose+2,10,nose,9)
    r(8,nose+1,5,2,1)
    l(4,1,nose+5,9,-12,10,-8,8)
    r(4,-8,6,1,1);r(4,-5,5,1,1)
    if m in (1,4):p(8,-8,2,-11,-6,-4,-11,-1,-6,-4,1)
    if m==2:
        p(0,-14,0,-9,-6,2,-8,-3,0,-4,3)
        l(8,2,-13,-4,-10,-7,-5,-8)
    if m==5:
        e(15,0,5,4,2);p(h,-14,-7,-12,-18,-4,-14,4,-18,1,-11)
    g.at(2,x,y)
    radius=5 if m in (1,5) else 4
    e(0,-7,-1,radius,radius+1)
    e(8,-8,-1,radius-1,radius)
    e(0,-8,-1,radius-2,radius)
    e(11 if m in (2,3) else 6,-8,1,2,2)
    e(0,-8,-1,1,3)
    r(8,-8,-4,2,2);r(8,-6,0,1,1)
    l(0,2,-12,-4,-8,-6,-4,-6,-2,-7)
    l(s,2,-11,-8,-8,-10,-4,-9)
    g.at(14,x,y)
    u,v=[(15,-28),(19,-33),(24,-22),(15,-29),(22,-31),(17,-24)][m]
    p(0,0,-11,u-5,v+1,u,v,u+1,v+4,15,-4,9,0)
    p(t,2,-11,u-3,v+3,u-1,v+3,13,-5,7,-2)
    p(s,5,-10,u-2,v+8,11,-5,6,-3)
    p(15,6,-9,u-3,v+11,9,-5,8,-8,5,-6)
    l(glow,1,u-5,v+3,u-1,v+1,u,v+6)
    p(b,1,-10,5,-12,4,-8,8,-10,7,-6,13,-7,12,-4,5,-2)
    if m==0:
        p(0,-14,-11,-8,-18,1,-21,-2,-18,6,-19,2,-13,-6,-9)
        p(t,-11,-12,-6,-17,-1,-18,-4,-14,3,-17,-1,-12)
    if m==1:
        e(7,13,-2,2,3);e(0,13,-2,1,1)
    if m==2:
        p(0,-16,-6,-12,-15,-7,-17,0,-19,7,-15,2,-12)
        p(a,-14,-8,-10,-14,-1,-17,6,-15,-5,-11)
        l(light,1,-14,-9,-8,-12,-3,-13)
    if m==3:
        p(0,-23,-10,-17,-14,-12,-20,1,-22,9,-19,9,-13,3,-9,-17,-8)
        p(a,-16,-13,-11,-18,0,-20,7,-18,7,-14)
        p(finish,-20,-10,-14,-13,3,-14,-2,-11)
        r(light,-9,-17,4,2);l(0,1,-10,-14,-12,-11)
    if m==4:l(glow,2,4,-11,8,-6,17,-3)

def tail(g,m,x,y,f,bend,glow):
    s,b,t,h=f
    g.at(13,x,y);p,l=g.p,g.l
    u,v=[(51,-45),(44,-33),(54,-16),(38,-48),(49,-52),(46,-38)][m]
    v+=bend*2
    if m in (2,5):
        p(0,0,-2,9,-19,20,-29,31,-31,29,-27,42,-29,39,-25,u,v,41,-9,44,-6,34,-3,18,0)
        p(b,3,-3,12,-18,23,-28,29,-29,26,-24,36,-26,u-3,v,34,-7,22,-4)
        p(t,9,-8,16,-18,25,-24,21,-19,34,-23,22,-14)
        p(8,30,-25,39,-26,u-3,v,39,-10,40,-7,26,-4,32,-13,27,-12,33,-19)
    else:
        p(0,2,-6,9,-16,18,-21,19,-28,23,-25,28,v+10,35,v+6,35,v+3,u,v,u-3,v+10,48,-18,45,-11,34,-4,37,-1,19,0)
        p(s,4,-6,14,-12,31,-22,u-3,v+3,45,-18,41,-10,31,-5,32,-3,21,-2)
        p(b,8,-7,12,-16,21,-20,21,-24,24,-22,31,v+9,u-3,v+3,43,-17,36,-11,21,-7)
        p(t,11,-9,21,-20,24,-18,34,v+6,27,-16,31,-17,22,-12)
        p(8,26,v+13,34,v+7,37,v+5,u-2,v+2,u-5,v+13,45,-19,40,-14,41,-22,36,-21,37,-27,31,-24,34,v+11)
        l(glow,1,31,v+10,37,v+5,u-3,v+2)
        if m in (1,4):l(s,3,25,-20,31,-13,35,-10)

def draw(row,only=False):
    m=['fern','dune','spur','brook','frost','kit'].index(row['fox'])
    kind=['jetty','skiff','creel','stool','raft','lantern'].index(row['prop'])
    c=2*row['cx'];floor=2*row['floor']
    lean,bend,reach,pitch=[row[k] for k in ('lean','bend','reach','pitch')]
    lift=int(row['gesture']=='upright')
    h=floor-[4,5,8,12,6,4][kind]
    x=c+[-1,5,0,1,3,-2][kind]
    nx=x+lean+2;ny=h-20-lift*3
    fx=nx-1+[0,1,2,0,0,1][m]
    fy=max(37 if m in (1,4) else 31,ny-18+pitch+[0,2,0,1,-1,4][m])
    # Both mitts share the rod line. The tip bends toward the float.
    gx=nx-17+reach;gy=h-15-3*lift+pitch
    ax=gx-13;ay=gy-7
    tx=max(13,ax-54+2*reach+[0,-4,4,8,0,3][kind]);ty=max(7,ay-34+pitch*4+[0,-4,2,1,-2,-5][kind])
    bx=max(15,tx-3+bend);by=min(116,floor+16+bend)
    sx=x+2;sy=ny+4
    px=x-9+bend;py=h-6
    footx=x-12-bend;footy=min(floor+16,h+19)+pitch
    ex=sx-3+bend;ey=gy+5+bend
    a=dict(face=[fx,fy],eye=[fx-7,fy-1],neck=[nx,ny],hip=[x,h-4],nearShoulder=[sx,sy],
        farShoulder=[nx-4,ny+1],nearElbow=[ex,ey],farElbow=[nx-10,gy-1],nearGrip=[gx,gy],
        farGrip=[ax,ay],nearKnee=[px,py],nearFoot=[footx,footy],farFoot=[px-14,footy-6],
        nearPeg=[footx,footy],frontAxle=[tx,ty],rearAxle=[bx,by],seat=[x,h],
        rodTip=[tx,ty],float=[bx,by],bobber=[bx,by],handlebar=[gx,gy],frontContact=[bx,by+3],rearContact=[x,h])
    flip=row['facing']=='right'
    anchors={k:[(191-u if flip else u)/2,v/2] for k,(u,v) in a.items()}
    if only:return anchors
    g=Pen();l,r,p,e=g.l,g.r,g.p,g.e
    f=FUR[row['color']];s,b,t,shine=f
    acc=GEAR[row['paint']]
    dark,main,hi,hot=acc
    glow={'moonlight':11,'dawn':12,'sunset':7,'daylight':8}[row['light']]
    wood=4 if row['light']!='moonlight' else 1
    # Plank, raft or folding-seat support.
    if kind==1:
        g.at(19,x,floor)
        p(0,-68,-7,-48,-10,38,-10,57,-15,51,5,-45,9)
        p(4,-62,-6,-44,-8,34,-8,51,-11,44,1,-41,5)
        r(1,-29,-8,65,8)
    else:
        g.at(15,x,floor)
        for u in [-19,36]:
            r(0,u,-3,11,25);r(wood,u+2,0,6,19);r(6,u+2,2,2,15)
            for yy in (5,8):r(1,u,yy,10,2);r(7,u+1,yy,6,1)
        for i in range(3):
            y=i*3-3;r(0,-26,y,79,4);r(wood,-25,y+1,76,2);r(6,-24,y+1,59-i*6,1)
            for u in [-21,21,43]:r(0,u,y+1,1,1)
        r(glow,-25,-3,76,1)
        if kind==4:
            for u in range(-24,45,11):e(0,u,7,6,6);e(6,u,7,4,4);e(4,u,7,2,2)
        if kind in (2,3):
            g.at(25,x,floor)
            for u,v,w in [(41,-27,4),(47,-38,-3),(52,-24,-2),(38,-22,7)]:
                l(0,3,43,0,u+w,v+7,u,v);l(13,1,43,-2,u+w,v+7,u,v)
                e(4,u,v-2,2,6);l(6,1,u-1,v-6,u-1,v)
            p(13,44,0,32,-14,44,-6,53,-20,49,-4)
        if kind==3:
            g.at(27,x,h)
            for a0,b0 in [(-9,12),(12,-10)]:l(0,5,a0,1,b0,13);l(7,2,a0,0,b0,11)
        if kind==2:
            g.at(27,x,h);r(0,-12,0,28,7);r(4,-11,2,25,4);r(6,-10,2,19,1)
    g.at(22,x,h);r(0,-16,0,32,4);r(6,-15,1,29,2);r(glow,-14,1,6,1)
    tail(g,m,x,h,f,bend,glow)
    # Distant leg and arm.
    def limb(k,v,w,d,midhigh):
        g.at(k);l(0,w+4,*v);l(d,w,*v);l(midhigh,2,*[t-2 if q%2 else t for q,t in enumerate(v)])
    def boot(k,u,v):
        g.at(k,u,v)
        p(0,-5,-7,5,-7,6,1,1,4,-10,4,-11,0,-5,-3)
        p(1,-4,-5,3,-5,4,1,-8,1,-8,0,-4,-3);r(12,-8,1,6,1);r(4,-4,-6,8,2)
    limb(9,[x-9,h-10,px-11,py-2,*a['farFoot']],8,1,s)
    boot(11,*a['farFoot'])
    limb(5,[*a['farShoulder'],*a['farElbow'],ax,ay],8,s,b)
    # Rounded jacket, contrasting chest ruff and near leg.
    g.at(3,x,h)
    e(0,0,-12,15,12);e(0,-2,-17,13,13);e(s,0,-13,13,11)
    p(0,nx-x-8,ny-h-7,nx-x+8,ny-h-6,13,-16,12,-4,-15,-4,-18,-13)
    p(b,nx-x-6,ny-h-5,nx-x+6,ny-h-5,10,-16,11,-7,-13,-6,-15,-13)
    p(8,nx-x-6,ny-h-5,-1,-22,-8,-17,-5,-17,-12,-11,-15,-14)
    p(dark,0,-23,6,-21,11,-10,8,-5,-4,-6)
    l(hi,2,3,-22,8,-15,9,-11)
    r(main,3,-13,6,4);r(hot,4,-13,4,1)
    limb(10,[x,h-7,px,py,footx,footy-3],10,b,t)
    boot(12,footx,footy)
    g.at(4,nx,ny);p(0,-11,-9,10,-9,13,-1,4,3,-12,-2)
    p(main,-9,-7,11,-6,10,-2,2,1,-9,-3);l(hot,1,-8,-4,2,-1,9,-2)
    if m in [1,2,4]:
        p(0,8,-4,21,-8,34,-5,29,-2,36,1,23,1,18,-1,12,0)
        p(main,8,-4,21,-6,31,-5,27,-2,32,0,22,-1,17,-3,12,-2)
    head(g,m,fx,fy,f,acc,glow)
    # Boat bow and planked sides in front of the seated legs.
    if kind==1:
        g.at(27,x,floor)
        p(0,-69,-10,-38,-4,35,-4,57,-13,52,3,41,17,-38,17,-53,10)
        p(dark,-64,-7,-38,-2,35,-2,54,-10,48,4,39,15,-38,15,-52,7)
        p(main,-59,-4,-34,0,35,0,50,-6,45,4,37,10,-38,10,-50,5)
        l(hi,2,-63,-7,-38,-2,34,-2,53,-9);l(glow,1,-63,-8,-38,-3,33,-3,53,-10)
        l(0,2,-50,5,-32,8,35,8,48,3)
        for u in [-40,-27,25,39]:e(0,u,3,2,2);e(7,u,3,1,1)
        e(0,10,5,9,9);e(8,10,5,7,7);e(4,10,5,4,4);r(5,8,-2,4,3);r(5,8,10,4,3)
        for q in range(4):r(glow,-50+q*28,17+q%2,14,1)
    if kind in [2,5]:
        g.at(24,x+29,floor-3)
        e(0,0,-12,10,12);e(9,0,-12,8,10);e(0,0,-12,7,9)
        p(0,-12,-16,12,-16,9,1,-8,1);p(9,-10,-14,10,-14,7,-1,-7,-1)
        p(7 if kind==5 else 11,-7,-13,2,-13,2,-2,-5,-2)
        e(0,0,-14,12,4);e(12,0,-14,10,3);e(1,0,-14,8,2)
        if kind==2:
            p(12,-8,-14,-6,-23,-12,-26,-5,-26,0,-30,-1,-22,-4,-13)
            l(10,1,-6,-22,-4,-16)
        else:r(8,-4,-12,4,9);r(4,-7,-8,14,2)
    limb(6,[sx,sy,ex,ey,gx,gy],9,b,t)
    # Rod, line and float kept as large readable structures at 4px decoder scale.
    g.at(19)
    mid=(tx+bx)//2
    l(0,3,tx,ty,mid,by-22,bx,by);l(glow,1,tx,ty,mid,by-22,bx,by)
    g.at(21,bx,by)
    for u,v,w in [(-12,4,22),(-8,6,12),(-15,2,7),(8,2,4),(-4,8,8)]:
        r(9,u,v,w,2);r(12,u,v,w,1)
    g.at(20,bx,by);e(0,0,0,6,6);e(8,0,0,4,4);r(5,-4,-3,9,4);r(7,-3,-3,3,2);r(0,-5,0,11,1)
    g.at(17)
    u=(tx+ax)//2;v=(ty+ay)//2-6
    l(0,5,tx,ty,u,v,ax,ay,gx+12,gy+6);l(4,3,tx,ty,u,v,ax,ay,gx+12,gy+6)
    l(7,1,tx,ty-1,u,v-1,ax,ay-1,gx+12,gy+5)
    for j in [.3,.62,.9]:
        g.at(17);a1=round(u+(ax-u)*j);b1=round(v+(ay-v)*j);l(0,2,a1,b1+2,a1+2,b1-2)
    g.at(33,tx,ty);e(0,0,0,3,3);e(glow,0,0,1,1)
    g.at(18,gx-4,gy+6);e(0,0,0,6,6);e(10,0,0,4,4);e(1,0,0,2,2);r(glow,-2,-3,3,1);l(0,2,0,0,2,5,5,6)
    for j,(u,v) in enumerate([(ax,ay),(gx,gy)]):
        g.at(31+j,u,v);l(0,7,-7,-4,8,4);l(6,4,-7,-4,8,4);l(8,1,-6,-5,7,2)
        g.at(7+j,u,v);e(0,0,0,5,5);e(4 if m in (2,3) else 1,0,0,4,4);r(8,-3,-3,4,2)
        l(t,1,-3,-2,-3,1);l(t,1,-1,-3,-1,0)
    z=np.asarray(g.im,dtype=np.int32)
    if flip:z=z[:,::-1]
    return (z&31).astype('u1'),(z>>5).astype('u1'),anchors

