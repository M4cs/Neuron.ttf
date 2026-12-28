"""Pixel-only color quantization controls. Cache the fixed palette lookup for observed RGBs."""
from encode import *
def pack(x):
    p=x.astype('i4')
    return (p[...,0]<<16)+(p[...,1]<<8)+p[...,2]
def pixel():
    start=time.monotonic()
    _,held,photos=sources()
    _,pal,books,d=tables()
    assert d==read(OUT/'fixed.json')['dictionary']
    seen=np.zeros(2**24,'?')
    for r in held:seen[pack(photos[r['collection']][r['index']])]=True
    rgb=np.flatnonzero(seen).astype('i4')
    values=np.stack([rgb>>16,(rgb>>8)&255,rgb&255],1).astype('u1')
    assert np.array_equal(rgb,pack(values))
    out={'key':rgb};ties={};brute=0
    print(len(rgb),'unique input RGB values',flush=True)
    for name,colors in pal.items():
        obj=Lookup(colors)
        pred=np.concatenate([obj(q)for q in np.array_split(values,len(values)//65536+1)])
        ties[name]=obj.ties
        for j in range(0,len(pred),65536):
            q=slice(j,j+65536,1024)
            assert np.array_equal(obj.brute(values[q]),pred[q]);brute+=len(pred[q])
        out[name]=pred.astype('u1'if len(colors)<=255 else '<u2')
        print(name,round(time.monotonic()-start,2),flush=True)
    np.savez(OUT/'pixel.npz',**out)
    put(OUT/'pixel.json',dict(control=digest(OUT/'fixed.json'),unique=len(rgb),ties=ties,brute=brute,
                     index=digest(OUT/'pixel.npz'),elapsed=time.monotonic()-start))
if __name__=='__main__':pixel()
