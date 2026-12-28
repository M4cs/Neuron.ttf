"""Whitelist and deterministic packaging of the matched Wide baseline."""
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
frame.html editor.html proof.html wide.css smoke.py validate.py browsers.py'''.split()
SHARED = '''qa/browser.py qa/firecheck.py diffusion/caststudy/plan.json'''.split()
for base, paths in {
    'web':'brand.mjs grotesk.woff2 mono.woff2 licenses.txt',
    'latentweb':'icons.mjs style.css compose.css proof.css extras.html tape.mjs tape.py verify.py audit.py archive.py',
    'latent':'check.py grammar.py infer.py cast/grammar.json cast/inputs.json cast/cases.json cast/plan.json',
}.items():
    SHARED += ['diffusion/'+base+'/'+filename for filename in paths.split()]
for name in ('wide','wide96'):
    SHARED += [f'diffusion/latent/detail/{name}/'+filename for filename in
        'Latent.json Latent.ttf LatentTrace.ttf actors.u16 worlds.u16 fusion.u16 prior.json transition.u16 decoder.u8 route.u16 sampler.json'.split()]
OFFLINE = 'wide/Neuron-Wide.html wide/Neuron-Wide-proof.html wide/licenses.txt'.split()
RAW = [f'wide/site/Neuron-Wide-{w}.ttf' for w in (96,192)]
SITE = RAW + ['wide/site/'+f for f in 'index.html proof.html licenses.txt Neuron-Wide-96.woff2 Neuron-Wide-192.woff2'.split()]
DELIVERY = SITE + OFFLINE + ['wide/'+f for f in 'build.json transport-96.json transport-192.json'.split()]
EVIDENCE = ['RESULTS.md','wide/build.json','wide/transport-96.json','wide/transport-192.json']
EVIDENCE += ['check/wide/'+p for p in '''native.json chrome.json firefox.json desktop.png desktop96.png
layout-390.png dialog.png chrome-proof-192-4.png chrome-proof-edited-192-8.png
firefox-proof-192-4.png firefox-proof-edited-192-8.png firefox-offline-390-2-192-8.png'''.split()]
EVIDENCE += [f'check/wide/chrome-case-{i}-192-8.png' for i in range(12)]
FROZEN = dict(zip(('96','192'),(
    'f589e6d4c4757abb3ac2e21a1c1153b714fa4beed7fc3233bde66b4b25ecb7ca',
    '4b33c826119dfc58026de14afa1dca4bd18bc61e2e42567ce0179605cc4be913',
)))
def write_manifest(file, folder, names):
    (HERE/file).write_bytes(tools.manifest({p:(folder/p).read_bytes() for p in names}))

def package():
    meta=json.loads((HERE/'wide/build.json').read_bytes())
    assert meta['pair']=='wide' and meta['seed']==0 and meta['first']=='a blue toad driving a car'
    assert FROZEN == {k:v['source'] for k,v in meta['models'].items()}
    for k,v in FROZEN.items():
        assert v==tools.checksum((HERE/f'wide/site/Neuron-Wide-{k}.ttf').read_bytes())
    for kind in ['native','chrome','firefox']:
        test=json.loads((HERE/f'check/wide/{kind}.json').read_bytes())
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
        ('wideweb-source.zip',files,False),('wideweb-evidence.zip',EVIDENCE,False),
        ('Neuron-Wide.zip',OFFLINE+RAW+['RESULTS.md'],True),('wideweb-site.zip',SITE,True)]:
        checks[name]=tools.archive(name,names,flat)
        print(name,len(checks[name]),flush=True)
    tools.ROOT=PRESS
    checks['wideweb-rebuild.zip']=tools.archive('wideweb-rebuild.zip',SHARED+['diffusion/wideweb/'+file for file in files])
    (tools.OUT/'SHA256SUMS').write_bytes(tools.manifest(checks))
    print(tools.manifest(checks).decode('ascii'))

if __name__=='__main__':package()
