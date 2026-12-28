"""Reconstruct both verified fonts from the learned program without the training corpus, GPU, or Python packages."""
from pathlib import Path
import argparse,hashlib,json,lzma,subprocess
HERE=Path(__file__).resolve().parent
OUT=HERE/'out'
ARCHIVE=HERE/'program.xz'
REPORT=HERE/'program.json'
MODELS=['lookMode','look']
KEYS=['codec.json','decoder.u8','coarse/layout.json','coarse/layout.u16','coarse/prior.json','coarse/sampler.json',
      'coarse/transition.u16','fine/context.json','fine/expand.u16','fine/look.u16','fine/lookMode.u16','fine/median.u16','fine/prior.json']
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def read(path):return json.loads(path.read_bytes())
def expected(name):return read(HERE/(name+'-native.json'))['files']
def check(root,name):
    for key,ref in expected(name).items():
        path=root/name/key
        assert digest(path)==ref,('Font differs',name,key)
def pack():
    for name in MODELS:check(OUT,name)
    root=OUT/'frozen'
    pieces=[(root/k).read_bytes() for k in KEYS]
    payload=lzma.compress(b''.join(pieces),preset=6)
    ARCHIVE.write_bytes(payload)
    record=dict(sha256=digest(ARCHIVE),bytes=len(payload),
        tables={k:dict(bytes=len(part),sha256=digest(root/k)) for k,part in zip(KEYS,pieces)},
        models={k:expected(k) for k in MODELS})
    REPORT.write_bytes((json.dumps(record,sort_keys=True,indent=2)+'\n').encode())
    print('program bytes',len(payload),flush=True)
def run(dest):
    record=read(REPORT)
    assert digest(ARCHIVE)==record['sha256'] and record['bytes']==ARCHIVE.stat().st_size
    assert sorted(record['tables'])==sorted(KEYS)
    content=lzma.decompress(ARCHIVE.read_bytes())
    bank=dest/'bank'
    p=0
    for key in KEYS:
        path=bank/key
        path.parent.mkdir(parents=True,exist_ok=True)
        size=record['tables'][key]['bytes']
        path.write_bytes(content[p:p+size])
        p+=size
        assert digest(path)==record['tables'][key]['sha256'],key
    assert p==len(content)
    for name in MODELS:
        assert expected(name)==record['models'][name]
        target=dest/name
        target.mkdir(parents=True,exist_ok=True)
        subprocess.run(['node','--max-old-space-size=4400','build.mjs',str(bank),str(target),name,'--trace'],cwd=HERE,check=True)
        check(dest,name)
        print(name,'exact font, sidecar and both traces',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pack',action='store_true',help='Regenerate the compact model after the full native study has passed.')
    p.add_argument('--dest',type=Path,default=OUT/'rebuild')
    opts=p.parse_args()
    if opts.pack:pack()
    run(opts.dest.resolve())
