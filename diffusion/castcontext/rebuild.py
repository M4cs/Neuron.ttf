"""Rebuild both verified review fonts with just Python's standard library, Node and the Cast field files."""
from pathlib import Path
import argparse,hashlib,lzma,json,subprocess
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'out'
MODEL='review25-edge9'
BANKS={'cast':MODEL,'cast96':MODEL+'96'}
COMMON=['actors.u16','worlds.u16','fusion.u16']
LOCAL=['prior.json','decoder.u8','codec.json']
FILES=['pairs.json','transition.u16','review.u16']
PROOF=['Latent.ttf','LatentTrace.ttf']
ARCHIVE=ROOT/'program.xz'
MANIFEST=ROOT/'program.json'
def sha(path):
    data=path.read_bytes()
    if path.suffix=='.json':
        data=json.dumps(json.loads(data),sort_keys=True,separators=(',',':')).encode('utf8')
    return hashlib.sha256(data).hexdigest()
def digest(path,keys):return {k:sha(path/k) for k in keys}
def pack(banks):
    # Only learned pair codes, transition quantiles and the review table. No tapes, prompts or rasters.
    program=OUT/MODEL
    chunks=[(program/key).read_bytes() for key in FILES]
    for d in BANKS.values():assert digest(OUT/d,FILES)==digest(program,FILES)
    ARCHIVE.write_bytes(lzma.compress(b''.join(chunks),preset=6))
    dist=dict(payload=sha(ARCHIVE),parts=[len(v) for v in chunks],hashes=digest(program,FILES),
       banks={key:digest(banks/key,LOCAL+COMMON) for key in BANKS},
       outputs={name:digest(OUT/name,PROOF) for name in BANKS.values()})
    MANIFEST.write_text(json.dumps(dist,sort_keys=True,indent=2)+'\n',encoding='utf8',newline='\n')
    print('Frozen program',ARCHIVE.stat().st_size,dist['payload'],flush=True)
def run(banks,dest):
    lock=json.loads(MANIFEST.read_bytes())
    assert sha(ARCHIVE)==lock['payload'],'Program digest differs'
    source=lzma.decompress(ARCHIVE.read_bytes())
    assert len(source)==sum(lock['parts'])
    for key,name in BANKS.items():
        bank=banks/key
        for f in LOCAL+COMMON:
            assert sha(bank/f)==lock['banks'][key][f],f'Wrong Cast bank {key}/{f}'
        out=dest/name
        out.mkdir(parents=True,exist_ok=True)
        p=0
        for file,n in zip(FILES,lock['parts'],strict=True):
            (out/file).write_bytes(source[p:p+n])
            p+=n
        assert digest(out,FILES)==lock['hashes']
        subprocess.run(['node','--max-old-space-size=4800','build.mjs',str(bank),str(bank),str(out)],cwd=ROOT,check=True)
        checks=digest(out,PROOF)
        assert checks==lock['outputs'][name],(checks,lock['outputs'][name])
        print(name,'visible + trace byte-exact',checks['Latent.ttf'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pack',action='store_true',help='Create the pinned source archive after full training and verification.')
    p.add_argument('--banks',type=Path,default=ROOT.parent/'latent/detail')
    p.add_argument('--out',type=Path,default=OUT/'rebuild')
    a=p.parse_args()
    if a.pack:pack(a.banks.resolve())
    run(a.banks.resolve(),a.out.resolve())
