"""Categorical scene distributions, used solely for training.

At the source resolution 0 is an opening for the sky, 1..5 are increasing
depth, 6 a spark, 7 an accent and 8 a lamp. The historical ink collapse
is identical to the Atlas dataset. Geometry, label planes and palettes
for drawing these training samples never enter a font as artwork.
"""
from pathlib import Path
import json
import math
import random
import numpy as np
from PIL import Image, ImageDraw

settings = json.loads(Path(__file__).with_name('settings.json').read_bytes())
extra = list(settings)
W, H = 192, 108
X = np.arange(W)[None, :]
Y = np.arange(H)[:, None]
INKS = np.array([6, 3, 2, 2, 1, 0, 7, 3, 7], np.uint8)

def sky_inks(kind, rng):
    """Use the same three sky bands and automatic sun as the old dataset."""
    if kind == 'stars':
        return np.where(rng.random((H, W)) > .994, 7, 4)
    if kind == 'flat':
        return 6
    sky = np.where(Y < rng.normal(14, 1.3), 4, np.where(Y < rng.normal(30, 1.4), 5, 6))
    if kind == 'none':
        return sky
    if kind != 'default':
        raise ValueError(kind)
    r = (X - 124 - rng.normal(0, 1.5))**2 + (Y - 27 - rng.normal(0, 1))**2
    return np.where(r < rng.uniform(13, 16)**2, 7, sky)

def sample(scene, seed, w=72, h=48, rng=None):
    """Create one 8-ink observation at training resolution."""
    if rng is None:
        rng = np.random.default_rng(seed)
    labels = landscape(scene, seed)
    sky = sky_inks(settings[scene]['sky'], rng)
    colors = np.where(labels == 0, sky, INKS[labels]).astype(np.uint8)
    sy = np.floor((np.arange(3*h).reshape(h, 3)+.5)*H/(h*3)).astype(int)
    sx = np.floor((np.arange(3*w).reshape(w, 3)+.5)*W/(w*3)).astype(int)
    cells = colors[sy[:, :, None, None], sx[None, None, :, :]]
    votes = np.stack([(cells == q).sum((1, 3)) for q in range(8)])
    return np.where(votes[7] >= 3, 7, votes.argmax(0)).astype(np.uint8)

def landscape(scene, seed):
    """Return a (108, 192) uint8 class map for one observation."""
    if scene not in settings:
        raise ValueError(scene)
    field = Field(seed)
    getattr(field, scene)()
    return np.array(field.image, dtype=np.uint8)

class Field:
    """Small discrete drawing vocabulary. Every placement is in source pixels."""
    def __init__(self, seed):
        self.image = Image.new('L', (W, H))
        self.draw = ImageDraw.Draw(self.image)
        self.rnd = random.Random(int(seed))
        self.r = self.rnd.randint
        self.pick = self.rnd.choice

    def box(self, x, y, w, h, c):
        if w > 0 and h > 0:
            self.draw.rectangle((x, y, x+w-1, y+h-1), fill=c)

    def ground(self, y, c):
        self.box(0, y, W, H-y, c)

    def oval(self, x, y, rx, ry, c):
        if rx > 0 and ry > 0:
            self.draw.ellipse((x-rx, y-ry, x+rx, y+ry), fill=c)

    def circle(self, x, y, radius, c):
        self.oval(x, y, round(32*radius/27), radius, c)

    def line(self, x, y, u, v, c=5, n=2):
        self.draw.line((x, y, u, v), fill=c, width=n)

    def poly(self, c, *points):
        self.draw.polygon(points, fill=c)

    def ledge(self, c, points, wobble=1):
        u = [(x+self.r(-wobble, wobble), y+self.r(-wobble, wobble)) for x,y in points]
        self.poly(c, (-6, H), *u, (W+6, H))

    def gleams(self, x0, x1, y0, y1, count=20, colors=(1, 2, 7), width=9, height=1):
        for _ in range(count):
            self.box(self.r(x0, x1), self.r(y0, y1), self.r(2, width), self.r(1, height), self.pick(colors))

    def spark(self, x, y, size=4, c=8):
        self.box(x-size, y-1, 2*size+1, 2, c)
        self.box(x-1, y-size, 2, 2*size+1, c)

    def sun(self, x, y, radius, c=8):
        self.circle(x+self.r(-1,1), y+self.r(-1,1), radius+self.r(-1,1), c)

    def cloud(self, x, y, size=12, c=8):
        x += self.r(-2,2)
        y += self.r(-1,1)
        self.box(x-size, y, size*2, 3, c)
        self.oval(x-3, y, size//2, self.r(3,5), c)
        self.oval(x+4, y, size//3, self.r(2,4), c)
        self.box(x-size-4, y+5, size, 1, c)

    def peaks(self, offset=0, snow=False):
        self.ledge(7, [(-5, 42+offset), (18, 28+offset), (42, 43+offset), (65, 22+offset),
                       (85, 42+offset), (113, 30+offset), (142, 50+offset), (177, 29+offset),
                       (198, 47+offset)])
        self.ledge(3, [(-5, 44+offset), (34, 32+offset), (77, 62+offset), (114, 36+offset),
                       (141, 55+offset), (166, 43+offset), (197, 33+offset)])
        if snow:
            for x,y in ((18,28), (65,22), (114,36), (34,32)):
                y += offset
                self.poly(6, (x-8,y+8), (x,y), (x+11,y+8), (x+4,y+6), (x,y+8), (x-3,y+5))
        self.ledge(4, [(-5,38+offset), (31,52+offset), (66,57+offset), (101,68+offset),
                       (147,53+offset), (174,55+offset), (197,43+offset)])

    def pine(self, x, y, h, c=5, lit=None):
        self.box(x-1, y-h+3, 3, h-2, c)
        for i in range(3):
            rad = max(2, h*(4+i)//23)
            top = y-h+(h//5)*i
            self.poly(c, (x-rad,top+h//2), (x,top), (x+rad,top+h//2))
            if lit is not None:
                self.line(x-rad, top+h//2, x, top, lit, 2)

    def road(self, y=88, lane=8, surface=4, dashes=22):
        # Wheel contact sits just above the dashed lane line. A dark edge
        # under the shoulder stays visible behind light-colored vehicles.
        self.ground(y-4, 5)
        self.box(0, y-3, W, 3, 7)
        self.ground(y, surface)
        for x in range(-4, W, 40):
            self.box(x+self.r(-1, 1), y+9, dashes, 3, lane)
        self.gleams(0, 190, y+3, y+7, 16, (5, 3), 12)
        self.gleams(0, 190, y+14, H-1, 14, (5, 3), 16)

    def highway(self):
        self.sun(151, 17, 13)
        for x,y,size in ((34,8,17), (8,20,11), (108,19,13), (192,13,12)):
            self.cloud(x, y, size)
        self.peaks(3, snow=True)
        self.poly(3, (0,39), (11,36), (6,58), (0,58))
        self.ledge(5, [(-3,61), (27,65), (70,73), (119,75), (160,70), (198,54)])
        for x,y,h in [(1,65,26),(12,70,31),(22,71,14),(39,74,13),(164,72,16),(180,68,34),(190,67,34)]:
            self.pine(x, y, h+self.r(-2,2))
        self.ground(75, 3)
        for x in range(4, W, 20):
            self.box(x, 75, 4, 11, 5)
        self.box(0,77,W,4,5)
        self.box(0,75,W,2,7)
        self.road(89)


    def water(self, y=65, shade=2, deep=4, x=None, shine=6):
        """A still surface with the actual skyline mirrored into narrow ripples."""
        h = min(y, H-y)
        reflected = np.array(self.image, dtype=np.uint8)[y-h:y][::-1]
        reflected = np.take(np.array([shade, shade, shade, shade, deep, deep, shade, deep, shine], 'uint8'), reflected)
        for i in range(0,h,2):
            reflected[i:i+2] = np.roll(reflected[i:i+2], self.r(-4,4), axis=1)
        self.ground(y, shade)
        self.image.paste(Image.fromarray(reflected), (0,y))
        self.box(0, y, W, 2, 1)
        self.gleams(0, W, y+2, H-1, 65, (shade, deep, 1), 17, 2)
        if x is not None:
            for j in range(y+1,H,5):
                w = 15 - (j-y)//4 + self.r(-3,3)
                self.box(x-w+self.r(-4,4), j, max(5,w*2), 2, shine)

    def palm(self, x, bottom, h, c=5, light=4):
        d = 1 if x < W//2 else -1
        u = x+d*round(.16*h)
        y = bottom-h
        self.poly(c, (x-4, bottom), (x+3, bottom), (x+d*2+2, y+h//3), (u+2,y),
                  (u-2, y), (x+d*2-2, y+h//3))
        for side in (-1, 1):
            for dx,dy,bend in [(20,-9,11), (32,2,10), (24,16,9), (9,24,6)]:
                k = min(1.15, h/61)
                v = u+side*(round(k*dx)+self.r(-2,2))
                z = y+round(k*dy)+self.r(-2,2)
                a = u+(v-u)*.62; b = y+(z-y)*.42-bend*k
                self.poly(c, (u,y+2), (a,b-1), (v,z), (a,b+5*k))
                self.line(u,y-1,round(a),round(b),light,max(1,round(k*2)))
                self.line(round(a),round(b+2),round(a+(v-a)/2),round(b+7),c,2)
        self.oval(u, y, max(2,h//13), max(2,h//15), c)

    def skyline(self, tops, bottom, c, light=8, windows=True, x0=0):
        width = math.ceil((W-x0)/len(tops))
        for i,height in enumerate(tops):
            top = height+self.r(-1,1)
            x = x0+i*width
            self.box(x, top, width, bottom-top, c)
            if i%3==0:
                self.box(x+width//4, top-4, width//2, 5, c)
            if i%5==1:
                self.box(x+width//2, top-10, 2, 12, c)
                self.box(x+width//2, top-11, 2, 2, light)
            if windows:
                for v in range(top+4, bottom-2, 8):
                    for u in range(x+3, x+width-3, 6):
                        if (u//6+v//8+i)%3 and self.r(0,7):
                            self.box(u, v, 3, 3, light)

    def checker(self, x, y, width, height, s=7, a=5, b=8):
        self.box(x,y,width,height,a)
        for j in range(0,height,s):
            for i in range(j//s%2*s,width,2*s):
                self.box(x+i,y+j,min(s,width-i),min(s,height-j),b)

    def arch(self, x, top, rx, bottom, c):
        self.oval(x, top+rx, rx, rx, c)
        self.box(x-rx, top+rx, 2*rx+1, bottom-top-rx+1, c)

    def arrow(self, x, y, direction=1, c=7):
        for dx in (0,8):
            u=x+direction*dx
            self.line(u,y,u+direction*6,y+7,c,3)
            self.line(u+direction*6,y+7,u,y+14,c,3)

    def racetrack(self):
        self.cloud(45, 12, 14)
        self.cloud(143, 19, 18)
        self.ledge(3, [(-4,40),(22,30),(97,51),(170,38),(196,41)])
        self.ground(48, 4)
        for y in (47, 57, 67):
            self.box(0,y,W,3,5)
            for x in range(-4,W,6):
                shade = (6, 7, 2, 6, 2)[(x//6+y//10)%5]
                self.box(x+self.r(-1,1),y+4,4,self.r(2,4),shade)
        for x in (12,172):
            self.box(x,13,7,71,5)
            self.box(x,14,2,67,3)
        self.box(14,8,162,17,5)
        self.checker(17,9,158,14)
        self.box(68,6,56,23,5)
        for x in (76,89,102,115):
            self.circle(x,17,4,7)
        self.road(88)
        for x in range(-6,W,26):
            self.box(x,74,13,11,7)
            self.box(x+13,74,13,11,8)
        self.box(0,85,W,3,5)

    def downtown(self):
        self.skyline([33,22,44,38,28,37,15,28,40,32,29,35], 80, 3, windows=False)
        self.skyline([15,38,25,66,47,61,35,29,16], 84, 4, 7)
        self.box(0,59,W,23,5)
        for x in range(-9, W, 27):
            self.box(x,62,22,13,3)
            self.box(x,62,13,13,1)
            self.box(x,58,22,4,7)
        self.box(0,81,W,5,2)
        for x,d in [(5,1),(186,-1)]:
            self.line(x,83,x,22,5,4)
            self.line(x,23,x+18*d,23,5,4)
            u=x+18*d
            self.box(u-8,14,17,36,5)
            for i,c in enumerate((7,4,8)):
                self.circle(u,20+11*i,4,c)
        self.road(87, lane=7)
        for x in [0,13,26,159,172,185]:
            self.box(x,88,8,20,8)

    def tunnel(self):
        self.ground(0,5)
        for i,(rx,top,c) in enumerate([(110,-21,4),(102,-13,5),(95,-6,4),(87,3,3),
                                      (76,9,5),(69,16,4),(59,24,3),(53,30,4),
                                      (45,36,5),(38,39,3),(31,44,0)]):
            # The horizontal and vertical radii differ at the tunnel mouth.
            self.oval(96,65,rx,65-top,c)
            self.box(96-rx,65,rx*2+1,29,c)
        for x in (-14,174):
            for i in range(4):
                self.box(x+8*i,42+7*i,7,8,7)
        for x in (28,164):
            u=96+(x-96)//2
            self.line(x,1,u,40,8,4)
            self.line(x,2,u,41,8,self.r(2,3))
        for x in (6,169):
            self.arrow(x,66)
        for x in range(0,W,12):
            self.box(x,83,5,3,8)
        self.road(89,lane=7)

    def coastline(self):
        self.cloud(50,10,18)
        self.cloud(185,27,20)
        self.ledge(1,[(-5,55),(15,44),(51,58),(105,50),(149,60),(192,46)])
        self.ledge(4,[(-5,36),(19,41),(30,55),(61,64),(137,63),(172,47),(201,40)])
        for x in (9,17,32,169,186):
            self.pine(x,53,self.r(15,22))
        self.water(57,shade=1,deep=3,x=122)
        self.poly(5, (-2,48),(28,56),(49,68),(54,77),(-1,83))
        self.poly(5, (198,49),(155,60),(140,72),(146,82),(198,88))
        self.poly(8, (148,57),(153,21),(161,21),(166,57))
        self.box(151,33,12,6,4)
        self.box(149,20,16,4,5)
        self.box(152,14,11,6,8)
        self.poly(5, (148,14),(158,6),(166,14))
        for x in range(1,W,14):
            self.box(x,76,4,11,4)
        self.box(0,76,W,3,8)
        self.road(89)

    def boulevard(self):
        self.sun(95,39,34)
        for y in range(21,72,9):
            self.box(54,y,83,3+(y-21)//18,0)
        self.skyline([47,30,40,39,58,66,67,53,41,23,34,50],82,3,1)
        self.skyline([64,53,62,71,78,63,57,54],82,4,7)
        self.ground(78,5)
        for x,h in [(37,43),(153,40),(8,57),(186,61)]:
            self.palm(x,81,h+self.r(-1,1))
        self.road(87, lane=7, surface=5)
        self.box(0,87,W,2,1)
        for x in range(0,200,20):
            self.line(x,90,x-22,107,4,1)

    def badlands(self):
        self.sun(40,21,14)
        self.cloud(103,11,17)
        self.ledge(7,[(-5,45),(39,34),(117,52),(189,39),(199,43)])
        for x,y,width in [(21,28,13),(70,40,19),(148,17,11),(169,29,5)]:
            y+=self.r(-1,1)
            self.poly(3,(x-width-14,73),(x-width,48),(x-width+2,y),(x+width,y),
                      (x+width+3,55),(x+width+17,75))
            self.box(x-width,y,width+width+2,4,4)
            self.box(x+2,y+5,width-2,33,4)
            self.box(x-width,y+12,width*2,3,7)
        self.ledge(4,[(-5,51),(31,64),(85,69),(172,70),(199,61)])
        self.ground(80,3)
        for x,y,h,d in [(54,78,24,1),(180,82,51,-1),(12,83,45,1)]:
            self.line(x,y,x,y-h,5,6)
            for sign in (d,-d):
                z=y-h//2+sign*3
                self.line(x,z,x+sign*10,z,5,5)
                self.line(x+sign*10,z,x+sign*10,z-12,5,5)
        self.ground(89,7)
        self.gleams(0,W,92,104,92,(3,4,5),13,2)
        for x in range(3,W,28):
            self.box(x,94,15,2,3)
            self.box(x+14,103,18,2,3)

    def viaduct(self):
        self.peaks(11)
        for x in range(0,W,11):
            self.pine(x,89,self.r(12,24),4)
        self.water(80,shade=2,deep=4)
        for x in range(-4,202,38):
            self.box(x-3,44,12,50,5)
            self.box(x-3,48,4,42,3)
            self.box(x-5,85,16,7,5)
            self.box(x-5,85,16,3,7)
            for i in range(12):
                self.box(x+6,52+i,11-i,1,5)
                self.box(x+24+i,52+i,12-i,1,5)
        self.box(0,44,W,9,5)
        self.box(0,44,W,2,7)
        for x in (55,87,119,151):
            self.box(x,29,30,15,4)
            self.box(x,28,30,4,5)
            for j in (4,12,20):
                self.box(x+j,34,5,5,8)
        self.box(17,34,39,10,5)
        self.box(40,23,14,17,5)
        self.box(46,27,5,5,8)
        self.box(22,25,6,10,5)
        self.box(20,23,10,4,5)
        for i in range(8):
            self.oval(25+i*10,max(6,18-4*i),9,self.r(4,6),8)


    def fish(self, x, y, size=11, side=1, c=5):
        self.oval(x,y,size,size//2,c)
        tail = x-side*size
        self.poly(c,(tail+side*4,y),(tail-side*size*.55,y-size//2),(tail-side*size*.55,y+size//2))
        if size >= 9:
            self.box(x+side*(size//2)-1,y-2,2,2,8)
            self.poly(c,(x-size//2,y-size//3),(x+size//4,y-size*.72),(x+size//4,y))

    def coral(self, x, y, h, c=7):
        width = max(3, h//9)
        self.line(x,y,x,y-h,c,width)
        for side in (-1,1):
            z=y-h//3+side*4
            u=x+side*(h//3)
            self.line(x,z,u,z-7,c,width)
            self.line(u,z-6,u,z-h//2,c,width)
            self.line(u,z-12,u+side*6,z-16,c,max(2,width-1))
            self.box(u+side*6-1,z-20,2,5,c)

    def seabed(self):
        self.ledge(3,[(-4,53),(19,59),(55,77),(77,78),(130,68),(162,55),(196,43)])
        for x in (2,9,16,28,34,149,161,179,190):
            h=self.r(36,62)
            for j in range(h):
                self.box(x+int(3*math.cos(j/6)),79-j,4,1,4)
        self.ledge(4,[(-4,65),(30,76),(89,89),(162,76),(196,69)])
        self.ledge(5,[(-4,80),(42,91),(104,103),(136,96),(196,74)])
        for x,y in ((6,80),(42,91),(144,92),(180,74)):
            self.coral(x,y,(33 if x in (6,180) else 22)+self.r(-2,2))
        for x,y in ((25,50),(33,44),(153,54),(161,41),(171,21),(144,30),(68,22),(71,11)):
            u=x+self.r(-1,1)
            self.circle(u,y,3,8)
            self.circle(u,y,2,1)
        self.gleams(0,W,90,106,60,(4,3,1),5,2)

    def reef(self):
        for x in range(17,250,36):
            self.poly(3,(x,0),(x+8,0),(x-20,32),(x-34,32))
        self.seabed()
        for x,y,r,d in ((33,17,12,1),(57,30,7,1),(83,52,16,-1),(144,17,11,-1),(122,34,6,-1)):
            self.fish(x+self.r(-1,1),y+self.r(-1,1),r,d)
        for x,y in ((37,20),(145,17),(84,52)):
            self.line(x-3,y-5,x,y+3,7,3)

    def hut(self, x, y, width, h, wood=4, roof=7):
        self.box(x-width//2,y-h,width,h,wood)
        self.box(x-width//2,y-h,width//3,h,2)
        self.box(x-2,y-h+5,max(5,width//4),h-5,5)
        self.poly(roof,(x-width//2-5,y-h+2),(x,y-h-width//3),(x+width//2+5,y-h+2))
        self.line(x-width//2-5,y-h+2,x,y-h-width//3,6,2)
        self.box(x-width//2-3,y,width+6,4,5)

    def lagoon(self):
        self.cloud(55,12,21)
        self.cloud(168,18,15)
        self.ledge(1,[(-5,56),(39,52),(60,41),(77,38),(93,50),(136,59),(196,35)])
        self.ledge(3,[(-5,47),(32,57),(77,61),(126,63),(163,52),(196,42)])
        for x,b,h in [(55,62,23),(105,61,17),(155,56,26)]:
            self.palm(x,b,h,4,3)
        self.water(58,1,3,x=124)
        for x,y,w in ((46,64,23),(74,63,20),(146,63,31)):
            self.hut(x,y,w,w//2,4,7)
            for u in (x-w//2+2,x+w//2-4):
                self.box(u,y,4,12,5)
                self.box(u-2,y+11,8,2,8)
        self.ledge(7,[(-4,81),(38,95),(113,109),(159,100),(198,83)])
        self.ledge(5,[(-4,85),(34,97),(131,112),(169,100),(198,87)])
        for x in (4,181):
            self.palm(x,93,self.r(61,64))

    def leafy(self,x,y,w,h,c,lit=None):
        self.oval(x,y,w,h,c)
        for a in (-.88,-.48,.1,.6,.96):
            self.oval(round(x+a*w),y-h//6+self.r(-2,2),int(w*.45),int(h*.71),c)
        if lit is not None:
            self.oval(x+w//4,y-h*2//3,w//2,h//4,lit)

    def rainforest(self):
        self.sun(110,29,14)
        self.ledge(1,[(-6,11),(35,30),(73,54),(110,47),(179,19),(196,25)])
        for x in range(-3,205,14):
            self.leafy(x, 56-round(31*math.cos(x/62)**2),12,16,2)
        self.ground(61,3)
        for x in (26,42,129,153):
            self.box(x,43,13,38,1)
            self.box(x+1,44,4,34,8)
            self.box(x+8,44,2,20,8)
            self.oval(x+4,80,14,5,8)
        self.water(79,3,4,x=96)
        for x in range(-5,204,18):
            h=int(9+13*math.cos(x/55)**2)
            self.leafy(x,0,17,h,4)
            self.box(x+3,h//2,2,self.r(18,34),4)
        for x,d in [(3,1),(190,-1)]:
            self.poly(5,(x-6,0),(x+6,0),(x+d*13,56),(x+d*4,85),(x+d*25,99),(x-d*15,108))
            self.line(x,42,x+d*25,19,5,6)
            for u,z in ((19,92),(40,102),(67,112)):
                self.leafy(x+d*u,z,19,18,5,1)
                self.palm(x+d*u,z,self.r(25,32),4,1)
        for x,y in ((16,48),(59,79),(158,63),(177,42)):
            self.spark(x,y,3)

    def terraces(self):
        self.sun(43,20,15)
        self.ledge(1,[(-4,59),(36,35),(92,50),(154,24),(202,52)])
        self.ledge(3,[(-6,36),(19,41),(94,52),(143,45),(188,34),(200,37)])
        self.hut(148,45,20,10)
        for x in (141,166,175):
            self.pine(x,45,17)
        for i in range(6):
            pts=[]
            for x in range(-8,W+14,5):
                y=round(46+10*i+10*math.cos(.038*x+i*.47)+5*math.sin(.075*x-i*.2))
                pts.append((x,y+self.r(-1,1)))
            self.poly(4,(-5,H),*pts,(W+5,H))
            self.draw.line(pts,fill=1,width=4)
            self.draw.line([(x,y+3) for x,y in pts],fill=3,width=3)
        self.palm(7,87,61)
        self.palm(181,78,48)

    def fjord(self):
        self.sun(101,19,12)
        self.peaks(5,snow=True)
        self.ledge(3,[(-6,14),(24,8),(51,39),(60,53),(104,65),(132,51),(149,27),(173,22),(201,5)])
        self.ledge(4,[(-6,18),(16,15),(20,45),(53,64),(104,73),(155,56),(167,38),(173,35),(201,21)])
        for x,y in ((18,11),(41,26),(177,19)):
            self.box(x,y,4,55-y,1)
            self.box(x,y,2,28,6)
        self.water(67,3,4,x=101)
        for x,y,h in ((5,85,49),(18,88,31),(26,92,26),(188,91,57),(173,96,32),(160,98,24)):
            self.pine(x,y,h+self.r(-2,2),5,1)
        self.ledge(5,[(-5,74),(47,99),(96,112),(134,105),(197,82)])
        self.poly(8,(76,78),(89,61),(89,78))
        self.poly(7,(91,65),(99,78),(91,78))
        self.poly(5,(72,80),(103,80),(99,84),(76,84))

    def aquarium(self):
        self.seabed()
        for x,y,n,d in ((21,33,10,1),(120,50,18,-1),(66,46,12,1),(169,47,9,-1)):
            self.fish(x+self.r(-2,2),y,n,d)
        # A broad ray overhead, viewed from the floor of a glass corridor.
        self.poly(5, (26,17),(68,23),(82,12),(102,15),(119,8),(114,15),(151,28),
                  (112,26),(93,35),(78,30),(57,39),(64,28))
        self.line(37,25,3,34,5,3)
        self.line(27,16,47,21,1,3)
        self.ground(86,5)
        for x in (0,44,144,190):
            self.line(x+2,5,x+2,90,4,6)
            self.line(x,7,x,85,5,3)
        self.box(0,0,W,6,5)
        self.box(0,82,W,3,1)
        self.box(0,96,W,3,4)
        for x in (8,38,149,178):
            self.box(x,91,8,3,8)

    def glacier(self):
        for i in range(5):
            points=[(x,round(14+i*6+9*math.sin(.04*x+i*.5))) for x in range(-5,203,4)]
            self.draw.line(points,fill=(4,3,1,3,1)[i],width=self.r(3,5))
        self.ledge(3,[(-5,34),(18,23),(46,51),(98,42),(144,56),(172,28),(199,35)])
        self.ledge(1,[(-5,47),(21,45),(44,63),(96,53),(163,61),(186,35),(200,36)])
        for x,y,w in [(31,28,41),(81,57,33),(147,33,30),(181,44,17)]:
            y+=self.r(-1,1)
            self.poly(6,(x-w,75),(x-11,y),(x+6,y-6),(x+w,74))
            self.poly(3,(x-6,76),(x+5,y-5),(x+w,75))
            self.poly(4,(x+w//2,74),(x+w//2-2,y+17),(x+w,74))
        self.water(72,3,4)
        for x,y,w in ((21,85,17),(135,92,27),(61,102,33),(184,80,21)):
            self.oval(x,y+3,w,4,5)
            self.oval(x,y,w,self.r(2,4),8)
        for x,y in ((38,8),(87,23),(158,10)):
            self.spark(x,y,4)

    def onsen(self):
        self.sun(140,23,17)
        self.ledge(7,[(-5,41),(46,25),(90,44),(157,37),(199,53)])
        for x in range(-2,199,7):
            self.pine(x,63,self.r(16,35),3)
        self.ground(56,4)
        for x in range(0,W,12):
            self.oval(x,61,self.r(8,15),self.r(4,9),5)
        self.water(65,1,3,x=143)
        for x in (5,16,29,171,182,189):
            self.box(x,0,5,70,5)
            for j in range(3):
                self.box(x-2,12+j*21,9,3,4)
                self.line(x,32+j*12,x+self.r(8,18),18+j*12,4,4)
        for x in range(0,W,16):
            self.oval(x,101,self.r(11,20),self.r(8,12),5)
            self.oval(x,96,10,4,3)
        for x in (53,88,137):
            points=[(round(x+5*math.sin(.25*y)),y+self.r(-1,1)) for y in range(45,77,3)]
            self.draw.line(points,fill=8,width=4)
            self.oval(x,77,11,2,8)


    def steps(self, x, y, w, rows, height=4, dark=4, lit=7):
        for i in range(rows):
            width=w//2+i*4
            self.box(x-width,y+i*height,width*2,height,dark)
            self.box(x-width,y+i*height,width*2,2,lit)

    def path(self, x, y, w, c=7, edge=2):
        self.poly(c,(x-8,y),(x+8,y),(x+w,H),(x-w,H))
        self.line(x-8,y,x-w,H,edge,3)
        self.line(x+8,y,x+w,H,edge,3)

    def colosseum(self):
        self.cloud(45,14,24)
        self.ledge(3,[(-4,48),(76,63),(131,57),(202,40)])
        self.ground(84,7)
        for row in range(3):
            # The broken top and widening arches identify the arena.
            y=65-23*row
            for i,x in enumerate(range(-7,205,20)):
                top=y+int(5*math.cos(.04*x-.7))+self.r(-1,1)
                if row==2 and i>5:continue
                if row==1 and i==8:top+=6
                self.box(x-11,top,22,27,3)
                self.box(x-9,top+1,2,22,7)
                self.arch(x,top+6,6,top+22,5 if not (x>112 and row==1) else 4)
                self.box(x-10,top,21,4,4)
                self.box(x-10,top,21,2,7)
        self.ledge(4,[(-5,84),(66,91),(184,87),(199,85)])
        self.ledge(1,[(-5,90),(88,96),(201,89)])
        self.gleams(0,W,93,106,55,(2,4),14,2)
        for x in (8,183):
            self.box(x,38,3,58,5)
            self.poly(7,(x+2,39),(x+16,43),(x+2,49))

    def acropolis(self):
        self.cloud(32,10,15)
        self.ledge(3,[(-4,64),(31,51),(81,65),(170,54),(204,61)])
        self.ledge(4,[(-6,78),(52,65),(142,73),(206,78)])
        self.box(43,38,99,36,4)
        for x in range(30,161,18):
            self.box(x,33,10,44,7)
            self.box(x,37,5,38,8)
            self.box(x-2,35,14,4,8)
            self.box(x-2,70,14,5,8)
        self.steps(98,74,150,3,5,3,6)
        self.poly(8,(18,33),(95,8),(177,33))
        self.poly(3,(37,30),(95,13),(159,30))
        self.poly(7,(49,30),(95,17),(148,30))
        self.box(24,32,146,6,8)
        self.box(24,36,146,2,3)
        for x in (8,20,174,187):
            self.oval(x,69,5,self.r(19,25),5)
        self.ledge(5,[(-4,79),(26,87),(64,89),(132,94),(198,82)])
        self.gleams(0,W,92,107,36,(2,4),13,2)

    def wheel(self,x,y,r,c,spokes=8,glow=1):
        rx=round(r*32/27)
        self.draw.ellipse((x-rx,y-r,x+rx,y+r),outline=c,width=3)
        for i in range(spokes):
            angle=math.tau*i/spokes
            u=x+round(rx*math.sin(angle))
            v=y+round(r*math.cos(angle))
            self.line(x,y,u,v,c,2)
            if glow is not None:
                self.circle(u,v,3,glow)
        self.circle(x,y,4,c)

    def basilica(self):
        self.sun(152,21,17)
        self.box(0,63,W,40,3)
        self.poly(4,(29,49),(96,13),(163,49),(163,89),(29,89))
        self.poly(5,(48,43),(96,17),(144,43),(144,89),(48,89))
        self.line(95,8,95,25,5,4)
        self.line(90,13,101,13,5,3)
        self.circle(96,44,15,1)
        self.wheel(96,44,15,3,8,8)
        self.circle(96,44,6,8)
        for x in (33,159):
            self.box(x-19,30,39,56,4)
            self.box(x-12,25,24,59,5)
            self.poly(5,(x-16,29),(x,1),(x+16,29))
            self.box(x-17,28,34,3,7)
            self.arch(x,35,6,53,1)
            self.box(x,34,2,22,5)
            self.box(x-15,55,30,3,7)
            self.arch(x,63,7,82,8)
        self.arch(96,64,11,84,7)
        self.box(95,63,3,21,5)
        self.ground(84,4)
        self.steps(96,84,151,4,5,5,3)
        for x in (3,8,179,186):
            self.pine(x,99,self.r(23,36))

    def pagoda(self,x,b,w,levels):
        for i in range(levels):
            half=w//2-3*i
            y=b-11*i
            self.box(x-half+5,y-10,2*half-9,11,4)
            self.box(x-half+8,y-7,2*half-15,4,8)
            self.poly(5,(x-half-3,y-13),(x-half+2,y-10),(x,y-17),
                      (x+half-2,y-10),(x+half+3,y-13),(x+half-1,y-6),(x-half+2,y-6))
            self.box(x-half+1,y-8,2*half,2,7)
        self.line(x,y-14,x,y-24,5,2)

    def shrine(self):
        self.sun(112,31,21)
        self.ledge(7,[(-3,47),(36,40),(88,52),(162,34),(198,44)])
        self.ledge(3,[(-6,51),(53,48),(91,65),(197,39)])
        self.pagoda(43,70,42,4)
        for x in (6,15,66,157,173,189):
            self.pine(x,76,self.r(14,34))
        self.ground(69,4)
        self.water(74,2,4,x=118)
        for x,d in ((90,-1),(145,1)):
            self.line(x,40,x+2*d,87,5,9)
            self.line(x-2,40,x-2+2*d,85,7,4)
            self.box(x-6,78,12,9,5)
            self.box(x-9,88,20,2,8)
        self.box(77,37,81,6,5)
        self.box(76,50,80,4,5)
        self.box(84,44,66,4,7)
        self.box(114,37,7,14,5)
        self.poly(5,(69,28),(90,34),(145,34),(166,28),(158,39),(81,39))
        for x,d in ((0,1),(191,-1)):
            self.line(x,84,x+d*15,28,5,10)
            self.line(x,42,x+d*62,13,5,6)
            for j in range(4):
                self.leafy(x+d*19*j,6+self.r(0,6),14,10,1,8)

    def watchtower(self,x,y,w=18):
        self.poly(4,(x-w,y),(x+w,y),(x+w-4,y-24),(x-w+4,y-24))
        self.box(x-w+3,y-27,2*w-6,5,7)
        self.box(x-w+5,y-20,2*w-12,11,3)
        self.arch(x,y-20,4,y-8,5)
        for d in (-1,0,1):
            self.box(x-2+8*d,y-32,5,7,4)
        self.box(x,y-43,2,14,5)
        self.poly(7,(x+1,y-43),(x+15,y-39),(x+1,y-34))

    def greatwall(self):
        self.peaks(4)
        self.ledge(3,[(-5,49),(39,33),(108,69),(152,45),(196,47)])
        self.ledge(4,[(-5,67),(59,50),(91,71),(158,59),(199,70)])
        self.watchtower(37,51,15)
        self.watchtower(147,63,18)
        wall=[(22,47),(44,47),(83,67),(120,56),(151,55),(154,66),(110,80),(79,106),(62,111)]
        self.draw.line(wall,fill=5,width=16,joint='curve')
        self.draw.line(wall,fill=7,width=10,joint='curve')
        self.draw.line(wall,fill=8,width=3,joint='curve')
        for i in range(1,len(wall)):
            (x,y),(u,v)=wall[i-1],wall[i]
            n=max(2,round(math.hypot(u-x,v-y)/9))
            for k in range(n):
                self.box(x+(u-x)*k//n,y-10+(v-y)*k//n,4,7,5)
        for x in (4,14,31,47,140,158,174,186,192):
            self.pine(x,108,self.r(23,40),5,1)

    def dome(self,x,y,r,c=8,side=7):
        self.oval(x,y,r,r,c)
        self.poly(side,(x+1,y-r),(x+r,y-3),(x+r,y+2),(x+r//2,y))
        self.line(x,y-r-6,x,y-r,c,2)
        self.circle(x,y-r-7,2,c)

    def awning(self,x,y,w):
        self.box(x,y,w,9,7)
        for i in range(0,w,9):
            c=8 if i//9%2 else 7
            self.box(x+i,y,9,11,c)
            self.oval(x+i+4,y+11,4,4,c)
        self.box(x,y+14,4,26,5)
        self.box(x+w-3,y+14,4,26,5)

    def bazaar(self):
        self.sun(146,26,17)
        self.skyline([31,35,47,51,42,36,39,47],79,3,windows=False)
        self.box(54,39,64,40,4)
        self.dome(86,40,21,4,3)
        for x,y in ((43,27),(123,17)):
            self.box(x,y,8,47,4)
            self.box(x-3,y+3,14,4,5)
            self.poly(4,(x-2,y),(x+4,y-13),(x+10,y))
        self.ground(69,3)
        self.path(97,70,67,7,4)
        for x in (-3,131):
            self.box(x,47,64,38,5)
            self.awning(x,39,63)
            self.box(x,76,64,13,4)
            for i in range(4):
                self.oval(x+8+15*i,72,self.r(6,8),6,7 if i%2 else 3)
                self.box(x+4+15*i,69,4,2,8)
        for d in (-1,1):
            self.line(96+d*96,2,96+d*8,22,5,2)
            for i in range(5):
                x=96+d*(90-16*i)
                y=4+i*4
                self.poly(7 if i%2 else 4,(x-6,y),(x+5,y),(x,y+12))

    def palace(self):
        self.ledge(7,[(-5,61),(38,42),(129,63),(196,35)])
        self.box(47,41,99,30,8)
        self.dome(96,37,22)
        self.box(71,36,50,35,8)
        self.arch(96,43,10,70,4)
        self.box(90,51,12,19,3)
        for x in (27,55,137,165):
            y=23 if x in (27,165) else 37
            self.box(x-5,y,10,71-y,8)
            self.box(x+2,y,3,71-y,7)
            self.dome(x,y,6)
            for j in (y+1,y+13):
                self.box(x-8,j,16,3,4)
        for x in (65,78,113,126):
            self.arch(x,50,3,61,3)
        for x in (3,14,178,188):
            self.pine(x,74,self.r(34,42))
        self.steps(96,66,154,2)
        self.water(74,3,4,x=96)

    def oldtown(self):
        self.sun(103,33,15)
        self.skyline([40,39,55,42,58,35,48,53],80,3,1)
        self.ground(75,4)
        self.path(96,75,54,3,7)
        for y in range(79,106,7):
            span=(y-72)*2
            self.box(96-span,y,2*span,2,4)
        for x,d in ((64,-1),(129,1),(28,-1),(164,1)):
            h=(37 if abs(x-96)<53 else 56)+self.r(-1,1)
            y=82-h
            self.box(x-20,y,40,h,4)
            self.box(x-18,y,36,h,7)
            self.poly(5,(x-25,y),(x,y-23),(x+25,y))
            self.poly(7,(x-14,y),(x,y-14),(x+14,y))
            self.line(x-18,y,x+18,y+22,4,3)
            self.line(x+18,y,x-18,y+22,4,3)
            self.box(x-23,y,46,4,5)
            self.box(x-21,y+21,42,4,5)
            self.arch(x,62,7,82,5)
            for dx in (-12,7):
                self.box(x+dx,y+7,7,10,5)
                self.box(x+dx+2,y+9,3,6,8)
            if h>45:
                self.box(x-18,53,36,3,5)
                self.box(x-10,56,20,4,8)
            self.box(x-22,82,44,5,5)
        for x in (9,178):
            self.box(x,46,3,45,5)
            self.box(x-3,43,10,15,5)
            self.box(x,46,5,9,8)


    def bricks(self, y0, y1, brick=4, seam=5, lit=3, width=24, height=12):
        for y in range(y0,y1,height):
            offset = width//2 if (y-y0)//height%2 else 0
            self.box(0,y,W,height,seam)
            for x in range(-offset,W,width):
                self.box(x,y,width-2,height-2,brick)
                self.box(x+2,y+1,self.r(4,width-4),2,lit)

    def tiles(self, y, c=4, seam=5, edge=3):
        self.ground(y,c)
        for dy in (5,15,28,47):
            self.box(0,y+dy,W,2,seam)
        for x in range(-96,290,32):
            self.line(96+(x-96)//2,y,x,H,seam,2)
        self.box(0,y,W,3,edge)

    def torch(self,x,y):
        self.box(x-3,y,6,19,5)
        self.box(x-6,y-3,12,7,5)
        self.oval(x,y-8,9,8,7)
        self.poly(7, (x-6,y-8),(x-6,y-15),(x-2,y-12),(x+3,y-22+self.r(-3,2)), (x+6,y-6))
        self.oval(x,y-7,4,6,8)

    def chain(self,x,y,length,c=5):
        for j in range(0,length,10):
            self.draw.ellipse((x-4,y+j,x+4,y+j+9),outline=c,width=2)
            self.box(x-1,y+j+6,3,7,c)

    def dungeon(self):
        self.bricks(0,83)
        self.arch(96,9,46,87,3)
        self.arch(96,16,39,87,5)
        self.arch(96,21,32,86,4)
        self.arch(96,28,26,85,5)
        for x in range(68,127,11):
            self.box(x,35,4,50,4)
            self.box(x,39,1,42,2)
        self.box(66,51,61,5,4)
        self.box(80,47,14,14,7)
        self.line(87,51,87,58,5,4)
        for x in (50,142):
            self.box(x-7,42,14,43,3)
            self.box(x-9,40,18,8,5)
            self.box(x,50,6,32,4)
            self.box(x-10,75,20,9,5)
        for x in (21,170):
            self.torch(x,51)
        for x in (7,37,151,182):
            self.chain(x,-5,self.r(18,25))
        self.tiles(83)
        self.oval(35,96,21,4,2)
        self.oval(147,93,27,3,2)
        self.gleams(8,171,88,103,32,(1,3),8)
        for x in (20,165):
            self.box(x-3,94,8,2,8)
            self.box(x+7,97,6,2,7)

    def throneroom(self):
        self.ground(0,4)
        self.tiles(77)
        for x in (21,68,124,171):
            self.arch(x,6,13,62,5)
            self.arch(x,10,10,57,0)
            self.box(x-1,8,3,51,5)
            self.box(x-11,35,23,3,5)
        for x in (45,147):
            self.box(x-8,0,16,80,3)
            self.box(x-7,0,4,73,7)
            self.box(x-11,65,22,14,5)
            self.box(x-11,64,22,4,7)
        for x in (4,96,187):
            self.box(x-8,0,17,31,3)
            self.poly(3,(x-8,30),(x+8,30),(x,39))
            self.poly(7,(x-6,16),(x,10),(x+6,16),(x,23))
        self.steps(96,71,87,4,4,5,7)
        self.poly(3, (75,71),(117,71),(155,H),(37,H))
        self.line(76,72,42,H,7,3)
        self.line(116,72,150,H,7,3)
        self.poly(7,(75,69),(75,31),(86,41),(96,28),(106,41),(117,31),(117,69))
        self.arch(96,39,14,68,5)
        self.arch(96,44,10,65,3)
        self.box(73,58,46,10,7)
        self.box(80,59,32,6,3)
        for x in (16,176):
            self.torch(x,69+self.r(-1,1))
        self.gleams(0,180,88,105,21,(3,4),8,2)

    def mushroom(self,x,bottom,h,r):
        y=bottom-h
        self.poly(3,(x-7,bottom),(x-3,y),(x+4,y),(x+6,bottom))
        self.box(x-2,y,3,h,8)
        self.oval(x,y,r,5,8)
        self.oval(x,y-5,r,r//2+1,7)
        self.box(x-r,y-6,2*r+1,6,7)
        for u,v in ((-.55,-.33),(.21,-.48),(.62,-.21)):
            self.circle(x+round(u*r),y-3+round(v*r),max(1,r//8),8)

    def enchantedforest(self):
        self.sun(93,35,18)
        for x in (5,13,29,48,64,136,152,168,183,191):
            u=x+self.r(-4,4)
            self.line(x,0,u,100,3,6)
            self.line(u,51,x+self.r(-18,18),26,3,4)
        for x in range(0,202,18):
            self.leafy(x,0,18,self.r(8,25),4)
        for x,d in ((3,1),(188,-1)):
            self.line(x,96,x+d*14,0,5,13)
            self.line(x,56,x+d*49,16,5,8)
            self.line(x+d*24,37,x+d*27,9,5,6)
            self.box(x+d*62,0,2,37,4)
            self.oval(x+d*62,37,3,4,8)
        self.ledge(4,[(-5,66),(36,72),(88,84),(129,76),(198,58)])
        self.ledge(5,[(-5,88),(67,100),(146,91),(201,79)])
        for x,b,h,r in ((31,82,34,22),(53,91,20,14),(163,79,46,20),(146,91,24,14),(180,99,20,14)):
            self.mushroom(x,b,h+self.r(-1,1),r)
        for x,y in ((37,22),(10,73),(112,60),(148,42),(76,72),(119,20),(175,56),(53,62)):
            self.spark(x,y,self.r(2,4))
        self.gleams(4,189,82,104,50,(7,8),4,2)

    def crystal(self,x,y,u,v,r,c=1,lit=8):
        dx=round((u-x)*.27)
        dy=round((v-y)*.27)
        self.poly(c,(x-r,y),(u-r-dx,v-dy),(u,v),(u+r-dx,v-dy),(x+r,y))
        self.poly(3,(x,y),(u,v),(u+r-dx,v-dy),(x+r,y))
        self.poly(lit,(u-r-dx,v-dy),(u,v),(u+1,v-dy),(u-dx,v-dy+5))
        self.line(x-r,y,u-r-dx,v-dy,lit,2)
        self.line(x,y,u,v,4,2)

    def crystalcavern(self):
        self.ledge(4,[(-5,15),(20,40),(68,57),(97,65),(150,30),(197,24)])
        for x in range(-10,W+19,16):
            h=self.r(8,18)+round(40*abs((x-95)/96)**4)
            self.poly(5,(x-15,0),(x+15,0),(x,h))
        for x,y,u,v in ((18,82,40,18),(47,80,63,46),(167,83,149,20),(148,85,129,48),
                        (187,81,177,31),(7,87,11,32)):
            self.crystal(x,y,u,v+self.r(-1,1),12)
        self.water(81,3,4,x=32)
        self.ledge(5,[(-4,72),(35,93),(66,105),(130,110),(162,91),(198,77)])
        for x,y,u,v in ((18,93,34,60),(181,91,171,52),(167,106,146,68),(42,108,53,82)):
            self.crystal(x,y,u,v,8)
        for x,y in ((48,37),(88,28),(128,68),(139,34),(70,58)):
            self.spark(x,y,4)

    def skyisle(self,x,y,r,h):
        self.poly(4,(x-r,y),(x+r,y),(x+r*.55,y+h*.53),(x+4,y+h),
                  (x-4,y+h*.81),(x-r*.65,y+h*.63))
        self.poly(3,(x-r+5,y),(x-2,y),(x+1,y+h*.79),(x-r*.67,y+h*.46))
        for i in range(6):
            self.box(x+self.r(-r+4,r-3),y,3,self.r(6,h-4),4)
        self.oval(x,y,r,5,7)
        self.box(x-r//2,y+1,r,3,1)
        self.line(x+r//3,y+3,x+r//3,y+h+12,8,3)

    def floatingislands(self):
        for x,y,r in ((12,26,16),(84,24,22),(168,14,22),(5,99,31),(151,101,38)):
            self.cloud(x,y,r)
        self.skyisle(33,48,32,34)
        self.watchtower(32,45,14)
        self.skyisle(163,62,27,25)
        self.hut(165,58,22,15)
        self.pine(151,59,26)
        self.skyisle(92,79,29,27)
        for x in (78,87,104):
            self.pine(x,77,self.r(18,31))
        self.skyisle(121,51,13,15)
        self.cloud(37,102,37)
        for x,y in ((66,58),(136,74),(64,9)):
            self.line(x,y,x+6,y+4,4)
            self.line(x+6,y+4,x+12,y,4)

    def netherworld(self):
        self.sun(110,28,16)
        for x in range(0,214,21):
            y=self.r(15,35)
            self.poly(3,(x-22,66),(x-8,y+17),(x,y),(x+6,y+23),(x+24,65))
        self.ledge(4,[(-4,31),(24,51),(53,60),(78,54),(139,52),(174,34),(196,17)])
        self.ground(66,7)
        self.gleams(0,190,63,106,90,(8,3),14,2)
        for x,y in ((43,81),(82,71),(113,77),(71,98),(143,67)):
            self.box(x+self.r(-2,2),y,17,2,8)
            self.box(x-5,y+3,11,2,3)
        for x,d in ((5,1),(187,-1)):
            self.poly(5,(x-d*8,0),(x+d*58,0),(x+d*33,11),(x+d*23,31),(x+d*12,42),
                      (x+d*27,71),(x+d*44,92),(x+d*65,H),(x-d*8,H))
            self.poly(7,(x+d*17,37),(x+d*28,56),(x+d*26,71))
            self.chain(x+d*51,-4,35)
            self.circle(x+d*51,38,5,5)
            self.box(x+d*51-2,35,4,7,8)
        for x in range(15,210,46):
            self.poly(4,(x-20,96),(x-5,86),(x+14,86),(x+23,96))
            self.oval(x,87,14,3,5)
        self.ledge(5,[(-5,76),(45,94),(101,110),(135,100),(198,81)])

    def portal(self):
        self.ledge(4,[(-5,59),(31,49),(57,57),(107,68),(152,52),(197,60)])
        self.circle(96,48,42,4)
        self.circle(96,48,38,5)
        self.circle(96,48,31,8)
        self.circle(96,48,28,1)
        self.circle(96,48,23,3)
        self.circle(96,48,19,4)
        self.circle(96,48,14,5)
        for i in range(16):
            a=math.tau*i/16
            self.circle(96+round(42*math.cos(a)),48+round(35*math.sin(a)),2,8)
        for x in (15,38,154,177):
            y=(11 if x in (15,177) else 30)+self.r(-2,2)
            self.poly(5,(x-10,85),(x-7,y+8),(x,y),(x+8,y+9),(x+10,84))
            self.box(x+1,y+9,4,67-y,4)
            self.poly(8,(x-4,y+21),(x,y+14),(x+4,y+21),(x,y+29))
        self.tiles(84)
        self.steps(96,81,84,4,6,5,1)
        for x,y in ((52,17),(99,36),(35,21),(167,53),(82,56)):
            self.spark(x,y,3)

    def treasurevault(self):
        self.bricks(0,81,4,5,3,28)
        self.circle(96,50,48,5)
        self.circle(96,50,42,7)
        self.circle(96,50,38,4)
        self.circle(96,50,30,3)
        self.wheel(96,50,21,5,6,7)
        self.circle(96,50,8,7)
        for x in (7,163):
            self.box(x,0,20,68,5)
            self.box(x+3,0,4,66,3)
        for y in (29,56):
            self.box(39,y,25,11,5)
            self.box(42,y+2,20,3,3)
        self.ground(76,4)
        for center,h in ((21,48),(164,57),(46,76),(117,90)):
            for j in range(0,H-h,6):
                span=9+j*7//5
                self.box(center-span,h+j,span*2,6,3)
                for x in range(center-span,center+span-4,11):
                    self.box(x,h+j,9,4,7)
                    self.box(x+1,h+j,self.r(2,6),2,8)
        for x,y in ((12,70),(33,50),(150,66),(176,62),(89,99)):
            self.spark(x,y,5)


    def cabinet(self,x,y,w,h,accent):
        self.box(x,y,w,h,5)
        self.box(x+2,y+3,w-4,8,accent)
        self.box(x+7,y+5,w-15,3,4)
        self.box(x+3,y+15,w-6,h//3,3)
        self.box(x+5,y+18,w-10,h//3-5,4)
        b=y+18+h//3
        for i in range(3):
            self.box(x+7+6*i,b-self.r(9,13),3,3,accent)
        self.box(x+8,b-7,w-16,2,7)
        self.poly(3,(x+2,b),(x+w-2,b),(x+w+2,b+9),(x-2,b+9))
        self.box(x-2,b+8,w+4,4,accent)
        self.box(x+7,b-1,3,8,5)
        self.circle(x+8,b-1,3,7)
        self.box(x+w-11,b+3,5,3,8)
        self.box(x+w//2-4,y+h-18,8,10,4)
        self.box(x+w//2-2,y+h-16,4,3,7)

    def arcadehall(self):
        self.ground(0,4)
        self.tiles(78)
        self.box(0,0,W,12,5)
        for x in (0,44,137,181):
            self.box(x,8,25,3,7)
        # Neon sign with a small original eight-pixel mascot.
        self.box(72,4,48,27,5)
        self.box(75,7,42,21,3)
        self.box(78,10,36,15,5)
        for dx,dy,w in [(0,0,3),(18,0,3),(3,3,15),(0,6,21),(0,9,3),(18,9,3),(5,9,11)]:
            self.box(86+dx,11+dy,w,3,8)
        self.box(90,15,3,4,5)
        self.box(99,15,3,4,5)
        for x in (69,98):
            self.cabinet(x,36,25,48,3)
        for x in (37,125):
            self.cabinet(x,28,30,61,7)
        for x in (-3,160):
            self.cabinet(x,16,36,79,8)
        for x in (2,155):
            self.box(x,99,28,2,8)
            self.box(x+15,103,12,2,3)
        self.gleams(0,W,91,105,36,(7,3),6,2)

    def window(self,x,y,w,h,night=False):
        self.box(x-5,y-4,w+10,h+9,5)
        self.box(x,y,w,h,0)
        if night:
            self.sun(x+w*2//3,y+13,8)
            self.oval(x+w*2//3-5,y+9,8,7,0)
            for _ in range(16):
                self.box(x+self.r(2,w-3),y+self.r(2,h-8),2,2,8)
            for u in range(x,x+w-6,8):
                z=self.r(5,14)
                self.box(u,y+h-z,8,z,4)
                self.box(u+2,y+h-z+3,3,2,8)
        self.box(x+w//2-2,y,4,h,5)
        self.box(x,y+h//2,w,3,5)
        self.box(x-6,y+h+2,w+12,4,7)

    def bedroom(self):
        self.ground(0,3)
        self.tiles(81)
        self.box(0,0,W,5,4)
        self.window(91,10,70,48,night=True)
        for x in (76,165):
            self.box(x,6,11,62,4)
            self.box(x+2,5,3,61,7)
        self.box(9,14,28,24,7)
        self.box(12,17,22,18,4)
        self.poly(3,(13,33),(25,22),(32,33))
        self.circle(19,23,3,8)
        self.box(9,44,9,46,5)
        self.box(12,68,108,20,5)
        self.box(104,60,10,34,5)
        self.oval(35,60,18,8,8)
        self.oval(54,61,12,7,8)
        self.box(15,65,94,12,7)
        self.box(52,59,54,21,4)
        self.box(54,59,52,4,7)
        for x in (55,77,100):
            self.box(x,63,4,17,3)
        self.box(136,67,42,24,5)
        self.box(139,71,36,12,3)
        self.box(150,75,12,3,7)
        self.box(169,36,5,34,5)
        self.oval(171,42,13,10,8)
        self.box(158,43,27,4,7)
        self.oval(95,98,45,7,7)
        self.oval(95,98,34,4,3)

    def workshop(self):
        self.bricks(0,84,4,5,3)
        self.tiles(80)
        self.box(8,12,94,42,5)
        self.box(11,15,88,36,3)
        for x in range(15,99,7):
            for y in range(18,49,7):
                self.box(x,y,2,2,4)
        # Large wrench, hammer and two screwdrivers on the tool board.
        self.line(24,46,32,29,5,6)
        self.circle(34,25,7,5)
        self.box(32,17,7,9,3)
        self.box(54,22,5,23,5)
        self.box(46,19,21,8,5)
        self.box(46,19,21,2,8)
        self.box(23,22,4,7,8)
        for x in (77,89):
            self.box(x-1,18,3,24,4)
            self.box(x-3,33,7,14,7)
        for y in (20,40,59):
            self.box(120,y,72,5,5)
            for x in (122,140,157,174):
                height=self.r(9,15)
                self.box(x,y-height,13,height,3)
                self.box(x,y-height,13,3,7)
                if x in (122,157):self.box(x+4,y-height+5,5,3,8)
        self.box(3,61,183,9,5)
        self.box(1,59,188,4,7)
        self.box(7,70,57,16,4)
        self.box(120,70,65,16,4)
        for x in (8,52,124,176):
            self.box(x,66,9,27,5)
        for x in (19,34,143):
            self.box(x,74,10,3,7)
        self.box(107,0,3,17,5)
        self.poly(5,(95,21),(102,12),(114,12),(123,21))
        self.box(98,21,22,5,8)
        self.oval(98,96,29,5,4)
        self.gleams(0,184,86,102,30,(3,4,5),10,2)

    def bathroom(self):
        self.ground(0,3)
        for y in range(0,91,14):
            self.box(0,y,W,2,4)
            for x in range(0,W,17):
                self.box(x,y,2,14,4)
        self.window(112,10,53,39)
        self.oval(49,27,22,21,5)
        self.oval(49,27,19,18,1)
        self.line(33,37,52,14,8,4)
        self.line(43,39,63,15,8,2)
        self.checker(0,84,W,24,12,4,1)
        self.line(17,72,17,23,5,4)
        self.line(16,24,31,24,5,4)
        self.oval(31,26,7,4,5)
        self.box(32,70,7,24,5)
        self.box(132,70,7,24,5)
        self.poly(8,(17,63),(152,63),(141,84),(130,90),(44,90),(32,85))
        self.box(17,66,137,8,3)
        self.box(41,80,72,4,1)
        self.box(12,59,145,7,8)
        for x in range(18,148,9):
            self.circle(x,59-self.r(1,5),self.r(5,8),8)
        for x,y in ((22,41),(38,53),(73,40),(83,25),(167,37)):
            self.circle(x,y,5,8)
            self.circle(x,y,3,1)
        self.box(170,54,13,24,7)
        self.box(173,48,7,10,5)
        self.box(169,47,12,3,5)
        self.oval(76,53,9,5,7)
        self.circle(84,47,5,7)
        self.box(87,48,6,3,5)

    def museum(self):
        self.ground(0,3)
        self.tiles(82)
        for x in (9,40,151,182):
            self.box(x-5,9,10,71,4)
            self.box(x-5,10,4,70,1)
            self.box(x-9,75,18,9,4)
            self.box(x-10,10,20,6,7)
        self.box(0,0,W,10,5)
        for x in (28,84,148):
            self.box(x,0,3,15,5)
            self.oval(x,14,6,4,5)
            self.box(x-4,16,9,3,8)
        for x in (22,137):
            self.box(x,65,32,11,5)
            self.box(x-5,63,41,4,1)
        # Mounted long-tailed dinosaur skeleton.
        self.line(68,41,68,76,4,3)
        self.line(128,33,128,78,4,3)
        self.box(45,74,101,6,5)
        spine=[(15,52),(30,56),(51,47),(70,35),(92,32),(112,37),(130,41),(145,33),(158,28)]
        self.draw.line(spine,fill=8,width=4)
        self.poly(8,(151,20),(173,20),(183,28),(183,35),(158,35),(147,30))
        self.oval(160,26,4,3,4)
        self.box(164,37,17,2,8)
        for x,y in ((72,35),(82,33),(92,31),(102,33),(112,37)):
            self.line(x,y,x-3,y+10,8,3)
            self.line(x-3,y+10,x+3,y+16,8,3)
        for x,y,d in ((65,38,-1),(117,40,1)):
            self.line(x,y,x+d*13,54,8,4)
            self.line(x+d*13,54,x+d*6,68,8,4)
            self.line(x+d*6,68,x+d*6+12,69,8,3)
        for x in range(15,190,39):
            self.line(x,72,x,94,5,3)
            self.circle(x,73,3,7)
            self.line(x,77,x+35,79,4,2)
        self.gleams(0,W,87,107,27,(3,5),10,2)

    def concert(self):
        self.ground(0,5)
        self.tiles(82,3)
        for x in (10,180):
            self.box(x-10,38,22,49,4)
            for y in (50,73):
                self.circle(x,y,8,7)
                self.circle(x,y,5,5)
        for x,d in ((24,1),(72,1),(120,-1),(168,-1)):
            self.poly(3 if x in (24,168) else 4,(x,10),(x+61*d,76),(x+95*d,76),(x+6*d,10))
            self.line(x,12,x+d*74,74,1,4)
        self.box(0,0,W,11,4)
        for x in range(0,W,24):
            self.line(x,0,x+12,10,5,3)
            self.line(x+12,10,x+24,0,5,3)
            self.oval(x,13,6,4,8 if x%48 else 7)
        self.circle(96,40,17,8)
        self.poly(5,(90,48),(90,32),(106,40))
        for x in range(0,192,8):
            self.box(x,69-self.r(0,7),5,self.r(11,24),7)
        self.ground(92,5)
        for i,x in enumerate(range(2,202,15)):
            y=85+self.r(-2,4)
            self.circle(x,y,6,5)
            self.box(x-7,y+5,14,17,5)
            if i%2:
                self.line(x,y+7,x-9,y-12,5,4)
                self.line(x,y+7,x+8,y-9,5,4)
                self.line(x+9,y-9,x+8,y-18,8,3)

    def theater(self):
        self.ground(0,5)
        self.box(22,14,148,62,4)
        self.box(26,16,140,58,0)
        self.ledge(3,[(-5,48),(42,39),(67,58),(121,41),(146,54),(187,39),(201,57)])
        self.sun(126,34,14)
        self.ledge(4,[(-5,60),(58,53),(98,69),(148,57),(198,52)])
        for x,d in ((0,1),(191,-1)):
            self.poly(3,(x,0),(x+d*59,0),(x+d*35,35),(x+d*20,48),(x+d*37,77),(x,79))
            for i in (2,14):
                self.line(x+d*(20+i),0,x+d*i,48,4,6)
                self.line(x+d*i,48,x+d*(i+11),73,4,6)
            self.line(x,49,x+d*22,49,7,5)
        for x in range(0,W+31,31):
            self.oval(x,2,24,self.r(9,13),3)
        self.ground(75,5)
        for y in (84,102):
            for x in range(6 if y==84 else -7,211,27):
                self.oval(x,y,11,8,3)
                self.box(x-11,y,23,10,4)
                self.box(x-7,y-6,14,3,7)

    def subway(self):
        self.ground(0,4)
        self.arch(96,3,65,92,5)
        self.arch(96,10,57,89,3)
        self.arch(96,15,49,89,5)
        for x,d in ((0,1),(191,-1)):
            for i in range(5):
                self.line(x+d*i*9,0,x+d*(25+i*8),33,3,2)
            self.line(x,9,x+d*40,30,8,5)
            self.line(x,40,x+d*42,46,7,4)
            self.line(x,84,x+d*55,70,7,4)
        self.tiles(78)
        self.poly(5,(53,76),(139,76),(166,H),(27,H))
        for x,d in ((55,-1),(137,1)):
            self.line(x,76,x+d*31,H,7,5)
        self.draw.rounded_rectangle((53,25,139,89),radius=14,fill=3)
        self.box(56,42,80,27,0)
        self.box(92,41,7,34,4)
        self.box(71,29,51,9,5)
        for i in range(6):
            self.box(76+7*i,32,self.r(3,5),3,7)
        self.box(53,67,87,9,7)
        for x in (66,126):
            self.circle(x,76,8,5)
            self.circle(x,76,4,8)
        self.box(68,85,56,7,5)
        for x in (8,173):
            self.box(x,34,11,56,5)
            self.box(x+2,40,5,45,3)
            self.box(x-3,30,17,8,7)
        self.gleams(0,W,92,107,28,(4,3),7)
        self.gleams(59,122,45,63,11,(3,1),5,2)


    def spaceport(self):
        self.sun(155,33,16)
        self.skyline([44,56,65,53,67,58,43,55,50],86,3,1)
        self.ground(78,5)
        for x in (34,126):
            self.box(x,13,6,73,5)
            self.box(x+18,13,6,73,5)
            self.box(x-3,9,29,7,4)
            self.box(x+6,3,8,6,7)
            for j in range(13,76,15):
                self.line(x,j,x+20,j+14,5,3)
                self.line(x,j+15,x+18,j,5,3)
                self.box(x+1,j,22,3,4)
        for y in (21,59):
            self.box(56,y,80,6,5)
            for x in range(61,134,12):
                self.box(x,y+1,7,3,7)
        self.poly(8,(82,68),(83,24),(96,3),(109,24),(110,68))
        self.poly(7,(83,24),(96,3),(109,24))
        self.box(102,24,7,43,7)
        self.circle(96,35,7,4)
        self.circle(96,35,4,5)
        self.poly(7,(74,75),(74,57),(83,44),(83,68))
        self.poly(7,(118,75),(118,57),(108,44),(108,68))
        self.box(88,67,16,5,5)
        self.poly(8,(90,72),(102,72),(96,108))
        for x in range(-4,W+13,13):
            y=93-round(9*math.sin(x/25)**2)
            self.oval(x,y,self.r(9,17),self.r(5,11),1)
            self.oval(x,y+8,15,self.r(5,10),3)
        self.box(0,99,192,9,5)
        for x in range(0,W,19):self.box(x+3,102,7,3,8)

    def orbit(self):
        self.oval(91,139,148,102,8)
        self.oval(91,142,148,101,7)
        self.oval(91,147,144,102,3)
        for x,y in ((33,68),(46,60),(73,63),(126,58),(151,60),(143,71)):
            self.leafy(x,y,11,6,1)
        self.cloud(74,54,17)
        self.cloud(103,70,23)
        for x,d in ((0,1),(191,-1)):
            self.poly(5,(x,0),(x+d*44,0),(x+d*14,31),(x+d*14,65),(x+d*50,93),(x,93))
            self.poly(4,(x,0),(x+d*33,0),(x+d*6,29),(x+d*6,67),(x+d*31,83),(x,83))
            self.line(x+d*27,0,x+d*6,24,8,4)
            self.line(x+d*27,82,x+d*7,67,7,3)
            self.line(x+d*29,15,x+d*46,82,5,5)
        self.box(0,0,W,8,5)
        self.box(55,4,78,6,4)
        self.box(71,6,46,2,8)
        self.ground(80,5)
        for x in range(3,W,31):
            self.box(x,84,25,14,4)
            self.box(x+3,87,10,4,7)
            for i in range(2):
                self.box(x+16,87+4*i,self.r(3,6),2,8)
        for x,y in ((63,18),(96,29),(147,20)):
            self.spark(x,y,3)

    def neondistrict(self):
        self.skyline([11,34,27,46,38,27,52,34,26,43,33,12],77,3,7)
        self.skyline([26,12,41,51,72,63,43,7,18],79,4,7)
        for x,y,d in ((4,22,1),(48,27,1),(140,34,-1),(172,10,-1)):
            self.box(x,y,18,44,5)
            self.box(x+1,y+1,14,42,8 if d==1 else 7)
            for row in range(3):
                yp=y+4+13*row
                self.box(x+4,yp,8,9,5)
                self.box(x+5,yp+3,5,3,7 if d==1 else 8)
        for x in (25,46,149,173):
            self.box(x,59,5,25,5)
            self.box(x-6,56,16,4,8)
        self.water(78,4,5)
        for x in (9,57,136,175):
            for y in (82,86,91,97,104):
                self.box(x+self.r(-3,3),y,self.r(6,18),2,8 if x<90 else 7)
        self.ground(106,5)
        for x,y in ((12,4),(66,12),(105,37),(156,8),(93,59),(123,7)):
            self.line(x,y,x-5,y+11,1,2)

    def carnival(self):
        self.ledge(3,[(-5,61),(45,55),(104,63),(199,52)])
        self.line(47,41,25,88,5,5)
        self.line(47,41,68,88,5,5)
        self.wheel(47,40,31,5,12,8)
        self.wheel(47,40,24,7,8,None)
        self.circle(47,40,6,8)
        self.circle(47,40,3,7)
        self.ground(84,4)
        for x,y,w in ((112,67,24),(155,49,33)):
            self.box(x-w,y,w*2,87-y,7)
            for u in range(x-w+6,x+w-5,15):
                self.box(u,y,7,86-y,8)
            self.poly(8,(x-w-5,y),(x,y-w),(x+w+5,y))
            for u in (x-w,x-7,x+w-11):
                self.poly(7,(x,y-w),(u,y),(u+11,y))
            self.line(x,y-w-7,x,y-w,5)
            self.poly(7,(x,y-w-10),(x+14,y-w-4),(x,y-w))
            self.arch(x,y+8,7,86,5)
        self.box(0,83,W,5,5)
        for x in range(0,W,11):
            self.circle(x,85,2,8)
        self.path(122,88,28,7,3)
        for x in (12,43,74,165,187):self.box(x-3,92,6,10,5)
        self.gleams(0,W,91,105,29,(1,5),6,2)

    def windfarm(self):
        self.cloud(79,17,18)
        self.cloud(187,29,22)
        self.ledge(3,[(-6,48),(37,60),(75,52),(120,63),(172,47),(201,51)])
        self.ground(66,4)
        for x,y,r in ((37,31,27),(154,46,19)):
            self.poly(8,(x-r*.65,71),(x-6,y),(x+6,y),(x+r*.65,71))
            self.poly(3,(x+1,71),(x+2,y),(x+6,y),(x+r*.65,71))
            self.poly(5,(x-11,y+5),(x,y-7),(x+12,y+5))
            self.arch(x,56,4,71,5)
            for a,b in ((-1,-1),(-1,1),(1,1),(1,-1)):
                span=round(.81*r)
                self.line(x,y,x+a*span,y+b*span,5,3)
                self.line(x+a*span//2,y+b*span//2,x+a*span,y+b*span,5,7)
            self.circle(x,y,4,7)
        for i in range(-3,5):
            x=96+i*20
            self.line(x,68,x+i*27,H,1 if i%2 else 3,10)
            for j in range(3):
                self.oval(x+i*9*j,75+j*12,8,3,7 if i%2 else 8)
        self.gleams(0,W,77,107,48,(3,1),6,2)
        for x in (3,10,184,190):
            self.pine(x,77,self.r(18,31))

    def vineyard(self):
        self.cloud(33,14,19)
        self.ledge(3,[(-6,32),(33,42),(71,50),(139,33),(196,51)])
        self.ledge(4,[(-7,64),(36,56),(87,63),(107,67),(154,46),(198,42)])
        self.hut(48,55,37,17,3,5)
        self.box(59,28,12,26,5)
        self.poly(7,(54,29),(65,21),(77,29))
        self.box(62,32,5,8,8)
        self.ledge(3,[(-4,74),(41,58),(104,68),(157,52),(199,65)])
        for x,y in ((9,59),(24,57),(86,64),(145,53),(168,54),(187,58)):
            self.oval(x,y-17,5,self.r(15,21),5)
            self.box(x-1,y-5,3,8,5)
        for i in range(-6,8):
            x=96+14*i
            y=66+round(7*math.sin(x/47))
            self.poly(4,(x,y),(x+6,y),(x+25*i+15,H),(x+25*i-3,H))
            self.line(x,y,x+25*i,H,1,4)
        self.path(81,71,21,7,5)

    def sailboat(self,x,b,w):
        mast=b-53
        self.line(x,mast,x,b,5,3)
        self.poly(8,(x-3,mast+4),(x-w//2,b-12),(x-3,b-12))
        self.poly(1,(x+4,mast+12),(x+w//2,b-12),(x+4,b-12))
        self.poly(5,(x-w//2-3,b-10),(x+w//2+3,b-10),(x+w//2-6,b),(x-w//2+5,b))
        self.box(x-w//2,b-9,w,3,7)
        self.poly(7,(x,mast),(x+16,mast+4),(x,mast+8))

    def seaport(self):
        self.sun(115,24,14)
        self.ledge(3,[(-5,47),(64,56),(98,61),(172,44),(203,51)])
        for x,y in ((7,49),(133,63),(153,56),(181,48)):
            self.hut(x,70,22,70-y,4,7)
        self.sailboat(57,68,59)
        self.sailboat(112,75,32)
        self.water(72,3,4,x=116)
        self.box(0,92,W,7,5)
        self.box(0,92,W,3,7)
        for x in range(3,W,18):
            self.box(x,86,6,24,5)
            self.box(x,86,6,3,7)
        self.line(12,12,12,90,5,4)
        self.line(12,17,48,90,5,2)
        self.line(182,8,182,92,5,4)
        self.line(182,19,152,91,5,2)

    def orchard(self):
        self.ledge(3,[(-5,55),(42,58),(95,43),(161,55),(199,47)])
        self.ground(68,3)
        self.path(96,69,55,6,4)
        for x,y,r in ((62,70,14),(129,67,13),(16,87,24),(164,83,23)):
            u=y-2*r
            self.oval(x,y,r+3,4,4)
            self.box(x-4,u,9,2*r,5)
            self.line(x,y-r,x-r,u,5,5)
            self.line(x,y-r,x+r,u+4,5,5)
            self.leafy(x,u,r,r,4,2)
            self.leafy(x,u-r//3,r-1,r-3,2)
            for dx,dy in ((-.73,-.2),(-.24,-.78),(.13,.17),(.67,-.41)):
                a=x+round(r*dx)+self.r(-1,1)
                b=u+round(r*dy)+self.r(-1,1)
                self.circle(a,b,4,7)
                self.box(a-1,b-3,2,2,8)
        for start in (0,133):
            self.box(start,86,62,5,8)
            self.box(start,98,62,5,8)
            for x in range(start+4,start+63,18):
                self.box(x,80,5,28,8)
