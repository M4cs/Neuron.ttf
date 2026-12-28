"""Public anonymous HTTPS text inventory only. Never opens media, IIIF or item URLs."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import http.client,sys,re,hashlib,json,xml.etree.ElementTree as ET
import threading,time,gzip,os,datetime
ROOT=Path('E:/Glyphs/Neuron-Research/smith')
HOST='smithsonian-open-access.s3-us-west-2.amazonaws.com'
PREFIX='https://'+HOST+'/metadata/edan/'
UNITS=('nzp','nasm')
LIMIT=198_000_000 # reserve >2 MB of the 200 MB ceiling for response headers
LEDGER=ROOT/'transfers.jsonl'
local=threading.local()
lock=threading.Lock()
def hashbytes(b):return hashlib.sha256(b).hexdigest()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def save(p,b):
    tmp=p.with_suffix('.part')
    tmp.write_bytes(b);os.replace(tmp,p)
def dumps(x):return (json.dumps(x,indent=1,sort_keys=True)+'\n').encode()
def expansion(b):
    if b[:2]==b'\x1f\x8b':b=gzip.decompress(b)
    return b
def index(unit):
    xs=expansion((ROOT/(unit+'-index.txt')).read_bytes()).decode('utf-8-sig').splitlines()
    assert len(xs)==256 and all(line==PREFIX+unit+'/'+format(j,'02x')+'.txt' for j,line in enumerate(xs))
    return [f'{unit}/{j:02x}' for j in range(256)]
def used():
    total=sum((ROOT/(u+'-index.txt')).stat().st_size for u in UNITS if (ROOT/(u+'-index.txt')).is_file())
    if LEDGER.exists():total+=sum(json.loads(q)['received'] for q in LEDGER.read_bytes().splitlines())
    return total
class Budget:
    def __init__(self):
        self.left=LIMIT-used()
    def reserve(self,size):
        with lock:
            if size>self.left:raise RuntimeError('Metadata byte budget exhausted')
            self.left-=size
budget=Budget()
def request(key,query=False):
    if query:
        assert key in UNITS
        dest=ROOT/(key+'-listing.xml')
        path='/?list-type=2&prefix=metadata%2Fedan%2F'+key+'%2F&max-keys=300'
    else:
        assert re.fullmatch(r'(?:nzp|nasm)/[0-9a-f]{2}',key)
        dest=ROOT/(key+'.txt')
        path='/metadata/edan/'+key+'.txt'
    if dest.exists():return
    if not hasattr(local,'connection'):
        local.connection=http.client.HTTPSConnection(HOST,timeout=20)
    c=local.connection
    c.request('GET',path,headers={'Accept-Encoding':'gzip, identity','User-Agent':'PetalsMetadataAudit/1.0 (public EDAN text only)'})
    r=c.getresponse()
    if r.status!=200:
        c.close()
        raise RuntimeError(f'HTTP {r.status} {path}')
    size=int(r.getheader('Content-Length') or -1)
    if size<0:
        if not query:raise ValueError('Unknown length')
        cap=500_000
    else:cap=size
    if query and cap>500_000:raise ValueError('Unexpected listing size')
    budget.reserve(cap)
    try:
        blob=r.read(cap)
    except Exception:
        with lock:
            with LEDGER.open('ab') as fh:fh.write((json.dumps(dict(path=path,received=cap,at=utc(),incomplete=True))+'\n').encode())
        raise
    with lock:
        with LEDGER.open('ab') as fh:fh.write((json.dumps(dict(path=path,received=len(blob),encoding=r.getheader('Content-Encoding'),etag=r.getheader('ETag'),sha256=hashbytes(blob),at=utc()))+'\n').encode())
    if size>=0 and len(blob)!=size:raise ValueError('Truncated response')
    if not query and blob and not expansion(blob).lstrip().startswith(b'{'):raise ValueError('Expected JSON lines')
    if query:ET.fromstring(expansion(blob))
    dest.parent.mkdir(parents=True,exist_ok=True)
    save(dest,blob)
def sizes(unit):
    p=ROOT/(unit+'-listing.xml')
    if not p.exists():return {}
    xml=ET.fromstring(expansion(p.read_bytes()))
    pre='metadata/edan/'
    items={}
    for a in xml.findall('{*}Contents'):
        key=a.findtext('{*}Key')
        if re.fullmatch(pre+unit+r'/[0-9a-f]{2}\.txt',key):
            items[key[len(pre):-4]]=int(a.findtext('{*}Size'))
    assert set(items)==set(index(unit))
    return items
def order(unit):
    keys=index(unit)
    return sorted(keys,key=lambda k:hashbytes(('petals-split-1/'+k).encode()))
def bootstrap(unit):
    assert unit in UNITS
    dest=ROOT/(unit+'-index.txt')
    if dest.exists():return
    c=http.client.HTTPSConnection(HOST,timeout=20)
    c.request('GET','/metadata/edan/'+unit+'/index.txt',headers={'User-Agent':'PetalsMetadataAudit/1.0 (public EDAN text only)'})
    r=c.getresponse()
    n=int(r.getheader('Content-Length','-1'))
    if r.status!=200 or not 0<n<100000:raise RuntimeError('Invalid public index response')
    budget.reserve(n)
    data=r.read(n)
    c.close()
    expected=[PREFIX+unit+'/'+format(j,'02x')+'.txt' for j in range(256)]
    assert data.decode('utf-8-sig').splitlines()==expected
    save(dest,data)
def inventory():
    ROOT.mkdir(parents=True,exist_ok=True)
    for u in UNITS:
        bootstrap(u)
        try:request(u,True)
        except RuntimeError as exc:print(exc)
        sz=sizes(u)
        print(u,len(sz),'listed',sum(sz.values()),'bytes')
        request(order(u)[0])
        first=ROOT/(order(u)[0]+'.txt')
        print(first,first.stat().st_size,len(expansion(first.read_bytes()).splitlines()))
def fetch():
    nz=order('nzp')
    na=order('nasm')[:16]
    allkeys=nz+na
    sz={**sizes('nzp'),**sizes('nasm')}
    selected=[];missing=[];left=budget.left
    for k in allkeys:
        q=ROOT/(k+'.txt')
        if q.exists():selected.append(k);continue
        if k in sz:
            if sz[k]>left:break
            left-=sz[k]
        selected.append(k);missing.append(k)
    plan=dict(zooOrder=nz,museumOrder=na,selected=selected,estimatedAdditionalBytes=budget.left-left,earlier=used())
    if not (ROOT/'sample-plan.json').exists():save(ROOT/'sample-plan.json',dumps(plan))
    print('plan',len(selected),'objects',len(missing),'pending',left,'bytes margin',flush=True)
    with ThreadPoolExecutor(max_workers=4) as exe:
        for j,_ in enumerate(exe.map(request,missing)):
            if j%32==31:print('Completed',j+1,'pending objects',used(),'bytes in all',flush=True)
    print('Total',used(),flush=True)
if __name__=='__main__':
    if sys.argv[1:]==['--inventory']:inventory()
    elif sys.argv[1:]==['--fetch']:fetch()
    elif not sys.argv[1:]:print('Already received',used())
    else:raise ValueError('Options: --inventory, --fetch')
