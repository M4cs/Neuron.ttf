"""Fetch a frozen offline teacher for a separate, private training control. No Python code from model repos."""
import os,sys,requests,hashlib,time,shutil,json,re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ID='black-forest-labs/FLUX.2-klein-4B'
REV='e7b7dc27f91deacad38e78976d1f2b499d76a294'
ROOT=Path(os.environ['NEURON_STORE'])/'broad'/'reference'
WEIGHTS=ROOT/'weights'
def verify(p,rec):
    if not p.is_file() or p.stat().st_size!=rec['size']:return False
    if 'lfs' in rec:
        with p.open('rb')as f:h=hashlib.file_digest(f,'sha256').hexdigest()
        return h==rec['lfs']['sha256']
    return hashlib.sha1(b'blob '+str(rec['size']).encode()+b'\0'+p.read_bytes()).hexdigest()==rec['blobId']
def download(rec,source=ID,revision=REV,destination=WEIGHTS):
    n=rec['rfilename']
    assert re.fullmatch('(?:[a-z_]+/)?[A-Za-z0-9_.-]+',n) and '..' not in n
    p=destination/n
    assert p.resolve()==p
    p.parent.mkdir(exist_ok=True)
    if verify(p,rec):return
    assert not p.exists()
    tmp=p.with_suffix(p.suffix+'.part')
    url='https://huggingface.co/'+source+'/resolve/'+revision+'/'+n
    for attempt in range(5):
        offset=tmp.stat().st_size if tmp.is_file() else 0
        if offset==rec['size'] and verify(tmp,rec):break
        if offset>=rec['size']:offset=0
        headers={'User-Agent':'NeuronPhotoResearch/1.0','Accept-Encoding':'identity'}
        if offset:headers['Range']='bytes='+str(offset)+'-'
        try:
            with requests.get(url,stream=True,timeout=(18,96),headers=headers)as req:
                if req.status_code not in (200,206):
                    print(n,req.status_code,flush=True)
                    if req.status_code in (401,403,404):raise ValueError('unavailable '+n)
                    time.sleep(2+attempt*2);continue
                if req.status_code==200:offset=0
                elif not req.headers.get('Content-Range','').startswith('bytes '+str(offset)+'-'):raise ValueError(n)
                with tmp.open('ab' if offset else 'wb')as f:
                    for chunk in req.iter_content(2**20):
                        if f.tell()+len(chunk)>rec['size']:raise ValueError('oversize')
                        f.write(chunk)
                        if f.tell()%(512*2**20)<len(chunk) and rec['size']>5e8:
                            print(n,round(f.tell()/1.e9,2),'GB',flush=True)
            if verify(tmp,rec):break
        except requests.RequestException as e:print(n,type(e).__name__,attempt,flush=True)
        time.sleep(2+attempt*2)
    else:raise RuntimeError(n)
    tmp.replace(p)
    print('verified',n,rec['size'],flush=True)
def fetch():
    assert sys.version_info>=(3,11) and ROOT.resolve()==ROOT
    assert ROOT.drive.upper()!='C:' and shutil.disk_usage(ROOT.parents[1]).free>36*2**30
    WEIGHTS.mkdir(exist_ok=True,parents=True)
    res=requests.get('https://huggingface.co/api/models/'+ID+'/revision/'+REV+'?blobs=true',timeout=45)
    res.raise_for_status()
    meta=res.json()
    assert meta['sha']==REV and meta['cardData']['license']=='apache-2.0' and meta['gated']==False
    plan=[s for s in meta['siblings'] if (s['rfilename'] in ['model_index.json','README.md','LICENSE.md'] or
            (s['rfilename'].split('/')[0]in ['vae','transformer','tokenizer','scheduler','text_encoder'] and
             s['rfilename'].endswith(('.safetensors','.jinja','.txt','.json'))))]
    assert 14e9<sum(x['size'] for x in plan)<16.2e9
    ordered=sorted(plan,key=lambda r:r['size'])
    receipt=dict(model=ID,revision=REV,files=ordered)
    manifest=ROOT/'metadata.json'
    if manifest.is_file():assert json.loads(manifest.read_bytes())==receipt
    else:manifest.write_text(json.dumps(receipt,indent=1),encoding='utf8')
    with ThreadPoolExecutor(3)as pool:list(pool.map(download,ordered))
    print('Done',len(plan),sum(x['size']for x in plan))
if __name__=='__main__':fetch()
