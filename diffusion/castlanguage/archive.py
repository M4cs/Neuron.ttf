"""Archive only reviewed sources, native proof and measurements."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import json
here=Path(__file__).resolve().parent
spec=spec_from_file_location('package_helpers',here.parent/'latentweb/archive.py')
t=module_from_spec(spec)
spec.loader.exec_module(t)
t.ROOT=here
t.OUT=here/'release'
SOURCE='''README.md PROTOCOL.md WordNet-LICENSE.txt fit.psv dev.psv test.psv stress.psv
freeze.json start.json candidate.json learn.py support.py reader.py audit.py score.py
pack.py proof.py proof.css archive.py compile.mjs frontend.mjs frozen/build.mjs frozen/composer.mjs'''.split()
REPORT='''canonical.json training.json calibration.json frontend.json model.json weights.npz frozen.json
contrasts.json scores.json images.json nonce.json examples.json predictions.csv divergences.json transport.json
selection.bin trace.u16.zlib browser/chrome.json browser/firefox.json browser/chrome-8.png browser/firefox-8.png
browser/chrome-4.png browser/firefox-4.png browser/mobile.png'''.split()
EVIDENCE=['README.md','WordNet-LICENSE.txt']+['sense/'+f for f in REPORT]
DEMO=['README.md','WordNet-LICENSE.txt','licenses.txt','sense/Neuron-Cast-Verbs.html','sense/Latent.ttf','sense/browser/chrome-8.png']
if __name__=='__main__':
    t.OUT.mkdir(exist_ok=True)
    (here/'licenses.txt').write_bytes((here.parent/'web/licenses.txt').read_bytes())
    for f,s in json.loads((here/'candidate.json').read_bytes()).items():
        assert t.checksum((here/'sense'/f).read_bytes())==s,f
    for name in ['chrome','firefox']:
        report=json.loads((here/'sense/browser'/f'{name}.json').read_bytes())
        assert report['page']==t.checksum((here/'sense/Neuron-Cast-Verbs.html').read_bytes())
    (here/'SOURCE.sha256').write_bytes(t.manifest({p:(here/p).read_bytes() for p in SOURCE}))
    files={}
    for name,items,flat in [('castlanguage-source.zip',SOURCE+['SOURCE.sha256'],False),
                            ('castlanguage-evidence.zip',EVIDENCE,False),('Neuron-Cast-Verbs.zip',DEMO,True)]:
        files[name]=t.archive(name,items,flat)
    (t.OUT/'SHA256SUMS').write_bytes(t.manifest(files))
    print(t.manifest(files).decode())
