"""Freeze anatomy IDs, colors and gesture holdouts before generating examples."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_bytes())
def main():
    base=read(ROOT.parent/'varskeleton/layers.json')
    motion=read(ROOT.parent/'varmotion/plan.json')
    shared=read(ROOT.parent/'varmotion/freeze.json')
    bird=read(ROOT.parent/'varbirds/plan.json')
    assert bird['palette']==shared['palette']
    roles=dict(zip(motion['parts'],shared['roles']))
    names=base['parts']
    for k in names[len(roles):]:roles[k]=1 if names.index(k)>=names.index('tail') else 2
    actions=list(motion['actions'])+['driving','riding']
    poses={'train':list(range(6)),'test':[6]}
    designs={'train':['waterfowl','raptor','songbird','penguin','owl'],'test':['swift']}
    colors=['white','black','brown','golden','red','blue','green','purple','pink','silver']
    props=['blue','red','golden','golden','red','blue','green','purple','purple','silver']
    param={};objects={}
    for act in actions:
        examples=[r for r in base['rows'] if r['action']==act and r['design']=='ridge' and r['color']=='blue' and r['gesture']<7]
        param[act]=[q['pose'] for q in examples]
        assert len(param[act])==7
        objects[act]=examples[0]['object']
    profiles={
      'pelican':['waterfowl','white','pink','silver','brown'],
      'duck':['waterfowl','brown','golden','red','white'],
      'seagull':['waterfowl','white','silver','silver','white'],
      'eagle':['raptor','brown','golden','silver','black'],
      'parrot':['songbird','red','green','white','green'],
      'toucan':['songbird','black','green','green','purple'],
      'puffin':['penguin','black','silver','black','black'],
      'owl':['owl','brown','white','brown','golden'],
      'cardinal':['songbird','red','pink','red','brown'],
      'raven':['raptor','black','purple','black','black'],
      'kingfisher':['songbird','blue','blue','red','black'],
      'penguin':['penguin','black','silver','black','black']}
    assert list(profiles)==[p['noun'] for p in bird['groups']]
    out=dict(name='Varplume',version=1,transparent=16,radius=11,anchorSpace=[96,64],width=192,height=128,facing='left',
             poses=poses,designs=designs,colors=colors,colorsEquipment=props,profiles=profiles,actions=param,
             parts=names,roles=[roles[k] for k in names],palette=shared['palette'],objects=objects)
    path=ROOT/'plan.json'
    blob=(json.dumps(out,indent=2)+'\n').encode()
    if path.exists():assert path.read_bytes().replace(b'\r\n',b'\n')==blob
    else:path.write_bytes(blob)
    print('Plan',hashlib.sha256(blob).hexdigest())
if __name__=='__main__':main()
