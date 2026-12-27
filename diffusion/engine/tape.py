"""Turn an existing one-symbol tape into a two-symbol-per-site tape.
The second independently shuffled channel supplies posterior random bits.
"""
from pathlib import Path
import json,hashlib,sys
def make(root,n):
    spec=json.loads((root/'spec.json').read_bytes())
    alphabet=spec['alphabet']
    tape=(root/'noise.txt').read_text().strip()
    high=tape[::spec.get('channels',1)]
    assert len(high)==spec['w']*spec['h']
    # Reproducible, platform-independent second channel for the reference tape.
    low=hashlib.shake_256(b'Neuron sampler, independent draw stream v1').digest(len(high))
    data=''.join(a+alphabet[b%len(alphabet)] for a,b in zip(high,low)) if n==2 else high
    spec['channels']=n
    (root/'spec.json').write_text(json.dumps(spec,separators=(',',':')),encoding='utf8')
    (root/'noise.txt').write_bytes(data.encode('ascii'))
if __name__=='__main__': make(Path(sys.argv[1]),int(sys.argv[2]))
