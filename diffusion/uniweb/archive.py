"""Whitelist and deterministic packaging of the matched Unified baseline."""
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
frame.html editor.html proof.html uni.css smoke.py validate.py browsers.py
gallery.css gallery.mjs gallerycheck.py transport.py routecheck.py'''.split()
SHARED = '''qa/browser.py qa/firecheck.py diffusion/scenestudy/plan.json research/unification-v1.json diffusion/latent/detail/unibank/split.json'''.split()
for base, paths in {
    'web':'brand.mjs grotesk.woff2 mono.woff2 licenses.txt',
    'latentweb':'icons.mjs style.css compose.css proof.css extras.html tape.mjs tape.py verify.py audit.py archive.py',
    'latent':'check.py grammar.py infer.py overgrammar.py',
}.items():
    SHARED += ['diffusion/'+base+'/'+filename for filename in paths.split()]
for name in ('unified','unified96'):
    SHARED += [f'diffusion/latent/detail/{name}/'+filename for filename in
        'Latent.json Latent.ttf LatentTrace.ttf Selector.ttf Selector.json actors.u16 worlds.u16 fusion.u16 prior.json transition.u16 decoder.u8 route.u16 sampler.json'.split()]
OFFLINE = 'unified/Neuron-Unified.html unified/Neuron-Unified-proof.html unified/Neuron-Unified-gallery.html unified/licenses.txt'.split()
RAW = [f'unified/site/Neuron-Unified-{w}.ttf' for w in (96,192)]
SITE = RAW + ['unified/site/'+f for f in 'index.html proof.html gallery.html licenses.txt Neuron-Unified-96.woff2 Neuron-Unified-192.woff2'.split()]
DELIVERY = SITE + OFFLINE + ['unified/'+f for f in 'build.json transport-96.json transport-192.json'.split()]
EVIDENCE = ['RESULTS.md','unified/build.json','unified/transport-96.json','unified/transport-192.json']
EVIDENCE += ['check/unified/'+p for p in '''native.json chrome.json firefox.json selectors.json transport.json gallery.json gallery-chrome-8.png gallery-firefox-4.png gallery-chrome-raw.png desktop.png desktop96.png
layout-390.png dialog.png chrome-proof-192-4.png chrome-proof-edited-192-8.png
firefox-proof-192-4.png firefox-proof-edited-192-8.png firefox-offline-390-2-192-8.png'''.split()]
EVIDENCE += [f'check/unified/chrome-case-{i}-192-8.png' for i in range(16)]
FROZEN = dict(zip(('96','192'),(
    '789fe140221e863743eb4ae6fc7ad64737f4f82711b560d59d409a4d8136bd0d',
    'a26a4e2e14fcd364f3b882c872a000aa7214cc2bde3c68a5f76e720c9bd8ee45',
)))
def write_manifest(file, folder, names):
    (HERE/file).write_bytes(tools.manifest({p:(folder/p).read_bytes() for p in names}))

def package():
    meta=json.loads((HERE/'unified/build.json').read_bytes())
    assert meta['pair']=='unified' and meta['seed']==0 and meta['first']=='a purple rabbit riding a motorbike through the mountains at sunset'
    assert FROZEN == {k:v['source'] for k,v in meta['models'].items()}
    for k,v in FROZEN.items():
        assert v==tools.checksum((HERE/f'unified/site/Neuron-Unified-{k}.ttf').read_bytes())
    for kind in ['native','chrome','firefox']:
        test=json.loads((HERE/f'check/unified/{kind}.json').read_bytes())
        assert test['sources']==FROZEN
        if kind=='native':assert test['exactDecodedSites']==69120000
        else:assert test['different']==test['gaps']==0
    selector=json.loads((HERE/'check/unified/selectors.json').read_bytes())
    assert selector['programs']==FROZEN and selector['allSpellings192']==17503200 and selector['allPairsPerFont']==306176
    sheet=json.loads((HERE/'check/unified/gallery.json').read_bytes())
    assert sheet['source']==FROZEN['192'] and sheet['different']==sheet['gaps']==0
    write_manifest('SOURCE.sha256', HERE, SOURCE)
    write_manifest('INPUTS.sha256', PRESS, SHARED)
    write_manifest('DELIVERY.sha256', HERE, DELIVERY)
    tools.OUT.mkdir(parents=True,exist_ok=True)
    tools.ROOT=HERE
    checks={}
    files=SOURCE+['SOURCE.sha256','INPUTS.sha256','DELIVERY.sha256']
    for name,names,flat in [
        ('uniweb-source.zip',files,False),('uniweb-evidence.zip',EVIDENCE,False),
        ('Neuron-Unified.zip',OFFLINE+RAW+['RESULTS.md'],True),('uniweb-site.zip',SITE,True)]:
        checks[name]=tools.archive(name,names,flat)
        print(name,len(checks[name]),flush=True)
    tools.ROOT=PRESS
    checks['uniweb-rebuild.zip']=tools.archive('uniweb-rebuild.zip',SHARED+['diffusion/uniweb/'+file for file in files])
    (tools.OUT/'SHA256SUMS').write_bytes(tools.manifest(checks))
    print(tools.manifest(checks).decode('ascii'))

if __name__=='__main__':package()
