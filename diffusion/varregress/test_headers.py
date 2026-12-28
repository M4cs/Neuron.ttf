"""Small unit checks for metadata arithmetic only, with fabricated IDs."""
from headers import header,actor_fields,vehicle
p=dict(first=100,a=16,w=9)
g=dict(dyes=list(range(8)),stencil=dict(first=0,count=1091,relations=[dict(name='above',index=3)]),
    subjects=[dict(actor='pelican',noun=0),dict(actor='frog',noun=1),dict(actor='scene',action='cycling',phrase='a character cycling'),
              dict(actor='scene',action='show ground',phrase='a composition above')])
assert header([110,123],p,g)==((10,7,None),None)
assert header([126,110,123],p,g)==((10,7,0),None)
assert header([134+1090,134+1091+998,110,123],p,g)==((10,7,None),(998,1090))
assert header([133,134,134+1091,110,123],p,g)==((10,7,7),(0,0))
assert header([133,135,134+1091,110,123],p,g)==((10,7,7),(0,1))
assert header([112],p,g) is None
assert header([126,110,100],p,g) is None
m=actor_fields(g,2,(0,0,2),(0,0))
assert m['subject']=='pelican' and m['action']=='cycling' and m['secondary'] is None
m.update(place='rainbow valley',explicit=True)
assert all(vehicle(m,'pelican','riding','bicycle','rainbow valley'))
assert not vehicle(m,'pelican','riding','motorcycle','rainbow valley')[2]
n=actor_fields(g,3,(0,1,3),(0,1))
assert n['relation']=='above' and n['secondary']=='frog' and n['subject']=='pelican'
for bad in ([134,134,110,123],[134+1091,134+1091,110,123],[134,110,123]):
    try:header(bad,p,g)
    except AssertionError:pass
    else:raise RuntimeError(bad)
print('Selector arithmetic and stamp semantics passed')
