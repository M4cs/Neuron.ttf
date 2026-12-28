"""Sample, verify and query only pinned PD12M metadata shards."""
from pathlib import Path
import os,hashlib,json,re,time,sys,requests
from concurrent.futures import ThreadPoolExecutor
STORE=Path(os.environ.get('NEURON_STORE','E:/Glyphs/Neuron-Research'))
sys.path.insert(0,str(STORE/'deps'))
import duckdb
ROOT=STORE/'pd12'
META=ROOT/'catalog'
META.mkdir(exist_ok=True,parents=True)
VERSION='867988b01138799b89d3ffdd5b4f7e1455951f32'
HF='https://huggingface.co'
URL=f'{HF}/datasets/Spawning/PD12M/resolve/{VERSION}/'
INDEX=f'{HF}/api/datasets/Spawning/PD12M/tree/{VERSION}/metadata'
sha=lambda v:hashlib.sha256(v).hexdigest()
def read(p):return json.loads(p.read_bytes())
def put(p,b):p.write_text(json.dumps(b,ensure_ascii=False,indent=1)+'\n','utf8',newline='\n')
def get(url):
    a=requests.get(url,timeout=(12,45),headers={'User-Agent':'NeuronResearch (private model training metadata review, PD12M)'})
    if a.status_code!=200:raise RuntimeError((a.status_code,url[:160]))
    return a.content
def index():
    p=ROOT/'index.json'
    if not p.exists():p.write_bytes(get(INDEX))
    return read(p)
def cli():
    files=index()
    indices=list(map(int,sys.argv[1:]))
    assert len(set(indices))==len(indices) and all(0<=i<len(files) for i in indices)
    def fetch(i):
        entry=files[i]
        assert re.fullmatch(r'metadata/pd12m\.\d{3}\.parquet',entry['path'])
        p=META/Path(entry['path']).name
        if not p.is_file():
            for delay in (1,3,9,18):
                try:
                    buf=get(URL+entry['path'])
                    break
                except Exception:
                    if delay==18:raise
                    time.sleep(delay)
            assert len(buf)==entry['size'] and sha(buf)==entry['lfs']['oid']
            p.write_bytes(buf)
        assert sha(p.read_bytes())==entry['lfs']['oid']
        return p
    with ThreadPoolExecutor(3) as pool:
        for file in pool.map(fetch,indices):
            with duckdb.connect(config={'threads':2}) as db:
                if file==META/'pd12m.000.parquet':
                    print([q[0] for q in db.execute('select * from read_parquet(?) limit 1',[str(file)]).description])
                    print(db.fetchone())
                counts=db.execute('select source, count(*) as n from read_parquet(?) group by source order by n desc limit 12',[str(file)]).fetchall()
                if len(indices)<10 or int(file.name.split('.')[1])%10==0:print(file.name,counts,flush=True)
if __name__=='__main__':cli()
