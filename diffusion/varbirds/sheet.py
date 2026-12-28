"""Render label QA against a flat backdrop. No scene prompts or trained model outputs."""
from pathlib import Path
import json,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import varbirds as vb
import varmotion as vm
PALETTE=np.vstack([vb.PALETTE,[182,195,209]]).astype('u1')
BG='#fff8e9';RED='#b54232';FG='#171426';MUTED='#725563'
def text(img,x,y,label,size=16,ink=FG):
    ImageDraw.Draw(img).text((x,y),label,fill=ink,font=ImageFont.load_default(size=size))
def paste(img,p,x,y,k):
    a=Image.fromarray(PALETTE[p])
    img.paste(a.resize((a.width*k,a.height*k),Image.Resampling.NEAREST),(x,y))
def main():
    rows,heads,bodies=vb.load(None)
    poses=vm.load(verify=True)
    meta={}
    print('Bird and costume targets. No output of the learned model is shown.')
    def ride(i,mid,right=False):
        r=poses.rows[mid]
        x,y=r['anchors']['face']
        z=vm.composite(poses.back[mid],vb.place(heads[i],x,y),poses.front[mid])
        return z[:,::-1] if right else z
    cards=Image.new('RGB',(1600,985),BG)
    text(cards,19,13,'Varbirds    /    Cycling profiles',28)
    text(cards,20,49,'Original training labels placed on the cycling rig. Each sample is shown at 2x.',17,MUTED)
    metadata=[]
    for i,bird in enumerate(vb.BIRDS):
        j=(i//3+i)%3
        rid=4*i+j
        motif=vm.TRAIN_DESIGNS[(i//4+i)%len(vm.TRAIN_DESIGNS)]
        gesture=vm.TRAIN_POSES[(i//2+i)%len(vm.TRAIN_POSES)]
        color=vm.COLORS[(i+i//3)%len(vm.COLORS)]
        mr=vm.controls(dict(action='cycling',design=motif,gesture=gesture,color=color))
        assert mr['split']==rows[rid]['split']=='train'
        x=17+(i%4)*396;y=79+(i//4)*299
        right=i%4>=2
        paste(cards,ride(rid,mr['id'],right),x,y,2)
        text(cards,x,y+261,bird+'    /    '+rows[rid]['design']+'    /    '+motif,16)
        metadata.append(dict(birdRow=rid,motionRow=mr['id'],right=right))
    cards.save(HERE/'riding.png')
    meta['riding']=metadata
    dst=Image.new('RGB',(1122,12*143+68),BG)
    text(dst,19,7,'Standalone silhouettes    /    Original bird labels',24)
    for j,t in enumerate(('Train 01','Train 02','Train 03','Held design')):
        text(dst,177+j*236,40,t,16,RED if j==3 else MUTED)
    for i,bird in enumerate(vb.BIRDS):
        y=65+i*143
        text(dst,19,y+46,bird,17)
        for j in range(4):paste(dst,bodies[4*i+j],177+j*236,y,1)
    dst.save(HERE/'standalone.png')
    pair=Image.new('RGB',(1196,955),BG)
    text(pair,19,12,'Pelicans    /    Eye and bill visibility',29)
    text(pair,20,50,'Teacher labels. The top right frame has the lowest visible bill fraction among the cycling poses.',17,MUTED)
    pmeta=[]
    for i,(mid,right) in enumerate(((1344,False),(1356,True),(1455,False),(1524,True))):
        mr=poses.rows[mid]
        x=16+588*(i%2);y=81+431*(i//2)
        paste(pair,ride(i,mid,right),x,y,3)
        text(pair,x,y+391,rows[i]['design']+'    /    '+mr['design']+'    /    '+mr['pose']+
             ('    /    held bird' if i==3 else ''),17,RED if i==3 else FG)
        pmeta.append(dict(birdRow=i,motionRow=mid,right=right))
    pair.save(HERE/'pelican.png')
    meta['pelican']=pmeta
    (HERE/'sheets.json').write_bytes((json.dumps(meta,indent=2)+'\n').encode())
if __name__=='__main__':main()

