from pathlib import Path
import json,sys
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
import varbodies as vb
from varbodies.field import load
import numpy as np
from PIL import Image
D=root/('rough' if '--preview' in sys.argv else 'out2x')
human=json.loads((root/'pilot/poses.json').read_bytes())
meta=json.loads((D/'manifest.json').read_bytes())
x,y=[np.memmap(D/(k+'.u8'),mode='r',dtype='u1',shape=tuple(meta['shape'])) for k in ('back','front')]
lex,forward=load()
palette=np.vstack([vb.PALETTE,[236,224,198]]).astype('u1')
thumb=[];placements=[]
for j,row in enumerate(human):
    noun=vb.FACES[(j*11+3)%len(vb.FACES)]
    fields=forward(vb.FACE_IDS[noun])
    head=vb.place(fields,noun,*row['face'],row['radius']).argmax(-1)
    i=row['id']
    out=np.where(y[i]!=16,y[i],np.where(head!=16,head,x[i]))
    thumb.append(palette[out])
    placements.append(dict(noun=noun,field_id=vb.FACE_IDS[noun],source=vb.profile(noun)['origin'],row=row))
image=np.vstack([np.hstack(thumb[i:i+4]) for i in range(0,len(thumb),4)])
Image.fromarray(image).resize((1536,2048),Image.Resampling.NEAREST).save(root/'pilot/actions.png')
(root/'pilot/placements.json').write_text(json.dumps(placements,indent=2)+'\n',encoding='utf-8',newline='\n')
print('Wrote',len(thumb),'integrated examples')
