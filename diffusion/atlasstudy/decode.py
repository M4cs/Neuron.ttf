"""Parse this repository's pinned Zstandard dictionary Parquet chunks. No source code is executed."""
from ranges import ROOT,RAW,FILES,REV,NAMES,fetch,compact,varint,digest
import zstandard,io,json
from PIL import Image
import numpy as np
OUT=ROOT/'out'
def uint(f,n):return int.from_bytes(f.read(n),'little')
def values(f,count,bits):
    assert 0<=bits<=16
    mask=(1<<bits)-1
    result=[]
    while len(result)<count:
        size=varint(f)
        assert size and size<100000
        if size&1:
            groups=size//2
            for _ in range(groups):
                raw=uint(f,bits)
                result.extend((raw>>(bits*i))&mask for i in range(8))
        else:
            v=uint(f,(bits+7)//8)
            result.extend([v]*(size//2))
    return result[:count]
def unpack(raw,row,chunk):
    d=chunk[3]
    key=[f.decode() for f in d[3]]
    assert d[4]==6 and d[1] in (1,6)
    first=d[11]-row['start']
    f=io.BytesIO(raw)
    f.seek(first)
    decoder=zstandard.ZstdDecompressor()
    def page():
        hdr=compact(f)
        assert 0<=hdr[2]<2**20 and 0<hdr[3]<2**20
        payload=decoder.decompress(f.read(hdr[3]),max_output_size=hdr[2])
        assert len(payload)==hdr[2]
        return hdr,io.BytesIO(payload)
    h,dictionary=page()
    assert h[1]==2 and h[7][2]==0
    vocab=[uint(dictionary,4) if d[1]==1 else dictionary.read(uint(dictionary,4)) for _ in range(h[7][1])]
    assert not dictionary.read()
    h,items=page()
    assert h[1]==0 and h[5][2]==8 and h[5][1]==row['rows']
    n=row['rows']
    definitions=io.BytesIO(items.read(uint(items,4)))
    assert values(definitions,n,len(key).bit_length())==[len(key)]*n
    ids=values(items,n,uint(items,1))
    assert not items.read() and f.tell()==first+d[7]
    return key[-1],[vocab[j] for j in ids]
def batches():
    for i,name in enumerate(NAMES):
        row,raw,group,_=fetch(name,i)
        cols=dict(unpack(raw,row,c) for c in group[1])
        assert set(cols)=={'bytes','path','caption','subject','row_id'}
        for j,idx in enumerate(cols['row_id']):
            data=cols['bytes'][j]
            assert len(data)<8192 and data[:8]==b'\x89PNG\r\n\x1a\n'
            with Image.open(io.BytesIO(data)) as im:
                assert im.size==(16,16) and im.mode=='RGBA',(idx,im.size,im.mode)
                rgba=np.asarray(im)
            rec=dict(row_id=idx,shard=i,split='train' if i<15 else 'validation',
                     caption=cols['caption'][j].decode('utf8'),subject=cols['subject'][j].decode('utf8'),
                     png=digest(data),rgba=digest(rgba.tobytes()))
            yield rec,rgba,data
def data():
    m=json.loads((ROOT/'sample-manifest.json').read_bytes())
    x=np.memmap(OUT/'sample.u8','uint8',mode='r',shape=(m['rows'],16,16,4))
    rr=[json.loads(s) for s in (OUT/'sample.jsonl').read_bytes().splitlines()]
    return rr,x
def run():
    OUT.mkdir(exist_ok=True)
    rfile=OUT/'sample.jsonl'
    pfile=OUT/'sample.u8'
    ids=set()
    with rfile.open('wb') as f,pfile.open('wb') as p:
        for i,(r,rgba,_) in enumerate(batches()):
            assert r['row_id'] not in ids
            ids.add(r['row_id'])
            f.write((json.dumps(r,sort_keys=True)+'\n').encode())
            p.write(rgba.tobytes())
            if i%4096==0:print(i,r['row_id'],r['caption'],flush=True)
    m=json.loads((ROOT/'sample-manifest.json').read_bytes())
    assert m['rows']==len(ids)
    print(len(ids),'rows',digest(rfile.read_bytes()),digest(pfile.read_bytes()))
if __name__=='__main__':run()
