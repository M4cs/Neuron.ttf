"""Motor teacher inspection. Uses projected noun fields, and never changes the body planes."""
from pathlib import Path
import json,sys
import numpy as np
from PIL import Image
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
import varbodies as vb
from varbodies.field import load
src=root/('rough' if '--preview' in sys.argv else 'out2x')
rows=list(map(json.loads,(src/'rows.jsonl').read_bytes().splitlines()))
meta=json.loads((src/'manifest.json').read_bytes())
x,y=[np.memmap(src/(k+'.u8'),mode='r',dtype='u1',shape=tuple(meta['shape'])) for k in ('back','front')]
lex,forward=load()
palette=np.vstack([vb.PALETTE,[236,224,198]]).astype('u1')
thumb=[];placements=[]
for action in range(2):
    for offset in range(2):
        for design in range(4):
            j=len(thumb)
            n=((action*4+design)*8+(offset*4+design))*6+(offset+design+action)%6
            row=rows[n]
            noun=vb.FACES[(j*11+3)%len(vb.FACES)]
            fields=forward(vb.FACE_IDS[noun])
            head=vb.place(fields,noun,*row['face'],row['radius']).argmax(-1)
            out=np.where(y[n]!=16,y[n],np.where(head!=16,head,x[n]))
            thumb.append(palette[out])
            placements.append(dict(noun=noun,field_id=vb.FACE_IDS[noun],source=vb.profile(noun)['origin'],row=row))
image=np.vstack([np.hstack(thumb[i:i+4]) for i in range(0,len(thumb),4)])
Image.fromarray(image).resize((1536,1024),Image.Resampling.NEAREST).save(src.parent/('preview.png' if src.name=='rough' else 'pilot.png'))
if src.name!='rough':(root/'placements.json').write_text(json.dumps(placements,indent=2)+'\n',encoding='utf-8',newline='\n')
print('Wrote',len(thumb),'integrated examples')
