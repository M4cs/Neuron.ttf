"""Package only the frozen experiment and the selected proof."""
from pathlib import Path
import sys, json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'latentweb'))
from importlib.util import spec_from_file_location,module_from_spec
spec=spec_from_file_location('archive_helpers',HERE.parent/'latentweb/archive.py')
tools=module_from_spec(spec)
spec.loader.exec_module(tools)
tools.ROOT=HERE
tools.OUT=HERE/'release'
SOURCE='''README.md PROTOCOL.md WordNet-LICENSE.txt archive.py
fit.psv test.psv replication.psv freeze.json replication.json
fit.py senses.py evaluate.py cues.py compile.mjs frontend.mjs frozen/build.mjs frozen/composer.mjs
pack.py proof.py proof.css'''.split()
DEMO=['README.md','WordNet-LICENSE.txt','pooled2/Neuron-Predicates.html','pooled2/Latent.ttf','pooled2/browser/chrome-8.png']
EVIDENCE=['README.md','WordNet-LICENSE.txt','pooled2/cues.json']
for tag in ('primary','pooled2'):
    EVIDENCE += [tag+'/'+p for p in '''canonical.json training.json model.json weights.npz frontend.json
    predictions.csv fresh-predictions.csv scores.json fresh-scores.json examples.json fresh-examples.json
    nonce.json images.json transport.json'''.split()]
EVIDENCE += ['pooled2/browser/'+p for p in '''chrome.json firefox.json chrome-0.png chrome-4.png chrome-8.png
firefox-4.png firefox-8.png mobile.png'''.split()]
if __name__=='__main__':
    tools.OUT.mkdir(exist_ok=True)
    assert tools.checksum((HERE/'pooled2/Latent.ttf').read_bytes())=='d2c9f3f44ce2ea5c7b0058082110f7d168a65a00d89cddc415202c5543de1c7b'
    (HERE/'SOURCE.sha256').write_bytes(tools.manifest({p:(HERE/p).read_bytes() for p in SOURCE}))
    checks={}
    for file,names,flat in [('language-source.zip',SOURCE,False),('language-evidence.zip',EVIDENCE,False),
                            ('Neuron-Predicates.zip',DEMO,True)]:
        checks[file]=tools.archive(file,names,flat)
    (tools.OUT/'SHA256SUMS').write_bytes(tools.manifest(checks))
    print(tools.manifest(checks).decode('ascii'))
