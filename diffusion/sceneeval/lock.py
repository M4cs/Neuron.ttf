"""Bind the evaluated readers and rules before looking at any plan sidecar."""
from record import *
sources=['record.py','protocol.json','network.py','fault.py','shine.py','stress.py','predict.py','local.py',
         'controls.mjs','vectors.mjs','challenge.mjs','relight.mjs','score.py','calibrate.py','challenge.py',
         'panel.py','suite.py','palm.py','lock.py']
items=sorted([ROOT/k for k in sources]+list(ROOT.glob('*.pt')))
assert len(items)==len(sources)+30
hashes={p.name:sha(p) for p in items}
path=ROOT/'frozen.json'
if path.exists():assert hashes==read(path)
else:save(path,hashes)
print('frozen',sha(path))
