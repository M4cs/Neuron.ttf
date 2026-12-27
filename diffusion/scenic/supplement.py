"""Optional additional scene distributions. The original settings stay frozen."""
from pathlib import Path
import json
import math
import numpy as np
if __package__:
    from .fields import H, W, Field, sky_inks, INKS
else:
    from fields import H, W, Field, sky_inks, INKS

settings=json.loads(Path(__file__).with_name('supplement.json').read_bytes())
extra=list(settings)

def landscape(scene,seed):
    if scene not in settings:
        raise ValueError(scene)
    page=Backdrop(seed)
    getattr(page,scene)()
    return np.array(page.image,dtype=np.uint8)

def sample(scene,seed,w=72,h=48,rng=None):
    """Generate a single 8-ink observation at either training resolution."""
    if rng is None:
        rng=np.random.default_rng(seed)
    labels=landscape(scene,seed)
    sky=sky_inks(settings[scene]['sky'],rng)
    field=np.where(labels==0,sky,INKS[labels]).astype(np.uint8)
    sy=np.floor((np.arange(3*h).reshape(h,3)+.5)*H/(h*3)).astype(int)
    sx=np.floor((np.arange(3*w).reshape(w,3)+.5)*W/(w*3)).astype(int)
    cells=field[sy[:,:,None,None],sx[None,None,:,:]]
    votes=np.stack([(cells==k).sum((1,3)) for k in range(8)])
    return np.where(votes[7]>=3,7,votes.argmax(0)).astype(np.uint8)

class Backdrop(Field):
    def counter(self, y, edge=7, top=3, front=4):
        self.ground(y,front)
        self.box(0,y,W,12,top)
        self.box(0,y,W,3,edge)
        self.box(0,y+12,W,4,5)
        self.gleams(0,W,y+5,y+11,42,(7,4,3),14,2)
        for x in range(0,W,48):
            self.box(x,y+16,3,20,5)
            self.box(x+17,y+20,17,3,3)

    def pot(self,x,y,w=18,h=32,leaf=4):
        for u,v in [(-1,.6),(1,.9),(.25,1.2),(-.7,1.35),(1.25,.5)]:
            left=x+round(w*u)
            top=y-round(h*v)+self.r(-3,3)
            self.line(x,y,left,top,leaf,3)
            self.oval(left,top,w//3,h//5,leaf)
            self.box(left-1,top-h//6,2,h//5,3)
        self.poly(7,(x-w//2,y),(x+w//2,y),(x+w//3,y+w),(x-w//3,y+w))
        self.box(x-w//2-1,y,w+2,4,5)

    def fixture(self,x,h,c=5):
        self.line(x,0,x,h,c,3)
        self.circle(x,h+5,7,8)
        self.poly(c,(x-14,h+6),(x-6,h-3),(x+6,h-3),(x+14,h+6))
        self.box(x-11,h+6,23,3,7)

    def bottle(self,x,y,h,w=10,shade=7):
        self.box(x-2,y-h-6,5,8,shade)
        self.box(x-3,y-h-6,7,3,5)
        self.oval(x,y-h+3,w//2,w//2,shade)
        self.box(x-w//2,y-h+4,w,h-4,shade)
        self.box(x-w//2,y-h//2,w,4,8)
        self.box(x-w//2+1,y-h+3,2,max(2,h//4),3)

    def officedesk(self):
        self.ground(0,3)
        self.window(108,0,80,54)
        self.box(0,0,W,5,4)
        self.counter(69)
        for i in range(4):
            x=5+9*i
            top=self.r(23,34)
            self.box(x,top,8,70-top,5 if i%2 else 4)
            self.box(x+1,top+4,6,4,7)
        self.box(51,11,77,47,5)
        self.box(56,16,67,35,4)
        self.line(64,23,71,29,8,3)
        self.line(71,29,64,35,8,3)
        self.box(77,32,14,3,7)
        self.box(82,58,14,11,4)
        self.box(71,66,36,5,5)
        for i in range(4):
            self.box(66+12*i,75,9,4,5)
        self.line(141,67,157,43,5,4)
        self.line(157,43,144,21,5,4)
        self.circle(157,44,4,7)
        self.oval(140,26,7,8,8)
        self.poly(5,(128,25),(137,17),(148,17),(153,25))
        self.oval(142,68,15,4,5)
        self.pot(176,57,15,21)

    def bakeshop(self):
        self.bricks(0,73,3,4,1)
        for k,x in enumerate((3,32,129,158)):
            self.box(x,6,30,62,4)
            for j in range(2):
                self.box(x+3,9+26*j,25,23,5)
                self.box(x+2,32+26*j,28,4,1)
                for u in (x+8,x+18):
                    z=26+26*j
                    top=self.r(10,16)
                    self.oval(u,z-top,4,5,7)
                    self.box(u-4,z-top,9,top+2,7)
                    self.line(u-2,z-top+2,u+3,z-top+5,8,2)
        self.arch(96,12,28,68,4)
        self.arch(96,21,22,66,5)
        self.box(73,48,47,3,7)
        self.oval(96,42,15,6,1)
        self.counter(69,8)
        for x,w in ((16,16),(55,21),(94,12),(138,18),(173,13)):
            self.oval(x,72,w+3,4,5)
            self.oval(x,67,w,self.r(8,10),7)
            for dx in (-6,3):
                self.line(x+dx,60,x+dx+5,64,8,3)
        self.box(0,0,W,7,7)

    def dinerbooth(self):
        self.skyline([23,37,24,32,42,25,15,23,37,29,22],52,3,7)
        self.sun(80,23,13)
        self.box(0,42,192,7,4)
        self.checker(0,46,192,16,8)
        for x in (12,68,132,179):
            self.box(x,0,5,44,5)
        for x in (36,153):
            self.fixture(x,13)
        for x in (-8,141):
            self.draw.rounded_rectangle((x,46,x+62,99),radius=12,fill=7)
            for u in range(x+10,x+58,14):
                self.box(u,50,4,37,4)
            self.box(x,87,62,4,5)
        self.counter(74,8,2)
        for x in (35,163):
            self.oval(x,76,14,3,5)
            self.bottle(x-6,76,23,11,7)
            self.bottle(x+6,77,16,9,8)

    def groceryaisle(self):
        self.ground(0,3)
        self.tiles(68,3,4)
        self.box(62,52,68,16,3)
        for x in (0,189):
            self.line(x,0,94,48,4,2)
        for x in (44,141):
            self.line(x,0,96,46,8,7)
        self.box(82,26,28,15,5)
        self.arrow(88,27,1,8)
        for x,d in ((0,1),(191,-1)):
            self.poly(5,(x,0),(x+61*d,31),(x+61*d,69),(x,100))
            for i in range(3):
                y=26+28*i
                self.line(x,y,x+d*58,41+13*i,7,5)
                for j in range(6):
                    u=x+d*(6+j*10)
                    z=round(y+(15-15*i)*j/6)-2
                    h=self.r(13,20)-j
                    c=[1,2,7,1][(i+j)%4]
                    self.box(u-4,z-h,8,h,c)
                    self.box(u-3,z-h//2,7,3,8)

    def laundromat(self):
        self.ground(0,1)
        self.tiles(83)
        self.box(0,4,W,12,4)
        for x in (18,72,124):
            self.box(x,7,42,4,8)
        for x in (24,72,120,168):
            self.box(x-24,22,47,59,8)
            self.box(x-22,25,43,54,3)
            self.box(x-22,25,43,12,4)
            self.box(x-17,29,18,4,7)
            self.circle(x+13,30,3,8)
            self.circle(x,57,18,5)
            self.circle(x,57,15,8)
            self.circle(x,57,11,4)
            self.oval(x,61,12,5,7)
            self.line(x-7,60,x+2,49,1,4)
            self.circle(x+self.r(-7,8),self.r(58,65),3,8)
        for i in range(3):
            self.box(6+i*2,87-i*6,36,5,1 if i%2 else 7)

    def glassgarden(self):
        for x in range(-26,222,28):
            self.line(x,30,96+(x-96)//2,0,4,3)
            self.box(x,30,3,44,4)
        self.box(0,28,W,4,5)
        self.box(0,59,W,3,4)
        self.tiles(74,4)
        for x in (17,54,142,174):
            self.line(x,0,x,24,5,2)
            self.leafy(x,26,12,self.r(7,12),3,1)
            self.box(x-9,26,19,10,7)
            for u in (x-9,x+10):
                self.box(u,30,2,self.r(6,24),4)
        for x in range(3,202,22):
            self.pot(x,68,14,self.r(11,20),4)
        for x in (15,44,149,178):
            self.pot(x,83,20,self.r(24,32),5)
            for u in (x-14,x+11):
                self.circle(u,65,4,7)
                self.circle(u,65,1,8)
        self.path(96,81,24,1)

    def treetops(self):
        self.ledge(1,[(-4,12),(96,57),(133,37),(201,14)])
        self.ledge(4,[(-3,52),(91,95),(152,64),(198,38)])
        for x,d in ((16,1),(165,-1)):
            self.poly(5,(x-14,0),(x+12,0),(x+15,108),(x-21,108))
            self.box(x-7,0,8,99,4)
            self.line(x,52,x+45*d,15,5,13)
            for j in range(5):
                self.leafy(x+d*16*j,3+self.r(0,7),20,self.r(9,16),1,3)
        self.hut(66,62,49,29,4,3)
        self.box(49,40,11,12,8)
        self.box(77,40,11,12,8)
        for x in (55,82):self.box(x,37,2,16,5)
        self.box(1,60,99,8,5)
        self.box(4,61,95,3,7)
        for x in (32,48):
            self.line(x,66,x-9,H,5,4)
        for i in range(4):
            self.box(30-i*2,73+10*i,16,3,7)
        for x in (127,146):
            self.line(x,21,x,81,4,3)
        self.box(120,79,33,7,5)
        self.box(120,79,33,3,7)

    def traincar(self):
        self.skyline([37,49,40,30,35,49,33,47,37,45,31,26,44],65,3,windows=False)
        self.ground(57,4)
        for x in (0,62,125,189):
            self.box(x-4,0,9,71,4)
            self.box(x-4,0,3,71,5)
        self.box(0,0,W,15,5)
        self.box(0,14,W,6,7)
        self.box(0,4,W,5,8)
        for x in (16,45,79,110,140,174):
            self.line(x,12,x,26,4,3)
            self.draw.ellipse((x-6,22,x+6,34),outline=5,width=4)
        self.tiles(82)
        for x in (3,53,102,151):
            self.draw.rounded_rectangle((x,53,x+41,82),radius=6,fill=7)
            self.box(x+4,64,34,4,3)
            self.box(x+3,74,34,5,4)
        for x in (42,148):
            self.line(x,0,x,94,5,5)
            self.line(x-1,0,x-1,93,8,2)
        self.gleams(0,W,88,107,38,(3,5),8,2)


    def fillingstation(self):
        for x,y in ((15,8),(66,12),(139,6),(178,18)):
            self.spark(x,y,3)
        self.skyline([33,37,51,57,47,45,30,56,45,51,24],75,4,3)
        self.ground(71,3)
        self.box(65,31,66,42,5)
        self.box(67,43,62,24,7)
        for x in (69,88,108):
            self.box(x,46,17,16,8)
            self.box(x,56,16,3,3)
            self.box(x+12,44,4,20,5)
        for x in (43,144):
            self.box(x-5,27,12,51,3)
            self.box(x,27,4,51,7)
        self.box(4,16,163,17,5)
        self.box(4,16,163,10,7)
        self.box(4,22,163,3,8)
        for x in (23,75,130):
            self.box(x,29,25,3,8)
        for x in (31,152):
            self.draw.rounded_rectangle((x-12,39,x+12,79),radius=5,fill=7)
            self.box(x-8,44,16,12,5)
            self.box(x-7,47,14,5,8)
            self.box(x-7,59,13,4,8)
            self.box(x-16,76,31,4,5)
            self.line(x+13,45,x+20,51,5,4)
            self.line(x+20,51,x+20,69,5,4)
            self.line(x+20,69,x+12,66,5,4)
        self.line(184,20,184,74,5,5)
        self.circle(184,18,10,7)
        self.spark(184,18,6)
        self.road()

    def pitstop(self):
        self.cloud(21,16,18)
        self.cloud(132,7,22)
        self.box(0,42,W,37,4)
        self.box(0,46,W,4,8)
        for x in range(0,W,24):
            self.box(x,52,22,18,5)
            self.box(x+3,54,16,3,7)
        self.ground(75,3)
        for x in range(0,W,16):
            self.box(x,69,16,8,8 if x%32 else 7)
        for x in (23,168):
            self.box(x-7,10,14,73,5)
            self.box(x-6,20,4,60,3)
            for z in range(22,73,13):
                self.line(x-4,z,x+4,z+9,8,3)
        self.box(15,4,161,21,5)
        self.checker(17,6,54,18,9)
        self.checker(120,6,55,18,9)
        self.box(66,0,58,39,5)
        for i in range(3):
            for y in (11,27):
                self.circle(78+17*i,y,6,7 if y==11 else 4)
                self.box(74+17*i,y-5,7,2,8 if y==11 else 3)
        for x in (0,152):
            self.box(x,63,40,18,7)
            self.arrow(x+14,65,1,8)
        self.road(87,8,4,28)
        self.checker(18,86,12,22,6)
        self.checker(163,86,12,22,6)

    def drawbridge(self):
        self.cloud(56,11,20)
        self.cloud(173,28,16)
        self.skyline([43,38,44,46,43,53,48,36,48,40,46,49,42,34],60,3,7)
        self.water(59,3,4,124)
        for x in (34,157):
            self.box(x-9,3,18,74,4)
            self.box(x-8,3,11,74,7)
            self.box(x-3,12,5,13,5)
            self.box(x-3,30,5,17,5)
            self.box(x-3,53,5,16,5)
            self.box(x-10,4,19,5,8)
            self.box(x-11,70,23,10,4)
        for a,b in ((-89,34),(34,157),(157,280)):
            cable=lambda t:round(6+4*(t-a)*(b-t)*29/(b-a)**2)
            for x in range(a,b+1,11):
                self.line(x,cable(x),x,75,4,2)
            self.draw.line([(x,cable(x)) for x in range(a,b+1)],fill=7,width=5)
            self.draw.line([(x,cable(x)-2) for x in range(a,b+1)],fill=8,width=2)
        self.box(0,72,W,5,5)
        for x in range(4,W,14):
            self.box(x,76,4,10,5)
            self.box(x,72,4,2,8)
        self.road(88)

    def snowroad(self):
        self.sun(138,18,11)
        self.peaks(3,True)
        self.ledge(7,[(-4,65),(36,56),(94,69),(157,55),(198,62)])
        for x in (6,24,40,115,134,155,177,191):
            self.pine(x,71,self.r(-2,3)+(57 if x in (24,177) else 38),4,8)
        self.hut(76,67,42,24,4,8)
        for x in (62,82):self.box(x,50,9,9,8)
        self.ledge(8,[(-4,72),(31,61),(92,75),(161,71),(198,59)])
        for x in (16,157):
            self.box(x,57,4,27,5)
            self.box(x-8,54,20,12,5)
            self.box(x-4,57,11,5,8)
        self.road(87,8,5)
        self.box(0,82,W,3,8)
        self.gleams(0,W,1,66,70,(8,),3,2)
        for x,y in ((10,25),(46,11),(109,37),(150,7),(183,16),(58,29)):
            self.circle(x,y,2,8)

    def circuitworld(self):
        for x,y in ((12,8),(33,24),(51,9),(142,14),(174,5),(186,30)):
            self.spark(x,y,self.r(2,4))
        self.circle(97,34,31,3)
        self.circle(97,34,27,7)
        for y in range(27,58,7):
            self.box(66,y,64,2+(y-27)//15,3)
        ridges=[(-6,36),(7,24),(23,39),(42,22),(57,43),(64,39),(80,53),
               (97,57),(119,51),(135,37),(152,44),(170,26),(201,44)]
        self.ledge(5,ridges,0)
        self.draw.line(ridges,fill=7,width=3)
        for x,y in ridges:
            self.line(x,y,96+(x-96)*2,63,3,3)
            self.line(x,y,96+(x-96)*3//4,62,3,2)
        self.ground(60,4)
        for y in (61,68,79,95):
            self.box(0,y,W,2,8)
        for x in range(-286,502,35):
            self.line(x,H,96+(x-96)//7,61,8,2)
        self.gleams(0,W,44,59,26,(3,4),9,2)

    def skatepark(self):
        self.sun(63,26,18)
        self.cloud(21,10,14)
        self.cloud(113,22,18)
        self.skyline([30,44,35,48,49,43,38,38,29,36,27,37],67,4,7)
        for x in range(-40,W+40,14):
            self.line(x,39,x+38,67,5,2)
            self.line(x,39,x-38,67,5,2)
        for x in range(0,W,24):
            self.box(x,39,4,29,5)
        self.box(0,38,W,3,5)
        self.box(0,63,W,4,5)
        self.ground(72,7)
        for x,d in ((0,1),(191,-1)):
            rim=[(x,29),(x+19*d,29),(x+22*d,52),(x+29*d,65),(x+45*d,77),
                 (x+59*d,82),(x+73*d,84),(x+96*d,84)]
            self.poly(3,*rim,(x+d*96,108),(x,108))
            self.draw.line(rim,fill=5,width=6)
            self.draw.line(rim,fill=8,width=2)
            self.line(x,36,x+d*18,36,5,3)
            self.line(x,43,x+d*10,43,7,3)
            self.arrow(x+d*10,65,d,8)
            self.line(x,80,x+18*d,93,4,4)
        self.gleams(2,W,89,107,39,(4,1),15,2)
        self.box(46,98,100,4,5)
        for x in (56,133):
            self.box(x,98,5,10,5)

    def poolside(self):
        self.cloud(82,20,18)
        self.cloud(153,10,12)
        self.skyline([42,45,40,53,45,38,40,52,45,47,42,45],58,3,windows=False)
        self.ground(54,8)
        self.ground(70,3)
        self.gleams(0,W,74,H-1,24,(4,8),18,2)
        self.box(0,97,W,3,4)
        for x in range(0,W,18):
            self.box(x,96,10,4,7)
        self.box(0,69,W,4,4)
        self.box(0,73,W,3,8)
        for x in (37,149):
            self.line(x,29,x,63,5,3)
            for t in range(5):
                self.poly(8 if t%2 else 7,(x,21),(x-34+14*t,36),(x-20+14*t,36))
                self.oval(x-27+14*t,36,7,3,8 if t%2 else 7)
            self.line(x-17,58,x+18,58,7,5)
            self.line(x-17,58,x-23,48,7,5)
            for u in (x-16,x+14):self.box(u,59,4,6,5)
        self.palm(1,66,54)
        self.palm(190,68,48)
        for x in (22,45):
            self.arch(x,60,7,93,5)
            self.arch(x,63,4,93,8)
            self.box(x+1,67,6,28,3)
        for y in (81,89):
            self.box(16,y,25,3,8)
        for x,y in ((59,89),(83,80),(113,88),(133,78),(150,90),(177,81),(105,102),(159,102)):
            self.box(x,y,self.r(10,16),3,8)

    def skilift(self):
        self.sun(161,17,12)
        self.ledge(3,[(-4,33),(16,16),(56,49),(84,24),(106,44),(133,33),(175,50),(196,27)])
        for x,y,s in ((16,16,14),(84,24,12),(133,33,9)):
            self.poly(8,(x-s,y+s),(x,y),(x+s+4,y+s),(x+4,y+s-4),(x-1,y+s+2),(x-5,y+s-4))
        self.ledge(8,[(-5,55),(25,69),(69,73),(116,68),(168,55),(198,53)])
        self.ledge(3,[(-5,70),(34,76),(84,86),(139,93),(200,81)])
        self.ledge(8,[(-5,89),(54,95),(137,84),(200,67)])
        for x in (1,15,28,51,122,142,169,185):
            self.pine(x,87-x//15,self.r(25,30)+(18 if x in (15,185) else 0),5,8)
        self.line(-5,32,194,1,5,3)
        self.box(107,12,5,60,4)
        self.box(95,14,25,5,5)
        for x,y in ((51,24),(141,9)):
            self.box(x-2,y,5,13,5)
            self.draw.rounded_rectangle((x-17,y+11,x+17,y+35),radius=6,fill=7)
            self.box(x-12,y+15,24,11,5)
            self.box(x-2,y+12,4,19,7)
            self.line(x-10,y+21,x-6,y+16,8,3)
            self.box(x-11,y+32,22,2,8)
        self.gleams(0,W,72,105,43,(8,3),16,3)


    def potionlab(self):
        self.bricks(0,76,4,5,3)
        self.arch(94,4,35,78,5)
        self.arch(94,10,29,72,0)
        self.circle(91,28,12,8)
        self.circle(98,22,11,0)
        self.box(69,47,57,4,5)
        for x in (79,108):
            self.box(x,19,3,47,5)
        for x in (1,133):
            for y in (30,58):
                self.box(x,y,58,6,5)
                for j in range(4):
                    u=x+7+14*j; h=self.r(11,17)
                    hue=7 if (j+y//5)%2 else 8
                    self.oval(u,y-6,5,6,hue)
                    self.box(u-2,y-h,5,h-4,hue)
                    self.box(u-3,y-h,7,3,5)
                    self.box(u-2,y-5,4,3,0)
        self.counter(77,7,3)
        for x in (22,165):
            self.oval(x,71,13,12,7)
            self.box(x-4,48,9,15,7)
            self.box(x-6,47,13,5,3)
            self.oval(x,74,9,7,8)
            self.box(x-6,63,7,8,8)
        self.oval(95,73,33,17,5)
        self.oval(95,61,37,9,4)
        self.oval(95,60,34,6,8)
        for x,y in ((70,55),(91,54),(110,43),(96,38),(117,51)):
            self.circle(x,y,self.r(2,5),8)
        self.spark(45,65,5,8)
        self.spark(141,66,5,8)

    def northernlights(self):
        for j in (0,1):
            phase=self.r(-1,1)
            points=[(x,round(18 + j*17 + 10*math.sin(x/34+j*.9) + 6*math.sin(x/15+1.3))+phase) for x in range(-10,203,2)]
            self.poly(3,*points,*[(x,y-9) for x,y in reversed(points)])
            self.draw.line(points,fill=7,width=5)
            for x,y in points[::4]:
                self.box(x,y-self.r(5,14),3,8,7)
        for x,y in ((7,8),(38,34),(91,8),(121,24),(157,7),(176,36)):
            self.spark(x,y,3)

    def frostcastle(self):
        self.northernlights()
        self.ledge(4,[(-5,43),(25,62),(58,53),(83,68),(131,58),(149,63),(200,45)])
        for i,(x,top,w) in enumerate(((33,43,10),(67,16,14),(126,16,14),(157,43,10),(96,1,19),(48,31,13),(143,31,13))):
            y=top+27
            self.box(x-w,y,2*w,86-y,3)
            self.box(x,y,w,86-y,4)
            self.poly(7,(x-w-3,y),(x,top),(x+w+3,y))
            self.line(x-w-2,y,x,top,8,4)
            self.box(x-w-3,y,2*w+7,3,8)
            self.arch(x,y+8,4,y+18,8)
        self.arch(96,53,17,83,8)
        self.arch(96,57,13,84,5)
        self.ledge(8,[(-6,71),(36,81),(80,77),(149,78),(198,66)])
        self.steps(96,77,28,5,7,3,8)
        for x,d in ((15,1),(179,-1)):
            self.crystal(x,93,x-13*d,41,9)
            self.crystal(x+8*d,96,x+22*d,58,8)
        self.gleams(0,W,89,H-1,26,(3,4),11,3)

    def cloudpalace(self):
        self.sun(95,23,17)
        for x,y in ((10,36),(47,26),(122,36),(171,18),(82,39)):
            self.cloud(x,y,22)
        for x in range(-3,207,16):
            self.circle(x,self.r(65,72),17,8)
        self.ground(68,8)
        for x in (19,51,141,174):
            self.box(x-9,17,18,57,3)
            self.box(x-8,17,10,57,8)
            self.box(x-3,17,3,57,7)
            self.box(x+6,17,3,57,4)
            for y in (12,68):
                self.box(x-15,y,30,8,7)
                self.box(x-15,y,30,3,8)
        for x in (-5,124):
            self.box(x,0,74,12,8)
            self.box(x,5,74,4,3)
        self.ground(78,3)
        self.box(0,76,W,5,8)
        self.steps(96,60,33,7,7,7,8)
        for x in (0,28,165,190):
            self.circle(x,106,self.r(18,24),8)
        for x in (40,152):
            self.spark(x,40)

    def gianttree(self):
        for x in (3,31,159,187):
            self.box(x,19,6,68,4)
            self.leafy(x,20,24,24,4,5)
        self.ledge(4,[(-6,59),(47,73),(127,79),(200,63)])
        self.poly(5,(8,91),(47,58),(60,0),(136,0),(142,59),(185,92))
        self.poly(3,(16,85),(58,56),(66,0),(112,0),(139,75),(163,90))
        for x in (56,74,115,136):
            d=1 if x>96 else -1
            self.line(x,21,x+6*d,67,4,3)
            self.line(x+6*d,67,x+32*d,83,4,5)
            self.line(x,23,x+32*d,3,5,8)
        for x in range(9,200,24):
            self.leafy(x,self.r(4,9),25,12,4,5)
        for x in range(-9,221,26):
            self.oval(x,self.r(0,4),13,9,5)
            self.box(x-2,self.r(5,9),8,3,4)
        self.ledge(5,[(-3,77),(31,85),(94,88),(155,84),(196,72)])
        self.path(96,84,43,3,7)
        self.arch(96,38,26,86,5)
        self.arch(96,43,20,84,7)
        self.arch(96,49,15,84,4)
        self.circle(96,59,6,8)
        self.circle(105,71,3,8)
        for x in (63,128):
            self.circle(x,37,11,5)
            self.circle(x,37,8,8)
            self.box(x-1,30,3,16,3)
            self.box(x-9,36,18,3,3)
        for x in (25,171):
            self.box(x-1,0,3,37,5)
            self.oval(x,41,8,9,7)
            self.oval(x,42,5,6,8)
            self.box(x-6,32,13,4,5)
        for x,b,h in ((8,100,15),(39,86,8),(157,93,14),(190,84,22)):
            self.mushroom(x,b,h,h-2)

    def dragonslair(self):
        self.ledge(4,[(-4,29),(27,54),(55,42),(90,56),(127,44),(174,49),(200,26)])
        self.ground(78,7)
        for x,y in ((4,21),(27,13),(54,8),(141,11),(158,22),(179,9),(191,33)):
            self.poly(5,(x-23,0),(x+23,0),(x,y+self.r(-2,2)))
        for x,d in ((64,-1),(128,1)):
            self.poly(3,(x,25),(x+d*31,17),(x+d*48,0),(x+d*43,23),(x,48))
            self.line(x+d*10,23,x+d*32,17,7,4)
            self.line(x+d*32,17,x+d*47,2,7,4)
        self.oval(96,42,55,33,3)
        self.oval(96,53,43,20,4)
        self.oval(96,77,48,21,5)
        for x,d in ((71,-1),(121,1)):
            self.poly(5,(x-16*d,42),(x+19*d,24),(x+9*d,46),(x-9*d,47))
            self.line(x-8*d,41,x+10*d,34,8,4)
            self.poly(7,(x+21*d,56),(x+2*d,57),(x+15*d,81))
            self.poly(8,(x+20*d,57),(x+14*d,57),(x+15*d,78))
            for t in range(2):
                self.poly(3,(x-17*d+t*10*d,54),(x-9*d+t*10*d,54),(x-11*d+t*10*d,65))
        for x in (17,175):
            self.box(x-4,33,8,55,7)
            self.line(x-2,32,x-2,88,8,3)
            self.oval(x,88,14,3,8)
        self.ledge(5,[(-5,97),(33,88),(84,78),(97,79),(123,83),(169,91),(200,96)])
        for x,y in ((16,98),(57,93),(131,99),(168,95)):
            self.line(x,y,x+17,y+3,3,3)
        self.gleams(0,W,68,106,26,(8,7),11,2)

    def sheet(self,x,y,s,d):
        corners=[(x-s,y-s//2),(x+s//2,y-s),(x+s,y+s//2),(x-s//2,y+s)]
        corners=[(x+d*(u-x),v) for u,v in corners]
        self.poly(7,*[(u,v+3) for u,v in corners])
        self.poly(8,*corners)
        self.line(x-4*d,y,x+4*d,y-3,3,4)

    def bookworld(self):
        for x,y in ((10,11),(32,39),(58,9),(78,25),(122,12),(143,30),(187,7)):
            self.spark(x,y,self.r(3,5))
        self.circle(98,33,23,4)
        self.circle(98,30,18,3)
        self.spark(96,31,14)
        for x,y,d in ((17,30,1),(50,23,-1),(159,14,1),(173,39,-1),(61,44,1),(134,45,-1)):
            self.sheet(x,y,self.r(7,9),d)
        self.ground(91,4)
        for d in (-1,1):
            self.poly(7,(96,84),(96+d*96,68),(96+d*88,96),(96+d*47,98),(96,107))
            self.poly(3,(96,79),(96+d*89,65),(96+d*82,91),(96+d*48,92),(96,101))
            self.poly(8,(96,68),(96+d*35,56),(96+d*80,53),(96+d*85,83),(96+d*42,83),(96,98))
            for j in range(3):
                self.line(96+d*13,70+8*j,96+d*37,62+8*j,7,4)
                self.line(96+d*37,62+8*j,96+d*68,60+8*j,7,4)
        self.line(96,67,96,102,5,4)

    def gear(self,x,y,r):
        for j in range(10):
            a=math.pi*j/10
            dx=round((r+5)*1.185*math.sin(a))
            dy=round((r+5)*math.cos(a))
            self.line(x-dx,y-dy,x+dx,y+dy,7,4)
        self.circle(x,y,r,7)
        self.circle(x,y,r-4,4)
        self.wheel(x,y,r-5,3,6,None)
        self.circle(x,y,6,7)
        self.circle(x,y,3,5)

    def clockchamber(self):
        self.bricks(0,H,4,5,3,28,14)
        self.chain(8,0,108,7)
        self.chain(180,0,108,7)
        self.gear(11,16,27)
        self.gear(181,23,21)
        self.gear(45,67,18)
        self.gear(155,73,23)
        self.circle(96,49,51,5)
        self.circle(96,49,46,3)
        self.circle(96,49,42,8)
        for j in range(12):
            a=math.pi*j/6
            s=math.sin(a)*1.185
            c=math.cos(a)
            self.line(96+round(s*31),49+round(c*31),96+round(s*38),49+round(c*38),5,4)
        self.line(96,49,114,22,5,5)
        self.line(96,49,76,38,5,6)
        self.circle(96,49,6,4)
        self.gear(18,89,22)
        self.gear(192,99,25)

    def candyland(self):
        self.cloud(36,20,30)
        self.cloud(161,14,21)
        self.ledge(7,[(-4,61),(48,39),(87,57),(135,41),(188,58),(200,51)])
        self.ledge(3,[(-4,67),(37,58),(92,69),(128,58),(197,75)])
        self.ledge(7,[(-5,77),(47,69),(125,83),(199,66)])
        self.path(105,64,52,8,4)
        for x,y,w in ((74,63,35),(122,71,29)):
            self.hut(x,y,w,24,4,8)
            self.box(x-w//2+3,y-16,8,8,7)
            self.circle(x,y-26,4,3)
        for x,y,r in ((16,23,17),(49,35,12),(162,27,21),(185,48,10)):
            self.line(x,y,x,85,5,5)
            self.line(x,y,x,85,8,3)
            self.circle(x,y,r+2,5)
            self.circle(x,y,r,3)
            spiral=[]
            for i in range(1,49):
                a=i/4
                spiral.append((x+round(r*i/42*math.sin(a)),y+round(r*i/50*math.cos(a))))
            self.draw.line(spiral,fill=8,width=4)
        for x in (31,143):
            self.draw.arc((x-10,55,x+10,78),180,360,fill=8,width=7)
            self.box(x+4,66,7,34,8)
            for y in (69,81,93):
                self.line(x+4,y,x+10,y-4,3,5)
        self.gleams(0,W,87,H-1,25,(3,8),8,3)


    def lamppost(self,x,b,h):
        y=b-h
        self.box(x-2,y+12,5,h-12,5)
        self.box(x-4,b-12,9,14,5)
        self.box(x-6,b-4,13,5,5)
        self.box(x-9,y,18,19,5)
        self.box(x-6,y+2,12,13,8)
        self.box(x-1,y-11,3,8,5)
        self.poly(5,(x-12,y+2),(x,y-8),(x+12,y+2))

    def rainytown(self):
        self.skyline([35,29,48,33,49,37,32,43,25,26,33,43,31,44,36],68,3,8)
        for x,d in ((0,1),(191,-1)):
            self.poly(4,(x,0),(x+65*d,33),(x+65*d,67),(x,86))
            self.line(x,1,x+65*d,33,5,7)
            self.line(x,39,x+65*d,53,5,4)
            for j in range(3):
                u=x+(8+20*j)*d
                top=12+j*9
                self.box(u-5,top,11,20-j*4,5)
                self.box(u-3,top+3,7,13-j*4,7)
                self.box(u-5,48+j*3,11,22-j*5,5)
                self.box(u-3,51+j*3,7,13-j*4,8)
            self.line(x,79,x+67*d,65,5,5)
        self.ground(69,4)
        for x in (34,159):
            self.lamppost(x,75,47)
            self.oval(x,90,18,3,3)
            for y,dx,w in ((79,-4,8),(83,-8,14),(89,-11,21),(96,-6,17),(104,-10,15)):
                self.box(x+dx,y,w,2,7 if y%2==0 else 8)
        self.gleams(0,W,74,107,48,(3,5),17,2)
        for x,y in ((9,5),(42,17),(60,5),(83,22),(113,7),(143,17),(160,2),(189,19),
                    (19,32),(58,41),(78,51),(111,38),(144,48),(188,49),(15,66),(164,62)):
            self.line(x,y,x-5,y+self.r(11,15),3,3)
        for x,y in ((18,1),(159,7),(29,27),(176,30),(77,13),(122,22)):
            self.line(x,y,x-5,y+9,8,2)
        self.box(63,91,61,3,5)
        self.box(81,98,22,3,3)

    def chalet(self,x,y,w,h):
        self.box(x-w//2+4,y-h-16,7,18,5)
        self.box(x-w//2+2,y-h-19,11,4,8)
        self.hut(x,y,w,h,4,3)
        self.line(x-w//2-4,y-h+1,x,y-h-w//3,8,5)
        self.line(x,y-h-w//3,x+w//2+4,y-h+1,8,5)
        self.box(x-4,y-h+6,9,h-5,7)
        for d in (-1,1):
            u=x+d*(w//3)
            self.box(u-5,y-h+3,11,12,7)
            self.box(u-3,y-h+5,7,8,8)
            self.box(u-6,y-h+16,12,2,8)
        self.circle(x,y-h-3,4,8)

    def snowyvillage(self):
        self.sun(109,17,11)
        self.circle(115,14,9,0)
        self.ledge(3,[(-4,32),(38,44),(65,33),(115,49),(153,34),(198,46)])
        for x in range(3,W,15):
            self.pine(x,64,self.r(23,34),4,3)
        self.ledge(8,[(-4,60),(41,64),(91,59),(121,66),(199,54)])
        self.chalet(104,64,37,20)
        self.chalet(155,78,52,30)
        self.chalet(38,79,58,31)
        self.ledge(3,[(-5,79),(24,76),(77,86),(121,75),(199,81)])
        self.ledge(8,[(-5,87),(54,81),(102,92),(146,81),(200,88)])
        for x in (0,78,185):
            self.pine(x,90,62 if x!=78 else 35,5,8)
        for x in range(0,63,14):
            self.box(x,89,5,19,4)
            self.box(x-1,86,7,4,8)
        self.box(0,94,66,5,5)
        self.box(0,94,66,2,8)
        self.gleams(0,W,0,58,94,(8,),3,3)
        for x,y in ((5,10),(21,31),(48,5),(66,23),(75,7),(92,43),(116,33),
                    (138,11),(175,18),(185,5),(19,52),(142,53),(87,25)):
            self.circle(x,y,2,8)
        for x,y in ((76,92),(104,99),(153,95),(168,89)):
            self.box(x,y,16,2,3)

    def foggycity(self):
        self.sun(52,22,13)
        self.skyline([29,23,36,27,38,24,31,16,41,25,43,37,28,21,28,19,36],60,7,3,windows=False)
        self.box(0,40,W,7,0)
        self.skyline([16,35,51,44,33,43,47,25,31,42,33,35,26],77,3,7)
        for y,x,w in ((31,3,52),(46,8,101),(42,105,108),(25,103,55),(53,75,90)):
            self.box(x,y,w,5,0)
            self.oval(x+20,y,18,self.r(3,5),0)
        self.ground(60,7)
        self.box(0,68,W,5,0)
        for x in (14,171):
            self.box(x-9,26,18,69,4)
            self.box(x-6,36,12,48,7)
            self.box(x-4,19,9,8,4)
            self.box(x-2,14,4,6,8)
            self.box(x-11,85,22,14,5)
        rim=[(-4,44),(14,32),(37,50),(66,61),(99,65),(130,61),(155,47),(171,32),(196,48)]
        self.draw.line(rim,fill=5,width=3)
        for (x,y),(u,v) in zip(rim,rim[1:]):
            for a in range(x,u,8):
                self.line(a,round(y+(a-x)*(v-y)/(u-x)),a,76,4,2)
        self.box(0,74,W,7,5)
        self.box(0,73,W,3,3)
        for x in range(0,W,20):
            self.box(x,70,5,3,8)
        self.ledge(3,[(-4,89),(39,99),(102,97),(163,95),(197,85)])
        self.box(0,96,W,4,7)
        self.gleams(0,W,92,H-1,47,(4,7),16,2)

    def stormcoast(self):
        for x in range(0,210,27):
            self.oval(x,2,25,self.r(10,16),4)
            self.oval(x-9,3,21,self.r(3,9),5)
        self.poly(8,(51,1),(35,26),(52,24),(27,50),(40,30),(25,32),(41,1))
        self.line(44,16,63,28,8,3)
        self.line(63,28,66,36,8,2)
        self.ledge(4,[(-4,43),(38,57),(83,50),(101,65),(143,47),(181,46),(200,32)])
        self.poly(8,(52,31),(159,18),(159,25))
        self.poly(8,(144,65),(153,20),(167,20),(178,65))
        self.poly(4,(148,47),(151,35),(172,35),(174,47))
        self.box(150,10,20,14,5)
        self.box(154,13,12,10,8)
        self.poly(5,(146,12),(160,1),(174,12))
        self.box(146,23,28,5,5)
        self.ledge(5,[(-4,72),(34,78),(91,76),(128,66),(148,60),(184,60),(197,62)])
        crest=[(-6,49),(0,46),(17,41),(33,45),(42,56),(31,50),(27,56),
              (45,73),(79,78),(113,69),(132,79),(153,83),(169,73),(184,79),(201,77)]
        self.ledge(3,crest,0)
        self.draw.line(crest,fill=8,width=5)
        crest=[(-4,61),(18,69),(39,87),(61,90),(81,83),(105,91),(127,98),
               (145,93),(163,84),(186,94),(197,94)]
        self.ledge(4,crest)
        self.draw.line(crest,fill=7,width=5)
        self.gleams(0,W,77,107,44,(3,7,8),15,2)
        for x,y in ((42,57),(54,64),(20,31),(130,68),(171,64),(182,69),(149,74)):
            self.circle(x,y,2,8)

    def sandstorm(self):
        self.sun(126,22,16)
        self.skyline([34,38,46,34,24,39,34,43,49,26,37,36,31,21,43],63,3,windows=False)
        for x,y,r in ((40,43,15),(91,40,17),(142,34,10)):
            self.oval(x,y,r,r,3)
            self.box(x-2,y-r-9,4,12,3)
        for x,b,h in ((17,73,57),(42,72,32),(96,68,19),(149,78,26),(171,71,61)):
            y=b-h
            self.box(x-9,y,18,h,4)
            self.box(x-3,y,12,h,5)
            self.box(x-12,y,24,6,4)
            self.box(x-11,y-4,5,6,4)
            self.box(x+7,y-4,5,6,4)
            self.box(x-2,y+11,5,10,7)
        self.ledge(4,[(-6,59),(32,54),(96,77),(150,52),(200,51)])
        self.ledge(7,[(-6,54),(22,69),(64,75),(103,66),(147,75),(200,64)])
        self.ledge(3,[(-4,88),(32,72),(68,83),(118,94),(168,77),(200,81)])
        self.ledge(4,[(-4,102),(38,91),(110,99),(157,92),(200,103)])
        for x,y,w in ((-6,14,45),(53,8,62),(84,24,60),(119,43,76),(-9,36,72),(20,50,71),
                      (-3,59,93),(109,63,35),(156,53,55),(9,80,38),(135,82,54),(72,89,43)):
            self.line(x,y,x+w+self.r(-4,4),y-5,7,4)
            self.line(x+23,y+4,x+w,y+2,3,2)
        self.gleams(0,W,15,87,49,(3,7),14,2)

    def rainbowvalley(self):
        for r,c in ((91,7),(84,8),(77,3),(70,4),(63,0)):
            self.oval(96,95,r,round(87*r/91),c)
        for x,y in ((0,25),(32,41),(47,55),(142,47),(162,36),(185,18)):
            self.cloud(x,y,self.r(17,23))
        self.ledge(4,[(-4,53),(31,65),(81,73),(129,58),(154,52),(197,56)])
        self.ledge(3,[(-4,68),(39,61),(84,77),(123,72),(170,79),(197,68)])
        self.ledge(4,[(-4,73),(35,84),(89,89),(141,83),(197,71)])
        for x in (10,37,64,81,119,130,158,180):
            y=78+int(16*math.sin(x/58))+self.r(-1,1)
            self.box(x,y,3,19,5)
            self.circle(x,y,5,7 if x%2==0 else 8)
            self.circle(x,y,2,8 if x%2==0 else 7)
        for x in (6,27,161,193):
            self.pine(x,77,self.r(30,37),5,4)

    def autumnpark(self):
        self.skyline([41,38,49,37,44,36,45,40,45,38,47],68,3,windows=False)
        for x in (2,48,145,192):
            self.box(x-3,25,7,48,4)
            self.leafy(x,28,32,21,3,7)
        self.ledge(4,[(-5,57),(37,66),(92,74),(145,68),(198,57)])
        self.ground(81,7)
        for x,d in ((17,1),(179,-1)):
            self.box(x-7,4,14,87,5)
            self.line(x,44,x+32*d,15,5,8)
            self.line(x,62,x-18*d,34,5,8)
            for j in range(4):
                self.leafy(x+16*j*d,4,29,self.r(14,22),4,3)
                self.oval(x+16*j*d,self.r(-1,4),12,7,3 if j%2 else 7)
                self.line(x+16*j*d,6,x+16*j*d-7,14,3,3)
            self.lamppost(x+31*d,81,45)
        self.box(60,60,76,12,5)
        self.box(62,62,72,7,3)
        self.box(57,75,82,6,5)
        for x in (65,126):self.box(x,65,6,23,5)
        self.box(76,84,35,3,3)
        self.ledge(4,[(-4,94),(37,102),(104,108),(151,103),(198,92)])
        for x,y in ((32,32),(66,27),(84,36),(109,15),(139,38),(165,47),(30,63),(118,50),(184,24),(5,18),(30,10),(160,19),(136,6)):
            self.line(x,y,x+6,y-4,8 if x%3 else 7,3)
        self.gleams(0,W,92,107,49,(3,7,8),9,3)

    def auroracity(self):
        self.northernlights()
        self.ledge(4,[(-4,36),(11,29),(53,57),(68,44),(93,54),(112,42),(148,53),(178,39),(200,45)])
        self.skyline([48,55,35,47,56,42,57,53,45,50,39,49,57,44],78,5,8)
        for x in (6,28,70,132,161,190):
            self.pine(x,77,self.r(20,28),4,3)
        self.box(97,32,11,45,5)
        self.box(92,27,21,6,5)
        self.box(95,28,15,3,8)
        self.box(101,14,3,13,5)
        self.box(101,14,3,3,8)
        self.water(77,4,5)
        self.box(0,77,W,3,3)
        for j,(x,w) in enumerate(((0,30),(32,23),(99,17),(155,39))):
            for y in range(82,107,7):
                self.box(x+self.r(-3,3),y,w-self.r(1,7),3,7 if j!=2 else 8)
