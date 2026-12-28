"""Local diagnostic sheets and independent check of exact search on all raw inserts."""
from patchscale import *

def build():
    dest=PATCH/'boards.json'
    if dest.exists():raise FileExistsError(dest)
    cfg,data,rows,q,meta=verified()
    idx=Exact(data,rows)
    actual=items(PATCH/'native.jsonl')
    extra=items(PATCH/'zoom-native.jsonl')
    anchor=items(PATCH/'controls.jsonl')
    zcontrol=items(PATCH/'zoom-controls.jsonl')
    check=[];q_by_hash={}
    for (x,e),r in zip(controls(data,rows),anchor):
        assert r['hash']==sha(x)
        q_by_hash[sha(x)]=x
        if e['kind']in ['copy32','mirror32','larger48']:
            match=idx.test(x,e['exclude'])
            check.append(dict(query=r['query'],kind=e['kind'],donor=e['donor'],**match))
    if (PATCH/'anchors.jsonl').exists():assert items(PATCH/'anchors.jsonl')==check
    else:save(PATCH/'anchors.jsonl',check)
    print('Sparse exact copies',sum(bool(r['hit']and r['fit']==r['donor'])for r in check),'of',len(check))
    for x,m in newcontrols(data,rows):q_by_hash[sha(x)]=x
    for x,r in zip(q,meta):q_by_hash[r['reduced']]=x
    native=[];examples=[]
    for reg,source in [('Fixed offsets',actual),('Fitted scale',extra)]:
        for k in CLASSES:
            r=max([v for v in source if v['category']==k and v['rich']],key=lambda v:v['rich']['score'])
            native.append((reg,r))
    for tag,rs in [('Fixed control',anchor),('Scale control',zcontrol)]:
        r=max([v for v in rs if v['kind']=='excluded'and v['fold']=='eval'and v['rich']],key=lambda v:v['rich']['score'])
        native.append((tag,r))
    for name,kind,rs in [('Recolored','color32',anchor),('Softened','soft32',anchor),('48 px insert','larger48',anchor),('Blended','blend32',anchor),('Fixed, resized','resized32',anchor),('Fitted, resized','fresh',zcontrol),('Fitted, softened','freshSoft',zcontrol)]:
        sel=sorted([z for z in rs if z['kind']==kind and z['rich']],key=lambda z:z['rich']['score'])
        examples.append((name,sel[len(sel)//2]))
    listings={};used=set()
    def sheet(name,cases):
        output=[];frames=[]
        for title,r in cases:
            k=r['rich']
            im=data[r['base']]if r['kind']=='excluded'else q_by_hash[r.get('hash')or r['reduced']]
            src=data[k['fit']]
            if k['flip']:src=src[:,::-1]
            used.add(k['fit'])
            if r.get('base')is not None:used.add(r['base'])
            if r.get('donor')is not None:used.add(r['donor'])
            patch=box(im,k['y'],k['x'])
            scale=k.get('scale',1.)
            yy,xx=np.mgrid[0:32,0:32]
            near=sample(src[None].astype('f4'),0,k['sy']+yy*scale,k['sx']+xx*scale)
            assert abs(np.mean((near-patch)**2)**.5-k['rmse'])<1e-3
            pair=np.concatenate([im,src],axis=1)
            raw=np.concatenate([patch,np.rint(near).clip(0,255).astype('u1')],1)
            frames.append(pair.tobytes()+raw.tobytes())
            output.append(dict(name=title,category=r['category'],seed=r.get('seed'),source=rows[k['fit']]['category'],
                match=k,kind=r['kind'],inputHash=sha(im)))
        path=PATCH/(name+'.rgb')
        path.write_bytes(b''.join(frames))
        return dict(rows=output,rgb=digest(path))
    listings['nearby']=sheet('nearby',native)
    listings['controls']=sheet('controls',examples)
    save(PATCH/'sheet-credits.jsonl',[rows[j]for j in sorted(used)])
    put(dest,listings)
if __name__=='__main__':build()
