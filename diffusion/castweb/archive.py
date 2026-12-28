"""Whitelist and deterministic packaging of the matched Cast baseline."""
from pathlib import Path
import sys, json
from importlib.util import spec_from_file_location,module_from_spec

HERE = Path(__file__).resolve().parent
PRESS = HERE.parents[1]
SPEC = spec_from_file_location('lab_packager',HERE.parent/'latentweb/archive.py')
tools = module_from_spec(SPEC)
SPEC.loader.exec_module(tools)
tools.OUT = HERE/'check/release'

SOURCE = '''README.md RESULTS.md archive.py requirements.txt check_files.py
build.mjs pack.py syntax.mjs syntax-test.mjs ui.js controls.mjs
frame.html editor.html proof.html cast.css smoke.py validate.py browsers.py'''.split()
SHARED = '''qa/browser.py qa/firecheck.py diffusion/caststudy/plan.json'''.split()
for base, paths in {
    'web':'brand.mjs grotesk.woff2 mono.woff2 licenses.txt',
    'latentweb':'icons.mjs style.css compose.css proof.css extras.html tape.mjs tape.py verify.py audit.py archive.py',
    'latent':'check.py grammar.py infer.py cast/grammar.json cast/inputs.json cast/cases.json cast/plan.json',
}.items():
    SHARED += ['diffusion/'+base+'/'+filename for filename in paths.split()]
for name in ('cast','cast96'):
    SHARED += [f'diffusion/latent/detail/{name}/'+filename for filename in
        'Latent.json Latent.ttf LatentTrace.ttf actors.u16 worlds.u16 fusion.u16 prior.json transition.u16 decoder.u8'.split()]
OFFLINE = 'out/Neuron-Cast.html out/Neuron-Cast-proof.html out/licenses.txt'.split()
RAW = [f'out/site/Neuron-Cast-{w}.ttf' for w in (96,192)]
SITE = RAW + ['out/site/'+f for f in 'index.html proof.html licenses.txt Neuron-Cast-96.woff2 Neuron-Cast-192.woff2'.split()]
DELIVERY = SITE + OFFLINE + ['out/'+f for f in 'build.json transport-96.json transport-192.json'.split()]
EVIDENCE = ['RESULTS.md','out/build.json','out/transport-96.json','out/transport-192.json']
EVIDENCE += ['check/out/'+p for p in '''native.json chrome.json firefox.json desktop.png desktop96.png
layout-390.png dialog.png chrome-proof-192-4.png chrome-proof-edited-192-8.png
firefox-proof-192-4.png firefox-proof-edited-192-8.png firefox-offline-390-2-192-8.png'''.split()]
EVIDENCE += [f'check/out/chrome-case-{i}-192-8.png' for i in range(12)]
FROZEN = dict(zip(('96','192'),(
    '9468f6fab34a0f565b03228037772717ce0392d3472c0a3fe2227098f1d1d27a',
    '94774d1ed2c2c6ebfe0dca32b5da0b1925c3cb7f77dd521b73dc9b5e1bf704f4',
)))
def write_manifest(file, folder, names):
    (HERE/file).write_bytes(tools.manifest({p:(folder/p).read_bytes() for p in names}))

def package():
    meta=json.loads((HERE/'out/build.json').read_bytes())
    assert meta['pair']=='cast' and meta['seed']==0 and meta['first']=='a blue toad driving a car'
    assert FROZEN == {k:v['source'] for k,v in meta['models'].items()}
    for k,v in FROZEN.items():
        assert v==tools.checksum((HERE/f'out/site/Neuron-Cast-{k}.ttf').read_bytes())
    for kind in ['native','chrome','firefox']:
        test=json.loads((HERE/f'check/out/{kind}.json').read_bytes())
        assert test['sources']==FROZEN
        if kind=='native':assert test['exactDecodedSites']==13824000
        else:assert test['different']==test['gaps']==0
    write_manifest('SOURCE.sha256', HERE, SOURCE)
    write_manifest('INPUTS.sha256', PRESS, SHARED)
    write_manifest('DELIVERY.sha256', HERE, DELIVERY)
    tools.OUT.mkdir(parents=True,exist_ok=True)
    tools.ROOT=HERE
    checks={}
    files=SOURCE+['SOURCE.sha256','INPUTS.sha256','DELIVERY.sha256']
    for name,names,flat in [
        ('castweb-source.zip',files,False),('castweb-evidence.zip',EVIDENCE,False),
        ('Neuron-Cast.zip',OFFLINE+RAW+['RESULTS.md'],True),('castweb-site.zip',SITE,True)]:
        checks[name]=tools.archive(name,names,flat)
        print(name,len(checks[name]),flush=True)
    tools.ROOT=PRESS
    checks['castweb-rebuild.zip']=tools.archive('castweb-rebuild.zip',SHARED+['diffusion/castweb/'+file for file in files])
    (tools.OUT/'SHA256SUMS').write_bytes(tools.manifest(checks))
    print(tools.manifest(checks).decode('ascii'))

if __name__=='__main__':package()
