"""Scene distribution for Atlas. Draw categorical training samples from
first principles. No full rendering survives in the compiled codebook.
Label 0 exposes the sky. 1-5 correspond to increasing levels of depth
and contrast. 6 is a highlight, 7 is a saturated accent and 8 is light.
"""
import numpy as np
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).resolve().parents[1]/'vista'))
from scenery import landscape as classic
W,H,TW,TH=192,108,24,27
X=np.arange(W);Y=np.arange(H)[:,None]
subjects='''mountains city castle islands desert forest beach ocean meadow snow
space moon mars underwater jungle volcano canyon cave lake swamp park garden
village farm road temple ruins pyramids bridge harbor cabin camp waterfall
savanna graveyard room kitchen library lab stage street cafe school factory
airport station stadium sky'''.split()
def landscape(scene,seed):
    r=np.random.default_rng(seed)
    def rn(a,b):return int(r.integers(a,b+1))
    if scene in subjects[:5]:
        ink=[0,1,1,6,1,2,6,3,4,5,8,2,3,8,7]
        field=classic(scene if scene!='desert' else 'dunes',seed)
        return np.asarray(ink,'uint8')[field]
    a=np.zeros((H,W),np.uint8)
    def box(x,y,w,h,c):
        if x<W and x+w>0 and y<H and y+h>0 and w>0 and h>0:
            a[max(0,y):y+h,max(0,x):x+w]=c
    def line(x,y,u,v,c):
        n=max(abs(x-u),abs(y-v))+1
        ax=np.rint(np.linspace(x,u,n)).astype(int)
        ay=np.rint(np.linspace(y,v,n)).astype(int)
        ok=(ax>=0)&(ay>=0)&(ax<W)&(ay<H)
        a[ay[ok],ax[ok]]=c
    def oval(x,y,w,h,c):
        if w<1 or h<1:return
        for i in range(-h,h+1):
            rad=round(w*(1-(i/h)**2)**.5)
            box(x-rad,y+i,2*rad+1,1,c)
    def profile(y,mag,shift=0,rough=1):
        base=y+np.sin((X+shift)*.042)*mag+np.cos(X*.081+shift*.1)*mag*.39
        return np.rint(base+r.uniform(-rough,rough,W)).astype(int)
    def ground(y,col):
        if np.isscalar(y):a[int(y):]=col
        else:a[Y>=y]=col
    def noise(count,yr,colors,wr=4,hr=1,xr=(0,191)):
        xx=r.integers(xr[0],xr[1]+1,count);yy=r.integers(yr[0],yr[1]+1,count)
        if wr==hr==1:
            a[yy,xx]=r.choice(colors,count)
            return
        for x,y,c,w,h in zip(xx,yy,r.choice(colors,count),r.integers(1,wr+1,count),r.integers(1,hr+1,count)):
            box(x,y,w,h,c)
    def clouds():
        for i in range(rn(5,11)):
            x=rn(-5,173);y=rn(4,39);w=rn(8,30)
            for j in range(5):box(x+rn(-6,3),y+rn(-1,2),rn(5,w),1,1)
            box(x,y+3,rn(5,w),1,6)
    def pines(x,b,h,c=4,glint=0):
        box(x,b-h,1,h+2,c)
        for j in range(1,h-1):
            rad=int((j/h)*h*.27*(.6+(j%max(1,h//5))/max(2,h//4)))
            box(x-rad,b-h+j,2*rad+1,1,c)
            if glint and rad>1:
                box(x-rad,b-h+j,max(1,rad//2),1,glint)
    def tree(x,b,h,c=4,leaf=3,wide=1):
        w=max(1,h//9)
        box(x-w//2,b-h,w,h,c);box(x-w//2,b-h,1,h,2)
        for d in [-1,1]:
            line(x,b-h//2,x+d*h//4,b-h*4//5,c)
        for j in range(11):
            xx=x+rn(-h,h)*wide//3;yy=b-h*4//5+rn(-h,h)//5
            rad=rn(max(1,h//8),max(2,h//4))
            oval(xx,yy,rad,rad*4//5,leaf)
            if h>=20:
                box(xx-rad//2,yy-rad*3//4,rad,rn(1,3),7 if leaf==3 else 2)
    def palm(x,b,h,c=5):
        sign=1 if x<96 else -1
        for j in range(h):
            lx=x+sign*int(h*.12*(j/h)**2)
            box(lx,b-j,3,1,c)
            if j%4==0:box(lx+1,b-j,2,1,3)
        for d in [-1,1]:
            for dy in [-9,-2,4,11]:
                m=rn(11,23)
                for j in range(m):
                    leaf=round(dy*j/m+9*(j/m)**2)
                    box(lx+j*d,b-h+leaf,2,2+(j*7%3),c if j%4 else 4)
    def cabin(x,b,w,h,c=3,roof=4):
        box(x,b-h,w,h,c);box(x+w-3,b-h,3,h,4)
        for i in range(0,w//3+1):
            rad=(w+6)//2-i
            box(x+w//2-rad,b-h-i,2*rad,1,roof)
            box(x+w//2-rad,b-h-i,3,1,6)
        box(x+w-6,b-h-7,2,7,4)
        box(x+w//2-2,b-h//2,4,h//2,5)
        for z in [x+2,x+w-7]:
            box(z,b-h+3,4,4,8);box(z+2,b-h+3,1,4,2)
    def windows(x,y,w,h,c):
        for j in range(x,x+w,4):
            for k in range(y,y+h,5):
                if rn(0,5):box(j,k,2,rn(1,3),c if rn(0,4) else 7)
    def water(y,reflect=True):
        if reflect:
            count=min(y,108-y)
            reflection=a[y-count:y][::-1].copy()
        ground(y,2)
        if reflect:
            a[y:y+count]=np.array([2,2,2,3,3,4,7,7,8],np.uint8)[reflection]
        noise(125,(y,107),[1,3,3,7],7)
        for j in range(y,108):
            span=rn(1,9);box(111-span+rn(-6,6),j,span+rn(3,9),1,6 if rn(0,4) else 8)
    def hill():
        ground(profile(56,7,20,2),1)
        ground(profile(66,6,70,2),2)
    def lawn(y=69):
        ground(profile(y,4,53,1),3)
        ground(profile(y+12,5,11,1),4)
        noise(120,(y+4,107),[3,4,7],4)
    def pathway(y=61,w=40,col=2,hub=94):
        for j in range(y,108):
            rad=int(2+(j-y)*w/(108-y))
            xx=hub+round(5*np.sin(.15*j))
            box(xx-rad,j,2*rad,1,col)
            if j%2:box(xx-rad,j,rad//2+1,1,1)
    def edge():
        ground(profile(100,3,31,1)-np.clip(abs(X-96)-57,0,40)*.48,5)
        for j in range(35):
            x=rn(0,46) if j%2 else rn(150,191)
            box(x,98-abs(96-x)//5+rn(-3,18),2,rn(4,12),5)
    cloudy=scene not in 'space moon mars underwater cave room kitchen library lab stage cafe school sky'.split()
    if cloudy:clouds()
    if scene in ['forest','snow','jungle','swamp','garden','park','meadow','farm','savanna','lake','village','cabin','camp','graveyard']:
        hill()
        for x in range(-1,193,3):pines(x,rn(58,64),rn(3,14),2)
        if scene in ['lake','swamp','park','garden']:
            if scene=='lake':
                for j in range(12):
                    x=rn(0,62) if j<6 else rn(142,189)
                    pines(x,64,rn(15,39),4,3)
            water(63)
            if scene=='swamp':
                for x in [4,35,60,142,162,180]:
                    yy=rn(60,78)
                    tree(x,yy,rn(46,60))
                    for j in range(7):
                        xx=x+rn(-12,13);box(xx,24,1,rn(5,21),4)
                    box(x-4,yy,12,1,6)
                noise(46,(23,94),[8],1)
            if scene in ['park','garden']:
                ground(75,3)
                box(0,76,W,4,7);box(0,80,W,28,4)
                for x in [6,29,52,153,179,191]:
                    tree(x,72,rn(31,47),4,rn(2,3))
                if scene=='garden':
                    for x in range(0,W,3):
                        y=rn(75,96)
                        box(x,y,1,11,3);oval(x,y,2,2,rn(6,8))
                else:
                    for x in [30,141]:
                        box(x,68,20,5,4);box(x-2,75,24,2,5)
                        for dx in [1,17]:box(x+dx,72,2,9,5)
        else:
            lawn()
            if scene=='forest':
                for j in range(28):
                    x=rn(0,191)
                    pines(x,rn(64,78),rn(25,53),3,2)
                pathway(70,30)
                for x in [1,18,35,154,180,190]:
                    pines(x,rn(83,95),rn(55,88),4,3)
            elif scene=='jungle':
                for x in range(0,192,15):
                    tree(x,rn(68,85),rn(32,61),3,3)
                for x in range(-4,197,8):
                    oval(x,0,rn(7,20),rn(5,26),4);box(x,9,1,rn(15,43),4)
                for x in [8,27,169,189]:palm(x,85,rn(54,73))
                for j in range(34):
                    x=rn(0,191);oval(x,rn(79,93),rn(2,5),rn(4,12),rn(3,5))
            elif scene=='savanna':
                for x in [30,142,167]:
                    h=rn(17,41)
                    box(x,71-h,3,h,5)
                    for dx in [-1,1]:
                        line(x,64,x+dx*h//3,72-h,5)
                        oval(x+dx*h//3,71-h,h//2,h//7,4)
                noise(76,(71,100),[2,3,4],1,8)
            elif scene=='snow':
                ground(profile(69,4),6);ground(profile(85,6,63),1)
                noise(100,(76,107),[6,1,2],4)
                for x in [7,28,54,144,166,190]:
                    pines(x,rn(72,87),rn(33,71),4,6)
                noise(150,(1,86),[8,6,6],1)
            elif scene in ['village','farm','cabin','camp']:
                pathway(69)
                if scene=='village':
                    for x in range(-5,181,22):cabin(x,rn(63,76),rn(20,24),rn(14,23),3,7)
                elif scene=='camp':
                    for x in [25,149]:
                        for j in range(28):
                            box(x-j*2//3,51+j,2+j*4//3,1,7)
                            box(x,51+j,j//2+1,1,4)
                    oval(68,77,7,3,8);oval(68,71,3,8,7)
                elif scene=='cabin':
                    cabin(21,78,46,29)
                    for j in range(4):oval(61+j,39-5*j,2,2,1)
                else:
                    cabin(16,69,44,26,7,5)
                    box(26,50,17,19,4);line(26,50,43,69,6);line(43,50,26,69,6)
                    box(64,36,9,33,3);oval(68,36,4,4,2)
                    for x in range(120,190,13):line(110,66,x,105,7)
                for x in [5,174,188]:tree(x,79,rn(34,50))
                if scene!='camp':
                    for x in range(0,192,12):
                        if 75<x<114:continue
                        box(x,75,2,10,5);box(x,78,12,2,4)
            elif scene=='graveyard':
                for j in range(22):
                    x=rn(0,191);y=rn(60,90)
                    if j%3:
                        oval(x,y,4,4,4);box(x-4,y,9,11,4);box(x-2,y,5,1,2)
                    else:
                        box(x,y-6,3,20,5);box(x-4,y,11,3,5)
                for x in [16,161,180]:
                    box(x,25,5,60,5)
                    for dx in [-1,1]:
                        line(x,44,x+dx*17,21,5);line(x,42,x+dx*22,39,5)
            else:
                for x in [15,160,176]:tree(x,72,rn(24,47))
                noise(210,(74,99),[6,7,8],2,2)
        edge()
    elif scene in ['beach','ocean','harbor','bridge','sky']:
        if scene=='sky':
            for j in range(28):
                x=rn(0,191);y=rn(67,100)
                oval(x,y,rn(15,37),rn(6,18),1)
                oval(x,y+7,rn(15,37),rn(6,16),6)
        else:
            ground(profile(66,2,20,1),1)
            if scene=='bridge':
                for j in range(40):
                    x=rn(0,191);y=rn(41,66);box(x,y,rn(4,8),74-y,2)
                for j in [37,155]:
                    box(j,24,7,55,4);box(j,24,2,55,7)
                for x in range(192):
                    y=round(24+27*(1-((x-96)/59)**2)) if 37<=x<=155 else 25+min(abs(x-37),abs(x-155))//2
                    box(x,y,1,2,4)
                    if x%4==0:box(x,y,1,58-y,3)
                box(0,58,W,4,5);box(0,58,W,1,8)
            if scene=='harbor':
                hill()
                for x in [4,149,169]:
                    cabin(x,69,18,17)
                for j in range(7):
                    x=rn(0,191);h=rn(9,23)
                    box(x,65-h,1,h,3)
                    for i in range(h-3):box(x+2,65-h+i,max(1,i//2),1,6)
                    box(x-5,65,15,3,4)
                box(30,30,9,42,6);box(29,42,11,8,7)
                box(28,29,13,4,4);box(31,24,7,5,8);box(29,21,11,3,4)
            water(70 if scene!='ocean' else 58,scene!='ocean')
            if scene=='ocean':
                for y in [65,74,88,96]:
                    z=profile(y,rn(3,6),rn(1,30),.2)
                    ground(z,3 if y<85 else 4)
                    for x in range(192):box(x,z[x],1,1 if rn(0,2) else 3,6 if x%43<33 else 7)
                    noise(30,(y,min(y+7,107)),[1,2,7],8)
            if scene=='beach':
                z=profile(87,6,68,.4)
                ground(z,6);ground(z+2,7)
                noise(95,(93,107),[6,2,7])
                for x in [4,29,159,190]:palm(x,rn(86,99),rn(42,72))
            elif scene=='harbor':
                box(0,89,W,4,4);box(0,89,W,1,7)
                for x in range(3,192,16):box(x,83,4,24,5)
            elif scene=='bridge':edge()
    elif scene in ['space','moon','mars','underwater']:
        if scene=='underwater':
            for j in range(0,192,7):
                x=j+rn(-4,5)
                line(x,0,x-18,rn(24,76),1)
            ground(profile(76,6,10,2),2)
            ground(profile(86,6,50,2),3)
            for x in range(1,192,6):
                b=rn(81,95);h=rn(12,47) if abs(95-x)>53 else rn(3,17)
                for j in range(h):
                    box(x+round(2*np.sin(j*.35)),b-j,2,1,4 if x%3 else 7)
                if x%4==1:
                    box(x-3,b-h//2,8,2,7);box(x+4,b-h//2-7,1,7,6)
            for i in range(17):
                x=rn(4,188);y=rn(9,84)
                box(x,y,3,1,6);box(x,y+2,3,1,1);box(x-1,y+1,1,1,6)
            edge()
        else:
            if scene=='space':
                for x,y,rad in [(34,36,21),(164,67,8)]:
                    oval(x,y,rad,rad,2);oval(x-3,y+3,rad-3,rad-3,3)
                    for j in range(4):box(x-rad+5,y+rn(-8,8),2*rad-10,1,rn(2,3))
                    if x==34:
                        for d in [-1,1]:
                            line(4,44+d,66,27+d,6);line(7,44+d,62,31+d,7)
                for j in range(24):
                    oval(rn(1,190),rn(93,107),rn(1,5),rn(1,5),rn(2,4))
            else:
                hill();ground(profile(70,7,3,1),2);ground(profile(82,3,68),3)
                for j in range(21):
                    x=rn(0,191);y=rn(71,107);rad=rn(3,18)
                    oval(x,y,rad,max(2,rad//4),6 if scene=='moon' else 7)
                    oval(x,y+1,rad-1,max(1,rad//4),4)
                if scene=='moon':
                    oval(38,30,17,17,7);oval(32,31,12,12,2)
                    for x,y in [(24,26),(38,29),(41,38)]:oval(x,y,5,3,6)
                else:
                    for j in range(38):
                        x=rn(0,191);y=rn(69,106)
                        oval(x,y,rn(1,4),rn(1,3),4);box(x-1,y-2,3,1,7)
                edge()
    elif scene in ['volcano','canyon','cave','waterfall','pyramids','ruins','temple']:
        hill()
        if scene=='volcano':
            z=np.rint(18+np.maximum(0,np.abs(X-48)-9)*.93+r.uniform(-1,1,W)).astype(int)
            ground(z,4)
            for j in range(18,78):
                box(42-(j-17)//2+rn(-1,1),j,4,1,7)
                box(54+(j-17)//2+rn(-2,1),j,3,1,8)
            for j in range(14):
                oval(48+rn(-10,10),rn(0,19),rn(3,9),rn(2,5),rn(2,4))
            box(37,17,24,2,8);noise(50,(2,53),[7,8],1)
        elif scene=='pyramids':
            for x,y,w in [(99,35,43),(40,21,46),(148,48,31)]:
                for i in range(y,78):
                    rad=(i-y)*w//(78-y)
                    box(x-rad,i,2*rad+1,1,3)
                    box(x-rad,i,rad//2+1,1,7)
                    if i%4==3:box(x-rad,i,2*rad,1,2)
        elif scene in ['temple','ruins']:
            ground(68,3)
            if scene=='ruins':
                for x in [8,27,46,65,141,160,178]:
                    y=rn(28,61) if x>61 else rn(23,27)
                    box(x,y,9,72-y,3);box(x,y,3,72-y,6)
                    box(x-2,y,13,4,4);box(x-3,65,15,6,4)
                box(3,19,60,6,4);box(3,19,60,1,6)
                noise(36,(60,76),[2,3,4],7,5)
            else:
                for i in range(4):
                    yy=61-12*i;w=30-i*5
                    box(44-w+4,yy-4,2*w-8,14,4)
                    for x in range(44-w+6,44+w-5,5):box(x,yy+1,2,5,8)
                    for z in range(6):
                        rad=w-z*2
                        box(44-rad,yy-3-z,rad*2,1,4 if z else 7)
                box(43,5,2,15,4)
                for x in [135,157]:box(x,37,4,36,7)
                box(127,35,43,4,4);box(129,42,38,2,7)
                for x in [7,84,179]:tree(x,72,rn(20,37))
        elif scene in ['cave','waterfall','canyon']:
            for x in [10,27,50,148,172,187]:
                yy=rn(12,34)
                for j in range(yy,81):
                    rad=rn(7,10)+(j-yy)//8
                    box(x-rad,j,rad*2,1,3 if x in (50,148) else 4)
                    box(x+rad-4,j,4,1,2)
                    if j%8==0:box(x-rad,j,rad*2,1,7)
            if scene=='waterfall':
                box(0,34,W,46,3)
                for x in [33,57,125,152]:
                    box(x,34,15,48,1)
                    for j in range(15):box(x+j,34,1,rn(16,48),6 if j%3 else 7)
                    oval(x+7,76,14,6,6)
                for x in range(0,192,6):pines(x,34,rn(4,15),4)
            elif scene=='cave':
                for x in range(192):
                    h=round(8+22*(np.cos(x*.22)**6)+44*((x-95)/95)**4)+rn(0,4)
                    box(x,0,1,h,4);box(x,0,1,h-6,5)
                for x in [24,33,145,163]:
                    for i in range(16):
                        box(x-i//5,56+i,i//3+1,1,6 if x%2 else 7)
        if scene in ['waterfall','cave']:water(75)
        else:
            ground(profile(75,4,62),3);ground(profile(86,6,12),4);noise(95,(76,105),[2,3,7])
            if scene=='volcano':pathway(71,26,7)
        edge()
    elif scene in ['room','kitchen','library','lab','stage','cafe','school']:
        ground(0,2)
        box(0,0,W,6,4)
        box(0,6,W,1,7)
        for x in range(0,W,12):box(x,9,1,85,3)
        if scene in ['library','lab','cafe','room','kitchen']:
            box(56,9,80,62,4);box(59,11,74,58,0)
            box(95,11,2,58,4);box(57,39,76,2,4)
        ground(74,4)
        for x in range(-96,289,24):
            line(96+(x-96)//2,74,x,107,3)
        for y in [78,86,100]:box(0,y,W,1,3)
        if scene in ['library','lab','kitchen','cafe']:
            for x in [1,138]:
                box(x,10,53,65,4)
                for y in range(12,70,14):
                    box(x+2,y,49,11,5)
                    for z in range(0,48,4):
                        h=rn(6,10)
                        box(x+3+z,y+11-h,3,h,rn(1,4) if z%3 else 7)
                        box(x+3+z,y+12-h,2,1,6)
                    box(x,y+11,53,1,7)
            if scene=='kitchen':
                for x in [1,138]:
                    box(x,9,52,30,3)
                    for j in range(3):box(x+17*j+2,11,15,25,2);box(x+17*j+13,30,2,2,6)
                box(0,53,W,26,3);box(0,51,W,3,6)
                for x in range(0,W,32):
                    box(x+2,56,29,19,4);box(x+14,59,6,1,7)
                box(32,40,2,12,4);box(31,39,11,2,4)
            if scene=='lab':
                for j in range(3):
                    x=9+153*(j%2)+j*4;box(x,12,11,50,7);box(x,9,11,4,4)
                    for k in range(7):oval(x+rn(2,9),rn(16,57),1,1,8)
                box(0,60,W,14,3);box(0,59,W,2,6)
            if scene=='cafe':
                for x in [21,167,157]:
                    oval(x,63,15,4,3);box(x,66,2,21,5)
                box(0,9,W,7,7)
                for x in range(2,192,12):
                    box(x,9,6,7,6);oval(x+2,16,3,3,6);oval(x+8,16,3,3,7)
        if scene=='room':
            box(16,21,25,22,5);box(18,23,21,18,1);oval(24,30,4,4,8)
            box(16,53,81,23,4);box(10,59,95,14,7);box(10,60,95,2,6)
            box(144,66,39,9,4);box(161,38,2,29,4);oval(162,37,12,9,8)
            oval(98,91,59,10,7);oval(98,90,55,9,3)
        if scene=='school':
            box(27,11,138,48,4);box(30,14,132,42,3)
            for i in range(20):
                box(rn(35,136),rn(18,44),rn(3,16),1,6)
            box(33,56,6,2,8);oval(178,20,9,9,6);line(178,14,178,20,4);line(178,20,182,23,4)
            for x in range(0,192,51):box(x,66,43,4,4);box(x+3,69,4,12,5);box(x+36,69,4,12,5)
        if scene=='stage':
            ground(0,5);ground(80,3)
            for x in range(192):
                y=round(15+5*np.sin(x*.21)+93*((x-96)/96)**8)
                box(x,0,1,y,7 if x%12<5 else 4);box(x,y,1,2,6)
            for x in [24,96,168]:
                oval(x,27,4,3,8)
                for y in range(31,79):
                    cx=round(x+(96-x)*(y-30)/77)
                    box(cx-(y-30)//4,y,(y-30)//2,1,3)
            noise(60,(25,77),[8,7],1)
        else:
            for x in [38,154]:
                h=rn(11,16)
                box(x,0,1,h,4);oval(x,h+1,5,3,8);box(x-5,h-2,11,3,4)
                box(x-1,h+3,3,1,6)
        if scene not in ['room','stage']:
            ground(85,3);box(0,84,W,2,6);box(0,89,W,2,4)
            noise(55,(91,105),[2,4],8)
    elif scene in ['street','road','station','airport','stadium','factory']:
        hill()
        for x in range(0,192,8):
            yy=rn(42,58);box(x,yy,8,66-yy,2);windows(x+1,yy+2,6,60-yy,6)
        ground(66,3)
        if scene in ['street','road']:
            if scene=='street':
                for x in (0,18,36,54,120,138,156,174):
                    y=72-abs(96-x)*2//3+rn(-10,0)
                    box(x,y,18,74-y,4);windows(x+2,y+3,14,60-y,8)
                    box(x+1,60,16,13,5);box(x+1,58,16,3,7)
                    box(x+2,65,14,1,6)
                for x in [14,46,140,172]:
                    box(x,37,7,17,7);windows(x+1,38,3,15,8)
            for y in range(65,108):
                rad=(y-64)*3
                box(96-rad,y,2*rad,1,5)
                for x in [96-rad,96+rad]:box(x,y,4,1,6)
                if y%9<5:box(95,y,3,1,8)
            for x in [18,49,141,171]:
                h=rn(31,55)
                box(x,h,2,78-h,5);box(x-4,h,10,3,8)
        elif scene=='factory':
            for x in [14,22,43,150,164]:
                yy=rn(20,35)
                box(x,yy,8,53,4);box(x,yy,8,5,7)
                for j in range(6):oval(x+5-j,yy-3-4*j,rn(2,6),4,1)
            box(0,50,W,26,4);windows(3,51,187,16,7);box(0,70,W,3,5)
            for x in range(W):box(x,48-x%32//3,1,14,4)
            noise(85,(74,106),[2,4],8)
        elif scene=='airport':
            box(0,50,W,17,4)
            box(0,53,W,6,2);windows(0,53,W,4,6)
            box(36,22,8,35,3);box(28,18,24,9,4);box(28,20,24,4,7);box(40,9,1,10,4)
            for y in [73,80,98]:
                for x in range(0,192,14):box(x,y,7,1,8)
        elif scene=='station':
            box(0,46,177,27,4);box(0,69,177,4,7);box(0,46,177,2,6)
            for x in range(0,174,15):box(x,51,11,9,1);box(x+7,51,3,9,8)
            for x in range(0,W,33):box(x,8,3,69,5);line(x,36,x+19,8,5)
            box(0,0,W,10,5);box(0,9,W,2,7)
            for y in [78,91]:box(0,y,W,2,4)
            for x in range(0,W,9):box(x,81,3,11,4)
        else:
            ground(39,4)
            noise(420,(43,65),[2,3,6,7,8],2)
            ground(68,7)
            for y in (68,72,88,105):box(0,y,W,1,6)
            for x in [22,166]:
                box(x,20,3,40,5)
                for i in range(-2,3):box(x+3*i,18,2,5,8)
            for x in range(-96,289,38):line(96+(x-96)//3,68,x,107,3)
    else:raise ValueError(scene)
    return a
