"""Read a seeded random row group per shard, keeping only bounded ranges under raw/.
The reader understands the compact protocol subset used by this pinned repository.
"""
from inspect_source import ROOT,RAW,FILES,REV,part,digest
import io,struct,random,json,pathlib,sys
NAMES=sorted(k for k in FILES if k.endswith('.parquet'))
SEED=932714
def varint(f):
    v=0
    for i in range(10):
        x=f.read(1)[0]
        v|=(x&127)<<(7*i)
        if x<128:return v
    raise ValueError('invalid integer')
def numeric(f):
    value=varint(f)
    return (value>>1)^-(value&1)
def compact(f,t=12):
    if t in (1,2):return t==1
    if t==3:return f.read(1)[0]
    if t in (4,5,6):return numeric(f)
    if t==7:return struct.unpack('<d',f.read(8))[0]
    if t==8:
        n=varint(f)
        assert n<=1<<20
        return f.read(n)
    if t in (9,10):
        h=f.read(1)[0]
        n=h>>4
        if n==15:n=varint(f)
        assert n<12000
        return [compact(f,h&15) for _ in range(n)]
    assert t==12,t
    last=0; fields={}
    while True:
        h=f.read(1)[0]
        if h==0:return fields
        last=last+(h>>4) if h>>4 else numeric(f)
        fields[last]=compact(f,h&15)
def bounds(rg):
    spans=[]
    for c in rg[1]:
        md=c[3]
        offset=md.get(11,md[9])
        spans.append((offset,offset+md[7]))
    return min(t[0] for t in spans),max(t[1] for t in spans)
def fetch(name,index):
    size=FILES[name]['size']
    stem=pathlib.Path(name).stem
    f=RAW/(stem+'.meta')
    if not f.exists():
        if __name__!='__main__':raise FileNotFoundError('Run ranges.py to fetch the pinned group first')
        f.write_bytes(part(name,size-65536,65536))
    buf=f.read_bytes()
    assert len(buf)==65536 and buf[-4:]==b'PAR1'
    length=int.from_bytes(buf[-8:-4],'little')
    assert length<65528
    meta=compact(io.BytesIO(buf[-8-length:-8]))
    groups=meta[4]
    chosen=random.Random(SEED+index).randrange(len(groups))
    rg=groups[chosen]
    start,end=bounds(rg)
    assert 0<end-start<=712000,(name,end-start)
    file=RAW/(stem+'.group')
    if not file.exists():
        if __name__!='__main__':raise FileNotFoundError('Run ranges.py to fetch the pinned group first')
        file.write_bytes(part(name,start,end-start))
    raw=file.read_bytes()
    assert len(raw)==end-start
    row=dict(shard=name,shardRows=meta[3],groups=len(groups),group=chosen,rows=rg[3],start=start,end=end,
             bytes=len(raw),sha256=digest(raw),metadata=digest(buf),upstreamSha256=FILES[name]['lfs']['sha256'])
    pin=ROOT/'sample-manifest.json'
    if pin.exists():assert row==json.loads(pin.read_bytes())['groups'][index]
    return row,raw,rg,meta
def run(n):
    results=[]
    assert len(NAMES)==16
    for i,name in enumerate(NAMES[:n]):
        row,raw,rg,meta=fetch(name,i)
        print(name,row['group'],row['rows'],row['bytes'],flush=True)
        results.append(row)
        if n==1:
            print('schema',[(v[4],v.get(3)) for v in meta[2]])
            for c in rg[1]:
                q=c[3]
                print('column',q[3],'type',q[1],'enc',q[2],'compression',q[4])
                stream=io.BytesIO(raw)
                first=q.get(11,q[9])-row['start']
                stream.seek(first)
                while stream.tell()<first+q[7]:
                    m=compact(stream)
                    print('page',m[1],m[2],m[3],[(k,x) for k,x in m.get(5,m.get(7,{})).items() if k<5])
                    stream.seek(m[3],1)
    if len(results)==16:
        obj=dict(revision=REV,groupSeed=SEED,groups=results,
             payload=sum(r['bytes'] for r in results),footerBytes=len(results)*65536,
             rows=sum(r['rows'] for r in results))
        assert obj['payload']+obj['footerBytes']<12_500_000
        (ROOT/'sample-manifest.json').write_bytes((json.dumps(obj,indent=2,sort_keys=True)+'\n').encode())
if __name__=='__main__':run(int(sys.argv[1]) if len(sys.argv)>1 else 16)
