"""Inspect only the frozen labels. No scene, raster fixes, head adaptation or learned outputs."""
from pathlib import Path
import sys,json
from PIL import Image,ImageDraw,ImageFont
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import varbirds as birds
import varplume as vp
BG='#faf5e9';INK='#171426';MINOR='#695662';RED='#bc4d34'
PAL=np.vstack([vp.PALETTE,[181,194,203]]).astype('u1')
def text(p,x,y,label,n=16,color=INK):
    ImageDraw.Draw(p).text((x,y),label,font=ImageFont.load_default(size=n),fill=color)
def main():
    rows,h,_=birds.load(None)
    bank=vp.load(verify=True)
    def sheet(file,title,subtitle,examples,cols,scale):
        width=192*scale;height=128*scale
        art=Image.new('RGB',(cols*(width+12)+24,(height+42)*(len(examples)//cols)+90),BG)
        text(art,17,13,title,26);text(art,18,48,subtitle,16,MINOR)
        records=[]
        for i,(noun,layout,action,j,right) in enumerate(examples):
            row=birds.BIRDS.index(noun)*4+layout
            preset=dict(action=action,design=vp.form(noun),color=vp.plumage(noun,layout),gesture=j,
                        facing='right' if right else 'left')
            r=vp.controls(preset)
            b,f,a=vp.render(preset)
            head=birds.place(h[row],*a['face'],facing=preset['facing'])
            labels=vp.composite(b,head,f)
            img=Image.fromarray(PAL[labels]).resize((width,height),Image.Resampling.NEAREST)
            x=18+(i%cols)*(width+12);y=80+(i//cols)*(height+42)
            art.paste(img,(x,y))
            label=rows[row]['design'] if file=='pelican' else noun
            pose=r['pose'] if action=='cycling' else action
            held=rows[row]['split']!='train' or r['split']!='train'
            text(art,x,y+height+6,label+'    /    '+pose+'    /    '+r['color']+('    /    held' if held else ''),16,RED if held else INK)
            records.append(dict(bird=row,action=r['id'],facing=r['facing']))
        art.save(ROOT/(file+'.png'))
        return records
    meta={}
    meta['pelican']=sheet('pelican','Pelicans    /    Wing and pedal contact',
        'Four source profiles on the waterfowl rig. The fourth profile is reserved for the design test.',
        [('pelican',0,'cycling',0,False),('pelican',1,'cycling',1,True),
         ('pelican',2,'cycling',2,False),('pelican',3,'cycling',4,True)],2,3)
    examples=[('pelican',0,'cycling',0,False),('duck',0,'surfing',0,True),
        ('seagull',0,'jumping',0,True),('owl',1,'snowboarding',1,False),
        ('eagle',0,'riding',2,False),('kingfisher',0,'skateboarding',1,False),
        ('toucan',0,'driving',1,True),('parrot',0,'dancing',1,True),
        ('penguin',0,'running',2,False),('cardinal',0,'cycling',3,False),
        ('raven',1,'sleeping',2,False),('puffin',0,'cycling',4,True)]
    meta['actions']=sheet('actions','Varplume    /    Twelve birds, ten actions',
        'Independent bird heads and headless body layers from the training split. Uniform backdrop for visibility checks.',
        examples,4,2)
    meta['cycling']=sheet('cycling','Varplume    /    Bicycle profiles',
        'All twelve species use the same bicycle. The feather cut, feet, neck and tail vary with the body design.',
        [(noun,(i//4+i)%3,'cycling',i%6,i%4>1) for i,noun in enumerate(birds.BIRDS)],4,2)
    (ROOT/'sheets.json').write_bytes((json.dumps(meta,indent=2)+'\n').encode())
if __name__=='__main__':main()
