"""Package the two tested landscape labs and native traces. Explicit paths only."""
from pathlib import Path
import sys,json
from importlib.util import spec_from_file_location,module_from_spec
HERE=Path(__file__).resolve().parent
PRESS=HERE.parents[1]
SPEC=spec_from_file_location('lab_packager',HERE.parent/'latentweb/archive.py')
tools=module_from_spec(SPEC)
SPEC.loader.exec_module(tools)
tools.OUT=HERE/'check/release'
SOURCE='''README.md RESULTS.md archive.py requirements.txt check_files.py
build.mjs pack.py model.mjs tape.mjs tapes.mjs audit.py browsers.py ui.js
frame.html editor.html proof.html sky.css smoke.py'''.split()
SHARED=['qa/browser.py','qa/firecheck.py']
for base,paths in {
 'web':'brand.mjs grotesk.woff2 mono.woff2 licenses.txt',
 'latentweb':'icons.mjs style.css proof.css extras.html archive.py',
 'latent':'check.py detail.py skycheck.py'
}.items():
    SHARED+=['diffusion/'+base+'/'+file for file in paths.split()]
FROZEN={
 'baseline':('sky-loop','Neuron-Sky','e73f91bb0ead202499f82e5a76ee0dc89d84aba29b3094be827799772584a690'),
 'variational':('sky-v','Neuron-Sky-V','94987d378d16a4423ef7b4b81851701f232e0171fd287e7ed1b5f15cd677e3c6')
}
def write(file,folder,names):
    (HERE/file).write_bytes(tools.manifest({p:(folder/p).read_bytes() for p in names}))

def package():
    delivery=[]
    evidence=['RESULTS.md']
    shared=SHARED[:]
    reviewed=[]
    for folder,(model,stem,sha) in FROZEN.items():
        dest=HERE/folder
        meta=json.loads((dest/'build.json').read_bytes())
        assert meta['model']==model and meta['transport']['source']==sha
        assert tools.checksum((dest/'site/Neuron-Sky.ttf').read_bytes())==sha
        shared+=[f'diffusion/latent/detail/{model}/'+f for f in '''Sky.ttf Sky.json Parents.ttf Children.ttf decoder.u8
coarse/layout.json coarse/layout.u16 coarse/prior.json coarse/transition.u16
fine/expand.u16 fine/prior.json fine/transition.u16'''.split()]
        reports=[]
        for k in ['chrome','firefox','native']:
            rec=json.loads((dest/f'checks/{k}.json').read_bytes())
            if k=='native':assert rec['font']==sha and rec['pixelsExact']==43450368
            else:assert rec['source']==sha and rec['different']==rec['gaps']==0
            reports.append(f'checks/{k}.json')
        local=[stem+'.html',stem+'-proof.html','licenses.txt']
        site=['site/'+s for s in 'Neuron-Sky.ttf Neuron-Sky.woff2 index.html proof.html licenses.txt'.split()]
        assets=['build.json','transport.json']
        delivery+=[folder+'/'+file for file in local+site+assets]
        evidence+=[folder+'/'+file for file in reports+assets]
        evidence+=[folder+'/checks/'+file for file in '''chrome-offline-1440-192-16.png
chrome-site-192-4.png chrome-proof-192-8.png chrome-proof-edited-192-16.png
firefox-proof-192-4.png firefox-proof-edited-192-16.png firefox-offline-390-2-192-16.png'''.split()]
        reviewed.append((stem+'.zip',[folder+'/'+f for f in local+['site/Neuron-Sky.ttf']]+['RESULTS.md'],True))
        reviewed.append((stem+'-site.zip',[folder+'/'+f for f in site],True))
    write('SOURCE.sha256',HERE,SOURCE)
    write('INPUTS.sha256',PRESS,shared)
    write('DELIVERY.sha256',HERE,delivery)
    tools.OUT.mkdir(parents=True,exist_ok=True)
    tools.ROOT=HERE
    checks={}
    files=SOURCE+['SOURCE.sha256','INPUTS.sha256','DELIVERY.sha256']
    for name,names,flat in reviewed+[('skyweb-source.zip',files,False),('skyweb-evidence.zip',evidence,False)]:
        checks[name]=tools.archive(name,names,flat)
        print(name,len(checks[name]),flush=True)
    tools.ROOT=PRESS
    checks['skyweb-rebuild.zip']=tools.archive('skyweb-rebuild.zip',shared+['diffusion/skyweb/'+file for file in files])
    (tools.OUT/'SHA256SUMS').write_bytes(tools.manifest(checks))
    print(tools.manifest(checks).decode('ascii'))
if __name__=='__main__':package()
