"""Create reviewed, deterministic archives. No directory globbing or profiles."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import json

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'check/release'
SOURCE='''README.md RESULTS.md archive.py
build.mjs pack.py icons.mjs controls.mjs syntax.mjs tape.mjs ui.js
frame.html editor.html extras.html proof.html style.css compose.css proof.css detail.css
syntax-test.mjs audit.py tape.py verify.py firefox.py variants.py precision.py
timing.py raster.py gallery.py gallery.css'''.split()
OFFLINE=['labContext/Neuron-Latent-lab.html','labContext/Neuron-Latent-proof.html',
         'labContext/site/Neuron-Latent.ttf','check/labContext/gallery.html','RESULTS.md']
EVIDENCE=['RESULTS.md','labContext/transport.json','labContext/build.json','check/lab192/raster.json']
EVIDENCE+=['check/labContext/'+name for name in (
    'chrome-1440.png','chrome-390.png','chrome-proof.png','firefox-editor.png','firefox-offline-390.png',
    'firefox-proof.png','gallery-0.png','gallery-4.png','gallery-8.png')]
for browser in ['chrome','firefox']:
    EVIDENCE.append(f'check/lab96/{browser}-seams.json')
    EVIDENCE.extend(f'check/labContext/{browser}-{name}.json' for name in ['precision','seams','timing'])

def checksum(data):
    return sha256(data).hexdigest()

def manifest(entries):
    return ''.join(checksum(data)+'  '+name+'\n' for name,data in sorted(entries.items())).encode('ascii')

def archive(file,items,flatten=False):
    entries={}
    for path in items:
        source=(ROOT/path).resolve()
        assert source.is_relative_to(ROOT)
        name=source.name if flatten else path
        assert name not in entries
        entries[name]=source.read_bytes()
    entries['SHA256SUMS']=manifest(entries)
    path=OUT/file
    with ZipFile(path,'w') as z:
        for name,data in sorted(entries.items()):
            item=ZipInfo(name,(2026,1,1,0,0,0))
            item.create_system=3
            item.external_attr=0o100644<<16
            z.writestr(item,data,compress_type=ZIP_DEFLATED,compresslevel=6)
    with ZipFile(path) as z:
        assert z.testzip() is None
        assert z.namelist()==sorted(entries)
        for name,data in entries.items():
            assert z.read(name)==data
    return path.read_bytes()

if __name__=='__main__':
    OUT.mkdir(exist_ok=True,parents=True)
    raw=checksum((ROOT/OFFLINE[2]).read_bytes())
    assert raw=='1367c17d39a9042f0043a764d4cae8dc1fedd64a39094d2c94b9709f83ffb59c'
    for name in EVIDENCE:
        if name.startswith('check/labContext/') and name.endswith('.json'):
            assert json.loads((ROOT/name).read_bytes())['source']==raw
    (ROOT/'SOURCE.sha256').write_bytes(manifest({name:(ROOT/name).read_bytes() for name in SOURCE}))
    checks={}
    for file,items,flat in [('latentweb-source.zip',SOURCE,False),
                            ('Neuron-Latent-context.zip',OFFLINE,True),
                            ('latentweb-evidence.zip',EVIDENCE,False)]:
        checks[file]=archive(file,items,flat)
    (OUT/'SHA256SUMS').write_bytes(manifest(checks))
    print(manifest(checks).decode('ascii'))
