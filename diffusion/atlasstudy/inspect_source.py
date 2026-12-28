"""Bounded reads of directly addressed, public upstream files. Never log signed data URLs."""
import requests,hashlib,json,struct,pathlib
from urllib.parse import urlsplit
ROOT=pathlib.Path(__file__).resolve().parent
RAW=ROOT/'raw'
RAW.mkdir(exist_ok=True)
SLUG='Angais/pixel-art-atlas-1.4m'
REV='bf78f8c8cbafa6d07718111a94d41e2dd79ddaa7'
BASE='https://huggingface.co/datasets/'+SLUG+'/resolve/'+REV+'/'
META='https://huggingface.co/api/datasets/'+SLUG+'/revision/'+REV+'?blobs=true'
ZIP='pixel-art-16x16-1.4m.zip'
session=requests.Session()
session.trust_env=False
def digest(x):return hashlib.sha256(x).hexdigest()
def request(url,cap,headers={}):
    with session.get(url,headers={'Accept-Encoding':'identity',**headers},timeout=20,stream=True) as r:
        host=urlsplit(r.url).hostname
        assert host=='huggingface.co' or host.endswith('.huggingface.co') or host.endswith('.hf.co')
        assert r.status_code in (200,206),(host,r.status_code)
        assert int(r.headers.get('Content-Length',0))<=cap,(host,r.status_code,r.headers.get('Content-Length'),cap)
        raw=r.raw.read(cap+1)
        assert len(raw)<=cap
        return raw,r.headers.get('Content-Range')
def metadata():
    path=ROOT/'metadata.json'
    if not path.exists():
        if __name__!='__main__':raise FileNotFoundError('Run inspect_source.py first to pin the public source')
        path.write_bytes(request(META,300000)[0])
    m=json.loads(path.read_bytes())
    assert m['sha']==REV and m['id']==SLUG
    return {row['rfilename']:row for row in m['siblings']}
FILES=metadata()
def part(name,start,length):
    limit=FILES[name]['size']
    assert 0<=start<limit and 0<length<=4*1024**2 and start+length<=limit
    bounds=f'{start}-{start+length-1}'
    x,r=request(BASE+name,length,{'Range':'bytes='+bounds})
    assert r==f'bytes {bounds}/{limit}' and len(x)==length,(r,bounds,limit)
    return x
def main():
    for k in ['README.md','LICENSE']:
        raw,_=request(BASE+k,8192)
        assert len(raw)==FILES[k]['size']
        assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==FILES[k]['blobId']
        (RAW/k).write_bytes(raw)
        print(k,len(raw),digest(raw),flush=True)
        if k=='LICENSE':print(raw.decode(),flush=True)
if __name__=='__main__':main()
