from pathlib import Path
import sys,json
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parent
dest=ROOT/('rough' if '--preview' in sys.argv else 'out2x')
m=json.loads((dest/'manifest.json').read_bytes())
x=np.memmap(dest/'scenes.u8',mode='r',dtype='u1',shape=tuple(m['shape']))
pal=np.array(m['palette'],dtype='u1')
def panel(name,items,z):
    sheet=np.vstack([np.hstack([pal[im] for im in row]) for row in items])
    original=Image.fromarray(sheet)
    image=original.resize((original.width*z,original.height*z),Image.Resampling.NEAREST)
    image.save(ROOT/(name+'.png'))
rows=[[x[64+16*j+i] for i in (0,3,7,9)] for j in range(4)]
panel('draft' if '--preview' in sys.argv else 'layouts',rows,2)
panel('matched',[[x[16*j+i] for i in (0,64,11,75)] for j in range(4)],2)
