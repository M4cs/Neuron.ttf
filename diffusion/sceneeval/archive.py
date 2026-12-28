"""Compact per-image and per-prompt tables. No art or font bytes are stored."""
import hashlib,json,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BUNDLE=ROOT/'readings.zip'
INDEX=ROOT/'archive.json'
def digest(data):return hashlib.sha256(data).hexdigest()
def selected():
    # Explicit metric files only. Do not package incidental scratch folders.
    names=['balanced','teacher','additive','quantized','style','focus','focus-field','focus-vq']
    files=[]
    for s in (1,2):
        for k in ['calibrated','sensitivity','palm']:files.append(f'{k}-{s}.csv')
    for k in names:
        files.append(f'panels/{k}/results.json')
        for s in (1,2):
            for stem in ['predicted','palm']+(['diagnostic'] if k!='style' else []):files.append(f'panels/{k}/{stem}-{s}.csv')
            files.append(f'panels/{k}/palm-{s}.json')
            if k.startswith('focus'):files.append(f'panels/{k}/deltas-{s}.json')
    return sorted(files)
def pack():
    trace={}
    with zipfile.ZipFile(BUNDLE,'w') as z:
        for name in selected():
            data=(ROOT/name).read_bytes()
            meta=zipfile.ZipInfo(name,date_time=(2026,12,28,0,0,0))
            meta.create_system=0
            z.writestr(meta,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=8)
            trace[name]=digest(data)
    summary=dict(sha256=digest(BUNDLE.read_bytes()),files=trace)
    INDEX.write_bytes((json.dumps(summary,indent=2,sort_keys=True)+'\n').encode())
def verify(expand=False):
    info=json.loads(INDEX.read_bytes())
    assert digest(BUNDLE.read_bytes())==info['sha256']
    with zipfile.ZipFile(BUNDLE,'r') as z:
        assert sorted(z.namelist())==selected()
        for name in selected():
            expected=info['files'][name];data=z.read(name);path=ROOT/name
            assert digest(data)==expected
            if path.exists():assert digest(path.read_bytes())==expected,(name,'existing table has changed')
            elif expand:
                path.parent.mkdir(parents=True,exist_ok=True)
                with path.open('xb') as f:f.write(data)
    print(len(selected()),'tables',BUNDLE.stat().st_size,'bytes')
if __name__=='__main__':
    if '--pack' in sys.argv:pack()
    verify('--expand' in sys.argv)
