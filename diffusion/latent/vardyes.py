"""Fit Hellinger-nearest latent color decisions. No source masks at inference.
The palette intent and preservation of outlines and highlights are authored.
"""
from varhub import *
import base64
PIGMENTS={
'red':[0,1,4,5,4,5,6,7,8,4,5,6,8,5,6,6],
'golden':[0,1,5,7,4,6,7,8,8,4,6,7,8,6,7,7],
'blue':[0,1,9,10,9,10,11,12,8,9,10,11,12,10,11,11],
'purple':[0,1,2,3,2,2,3,15,8,2,2,3,12,2,3,3],
'silver':[0,1,1,12,1,12,12,8,8,9,12,12,8,9,12,12],
'green':[0,1,13,14,9,13,14,7,8,9,13,14,12,13,14,14],
'rose':[0,1,4,15,4,5,15,7,8,4,5,15,8,5,15,15],
'bronze':[0,1,4,6,4,5,6,7,8,4,5,6,7,5,6,6]}
@torch.no_grad()
def tint(h):
    d=DATA/'dyes';d.mkdir(exist_ok=True)
    m=[]
    for name in h.g['loose']['colors']:
        idx=[]
        for c,k in [(h.centres,16),(h.edge,17)]:
            mapping=np.eye(k,dtype='f')[PIGMENTS[name]+([16] if k==17 else [])]
            matrix=torch.as_tensor(mapping,device=DEVICE,dtype=c.dtype)
            z=c.reshape(-1,16,k).square()@matrix
            a=assign(z.sqrt().reshape(len(c),-1),c)[0]
            idx.append(a.cpu().numpy())
        r=len(h.centres)
        ids=np.r_[idx[0],r,idx[1]+r+1].astype('<u2')
        m.append(base64.b64encode(ids.tobytes()).decode())
    h.g['dyes']=m
    h.hist.update(colorRows=len(m),colorSource=digest(BASE/'factors.npz'))
    put(d/'dyes.json',m)
def export(name='vartone',base='varterra'):
    h=Hub(name,OUT/base)
    tint(h)
    h.finish(['a blue toad','a golden red panda','a red puppy in tokyo','a purple tiger at dawn'])
if __name__=='__main__':export()
