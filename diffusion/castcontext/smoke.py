"""Shape the 768 fresh public text strings after the training-free rebuild. No test images are needed."""
from pathlib import Path
from types import SimpleNamespace
import hashlib,sys,json,argparse
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'latent'))
from infer import Sampler
from check import Font
from rebuild import BANKS,MODEL
import numpy as np

def read(path):return json.loads(path.read_bytes())
def digest(x):return hashlib.sha256(x).hexdigest()
def verify(out):
    meta=read(ROOT/'confirm-native.json')
    assert digest((ROOT/'transfer-panel.json').read_bytes())==meta['panel']
    cases=read(ROOT/'transfer-panel.json')['cases']
    for key,name in BANKS.items():
        s=2 if key=='cast' else 1
        pin=meta[MODEL][str(s)]
        path=out/name/'Latent.ttf'
        assert digest(path.read_bytes())==pin['font']
        font=Font(path)
        assert (font.W,font.H,font.meta['final'])==(96*s,64*s,9)
        # This is the original entropy formatter. It only receives the tape length, alphabet and seed.
        formatter=SimpleNamespace(meta=font.meta,alphabet=font.meta['alphabet'],n=font.meta['N'])
        lines=[Sampler.text(formatter,r['prompt'],seed) for r in cases for seed in range(r['firstSeed'],r['lastSeed']+1)]
        assert len(lines)==meta['rows']==768 and digest(('\n'.join(lines)+'\n').encode())==meta['lines']
        h=hashlib.sha256()
        for line in lines:h.update(font.shape(line).tobytes())
        assert h.hexdigest()==pin['sha256'],(name,h.hexdigest())
        print(name,len(lines),'strings',pin['cells'],'visible cells verified at default PLAY position, median',
              round(float(np.median(font.times)),3),'ms',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=ROOT/'out/rebuild')
    verify(p.parse_args().out)
