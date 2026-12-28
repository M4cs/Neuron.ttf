"""Private Harbor panels. Only the six strongest pet matches are pictured."""
from harbor import *

def main():
    data,rows,q,cases=inputs()
    summary=read(HEREOUT/'summary.json')
    buf=[];entries=[];used=set()
    assert not (HEREOUT/'nearby.rgb').exists()
    for name,*_ in PROBES:
        records=items(HEREOUT/(name+'.jsonl'))
        for cat in ['dog','cat']:
            r=records[summary['probes'][name]['sets'][cat]['leading'][0]]
            im=q[r['query']];k=r['rich'];src=data[k['fit']]
            assert sha(im)==r['reduced']
            if k['flip']:src=src[:,::-1]
            crop=box(im,k['y'],k['x'])
            yy,xx=np.mgrid[:32,:32];scale=k.get('scale',1.)
            near=sample(src[None].astype('f4'),0,k['sy']+yy*scale,k['sx']+xx*scale)
            assert abs(float(np.mean((near-crop)**2)**.5)-k['rmse'])<.001
            used.add(k['fit'])
            buf.append(np.concatenate([im,src],axis=1).tobytes()+np.concatenate([crop,np.rint(near).clip(0,255).astype('u1')],axis=1).tobytes())
            entries.append(dict(name=name.title(),category=r['category'],seed=r['seed'],source=rows[k['fit']]['category'],match=k))
    (HEREOUT/'nearby.rgb').write_bytes(b''.join(buf))
    put(HEREOUT/'boards.json',dict(nearby=dict(rows=entries,rgb=digest(HEREOUT/'nearby.rgb'))))
    save(HEREOUT/'sheet-credits.jsonl',[rows[j]for j in sorted(used)])
if __name__=='__main__':main()
