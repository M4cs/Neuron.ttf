"""Validate a GSUB selector header independently from the model's parser."""
def header(raw,p,g):
    ids=[x-p['first'] for x in raw]
    a,w=p['a'],p['w']
    dyes=len(g.get('dyes',[]))
    if len(ids) not in (2,3,4,5) or not (0<=ids[-2]<a and a<=ids[-1]<a+w):
        return None
    dye=None
    if len(ids) in (3,5):
        dye=ids.pop(0)-(a+w+1)
        assert 0<=dye<dyes,('unexpected dye',dye)
    marks=None
    if len(ids)==4:
        n=g['stencil']['count']
        pos=a+w+1+dyes
        secondary,primary=ids[0]-pos,ids[1]-pos-n
        assert 0<=primary<n and 0<=secondary<n,('unexpected stamp IDs',ids)
        marks=primary,secondary
    return (ids[-2],ids[-1]-a,dye),marks
def actor_fields(g,i,attachment,stamp):
    a=g['subjects'][i]
    if attachment is None:
        assert stamp is None,('unexplained stamp',stamp)
        return dict(subject=a['actor'],action=a['action'],foreground=a['phrase'],secondary=a.get('secondary'))
    u,v,template=attachment
    assert template==i and stamp==(u,v),(attachment,stamp,i)
    b=g['stencil']
    names=[]
    for noun in stamp:
        card=g['subjects'][b['first']+noun]
        assert card['noun']==noun
        names.append(card['actor'])
    relation=next((r['name'] for r in b['relations'] if r['index']==template),None)
    if relation is None:assert u==v
    return dict(subject=names[0],action=a['action'],foreground=names[0]+' / '+a['phrase'],
                secondary=names[1] if relation else None,relation=relation,stamp=stamp,template=template)
def vehicle(route,who,verb,prop,place):
    a=route['action']
    r=route['foreground']
    actual=None
    if a in ('cycling','bicycling'):actual='bicycle'
    if a in ('riding','motorcycling'):
        if 'motorbike' in r or 'motorcycle' in r or a=='motorcycling' or 'stamp' in route:actual='motorcycle'
        elif 'bicycle' in r:actual='bicycle'
    if a=='driving' and ('car' in r or 'convertible' in r or 'stamp' in route):actual='car'
    pose=a==verb or (verb=='riding' and a in ('cycling','bicycling','motorcycling'))
    location=route['explicit'] and route['place'].replace('-',' ')==place
    return route['subject']==who,pose,actual==prop,location
