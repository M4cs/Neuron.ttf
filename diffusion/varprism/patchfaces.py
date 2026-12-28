"""Central-region review, including the strongest matched controls."""
from patchscore import *
def build():
    d=PATCH/'faces.json'
    if d.exists():raise FileExistsError(d)
    cfg,data,rows,q,meta=verified()
    native=sorted(items(PATCH/'detail-native.jsonl'),key=lambda r:-r['rich']['score'])
    neg=sorted((r for r in items(PATCH/'detail-controls.jsonl')if r['kind']=='excluded'and r['fold']=='eval'),key=lambda r:-r['rich']['score'])
    records=[];buf=[];used=set()
    for r in native[:3]+neg[:2]:
        k=r['rich']
        left=q[r['query']]if r['kind']=='native'else data[r['base']]
        right=data[k['fit']]
        used.add(k['fit'])
        if r['kind']=='excluded':used.add(r['base'])
        if k['flip']:right=right[:,::-1]
        buf.append(np.concatenate((left,right),1).tobytes())
        a=box(left,k['y'],k['x']);b=box(right,k['sy'],k['sx'])
        assert abs(float(np.mean((a.astype('f8')-b)**2)**.5)-k['rmse'])<1e-8
        buf.append(np.concatenate((a,b),1).tobytes())
        records.append(dict(name='Center'if r['kind']=='native'else'Group excluded',category=r['category'],seed=r.get('seed'),source=rows[k['fit']]['category'],match=k))
    path=PATCH/'faces.rgb'
    path.write_bytes(b''.join(buf))
    save(PATCH/'faces-credits.jsonl',[rows[i]for i in sorted(used)])
    put(d,dict(faces=dict(rows=records,rgb=digest(path))))
if __name__=='__main__':build()
