"""CPU source generation. No fitted heads or scene pixels are read."""
import os
for k in ('OPENBLAS','MKL','OMP','NUMEXPR'):os.environ[k+'_NUM_THREADS']='1'
from pathlib import Path
from collections import Counter
from contextlib import ExitStack
import itertools,hashlib,json,sys
from art import draw,vp,rig,np
ROOT=vp.ROOT
OUT=vp.OUT
def sha(blob):return hashlib.sha256(blob).hexdigest()
def dump(x):
    return (json.dumps(x,separators=(',',':'),ensure_ascii=False)+'\n').encode()

def run():
    source={n:sha((ROOT/n).read_bytes().replace(b'\r\n',b'\n')) for n in ('plan.json','ink.py','art.py','build.py')}
    assert source['plan.json']=='dd1ecbed13c4a504a9ba332ed9db8e7a0c72edd464e54135370a00005f2d358a'
    assert vp.PARTS==rig.PARTS
    files=[k+'.u8' for k in vp.KEYS]+['rows.jsonl']
    OUT.mkdir(exist_ok=True)
    final=OUT/'manifest.json'
    replay=final.exists()
    if replay:vp.load(verify=True)
    hashes={k:hashlib.sha256() for k in files}
    counts=Counter();unique=set();n=0
    with ExitStack() as stack:
        writers={} if replay else {key:stack.enter_context((OUT/key).open('xb')) for key in files}
        for i,(action,design,j,color) in enumerate(itertools.product(vp.ACTIONS,vp.COSTUMES,vp.GESTURES,vp.COLORS)):
            back,front,bp,fp,anchors=draw(action,design,j,color)
            assert all(u%2==0 for u in anchors['face'])
            assert anchors['neck']==[anchors['face'][0],anchors['face'][1]+9]
            for z,t in ((back,bp),(front,fp)):
                assert z.shape==t.shape==(128,192) and z.max()<=16 and t.max()<len(vp.PARTS)
                assert np.array_equal(z==16,t==0)
                assert all((edge==16).all() for edge in (z[0],z[-1],z[:,0],z[:,-1]))
            split=vp.split_for(design,j)
            counts[split]+=1
            co=vp.PLAN['colorsEquipment'][vp.COLORS.index(color)]
            prop=rig.select(dict(action=action,gesture=j,color=co,design='ridge'))
            item=dict(id=i,action=action,verb=action,design=design,costume=design,object=prop['object'],
                      gesture=j,pose=prop['pose'],color=color,split=split,radius=11,facing='left',
                      source=f'varplume/{design}/{action}/{j}',equipmentDesign='ridge',equipmentColor=co,
                      anchors=anchors,face=anchors['face'],neck=anchors['neck'])
            if 'vehicle' in prop:item['vehicle']=prop['vehicle']
            payload=[z.tobytes() for z in (back,front,bp,fp)]+[dump(item)]
            unique.add(sha(payload[0]+payload[1]))
            for key,b in zip(files,payload):
                hashes[key].update(b)
                if not replay:writers[key].write(b)
            n+=1
            if n%700==0:print('Rows',n,flush=True)
    assert counts=={'train':3000,'test_pose':500,'test_design':600,'test_both':100}
    manifest=dict(name=vp.PLAN['name'],shape=list(vp.SHAPE),selection=source['plan.json'],plan=source['plan.json'],
                  source=source,layerBank=rig.M['sha'],rigMetadata=sha((rig.ROOT/'layers.json').read_bytes()),
                  counts=counts,unique=len(unique),border=0,hashes={k:f.hexdigest() for k,f in hashes.items()})
    if replay:assert json.loads(final.read_bytes())==manifest
    else:final.write_bytes((json.dumps(manifest,indent=2,sort_keys=True)+'\n').encode())
    bank=vp.load(verify=True)
    print('Verified',len(bank.rows),dict(counts),'distinct label pairs',len(unique))
if __name__=='__main__':run()
