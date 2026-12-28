"""Invariants for object-sensitive comparisons and quote/suffix-free English prompts."""
from cases import *
from headers import header,actor_fields
from score import change,bbox,role
import numpy as np
def main():
    assert len(prompts())==318 and len(suite['seeds'])==3
    assert len(list(matrix()))==108 and len(list(quantity()))==24
    assert all(t==t.strip() and t.isascii() and t.islower() for t in prompts())
    q=next(matrix());assert q['text']=='a wizard eating a blackberry' and q['swap']=='a wizard eating an apple'
    g=dict(dyes=['red','green','blue'],stencil=dict(count=4,first=0,relations=[]),subjects=[dict(actor=s,noun=i) for i,s in enumerate(['cat','blackberry','dog','carrot'])]+[dict(actor='scene',phrase='a person eating',action='eating')],loose=dict(binding=dict(poses=[[4]])))
    p=dict(first=50,a=10,w=8)
    base=50+10+8+1
    mark=base+len(g['dyes'])
    tail=mark+8
    pair=[mark+1,mark+4+2,53,67]
    assert header([53,67],p,g)==((3,7,None),None,None)
    assert header([base,53,67],p,g)==((3,7,0),None,None)
    assert header(pair,p,g)==((3,7,None),(2,1),None)
    assert header([base+2]+pair,p,g)==((3,7,2),(2,1),None)
    assert header([tail]+pair,p,g)==((3,7,None),(2,1),0)
    assert header([tail+2,base+1]+pair,p,g)==((3,7,1),(2,1),2)
    assert header([0,1],p,g) is None
    test=actor_fields(g,4,(2,1,4),(2,1))
    assert test['subject']=='dog' and test['secondary']=='blackberry'
    a=np.zeros((5,6,3),'u1');b=a.copy();b[1:3,3:6]=42
    assert change(a,b)==6 and bbox(a,b)=='3/1/6/3' and change(a,a)==0
    assert change(None,b)==-1
    route=dict(subject='wizard',action='eating',foreground='a wizard eating noodles',rows=[3,7,None],explicit=False)
    assert not role('candidate',dict(route=route),q)['triple']
    assert role('candidate',dict(route=dict(route,secondary='blackberry',stamp=(2,1))),q)['triple']
    assert not role('candidate',dict(route=dict(route,action='holding',secondary='blackberry')),q)['triple']
    assert not role('candidate',dict(route=None),q)['triple']
    print('Panel, normal and dual-tint headers, role scoring and raster bounds verified')
if __name__=='__main__':main()
