"""Compositional conditional field for transfer to unseen actor/action pairs.

Only the interaction head sees prop controls. An action-independent face
branch shares anatomy across settings. A learned visibility head arbitrates
body, face, prop and background. No glyph is a body part or an object.
"""
from joints import Local,signed
import torch
import torch.nn as nn

ATTR=['actor','design','color','action','pose','gesture','outfit','wings','light',
    'carPaint','keyboardPaint','hood','steering','keySpan','posture','bounce','tailLift','eyeColor','scarf','trim']

def branch(size,width,features):
    return nn.Sequential(nn.Linear(size,width),nn.SiLU(),nn.Linear(width,width),nn.SiLU(),nn.Linear(width,features),nn.SiLU())

class Character(nn.Module):
    def __init__(self,m):
        super().__init__()
        self.cols=[m['columns'].index(k) for k in ATTR]
        self.code=nn.ModuleList(nn.Embedding(len(m['vocab'][k]),8) for k in ATTR)
        self.local=nn.ModuleList(Local(16,r) for r in [42,24,14,14,11,11,24,20,21])
        self.face=branch(16+8*5,96,64)
        self.body=branch(16*6+8*13,128,80)
        self.gear=branch(16*5+8*11+4*4,128,80)
        self.mask=nn.Sequential(nn.Linear(224,96),nn.SiLU(),nn.Linear(96,16))
        self.inks=nn.ModuleList(nn.Linear(width,64) for width in [64,80,80])
    def forward(self,pos,points,attributes):
        d=pos[:,None,:]-points
        v=[layer(d[:,i]) for i,layer in enumerate(self.local)]
        coords=d.float()
        geo=[signed(coords[:,i],coords[:,j]) for i,j in [(3,6),(6,7),(3,2),(0,7)]]
        actor,design,color,action,pose,gesture,suit,wings,light,paint,keys,hood,steer,span,posture,bounce,tail,eye,scarf,trim=[
            layer(attributes[:,j]) for j,layer in enumerate(self.code)]
        a=self.face(torch.cat([v[1],actor,design,color,eye,trim],1))
        b=self.body(torch.cat([v[0],v[8],*v[2:6],actor,design,color,action,pose,gesture,suit,posture,bounce,tail,scarf,trim,steer],1))
        g=self.gear(torch.cat([v[0],v[2],v[3],v[6],v[7],action,wings,light,gesture,paint,keys,hood,steer,span,posture,color,*geo],1))
        gate=self.mask(torch.cat([a,b,g],1)).reshape(-1,4,4).float()
        # Per cell, only the two actor modes are pooled for segmentation.
        role=torch.stack([gate[:,:,0],torch.logaddexp(gate[:,:,1],gate[:,:,2]),gate[:,:,3]],2)
        prob=gate[:,:,1:].softmax(-1)
        values=torch.stack([fn(x).reshape(-1,4,16) for fn,x in zip(self.inks,[a,b,g])],2)
        pigment=(values*prob[...,None]).sum(2)
        return torch.cat([pigment,role],-1).reshape(-1,76)
