"""Offline CPU-only recompilation from fixed arrays with independent readback."""
import argparse,hashlib,json,sys,subprocess,os
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['MKL_NUM_THREADS']='1'
import numpy as np
from audit_export import score,read,sha

ROOT=Path(__file__).resolve().parent
def command(*args):
    subprocess.run([str(a) for a in args],cwd=ROOT,check=True)
def emit(bank,dest,base):
    spec=read(dest/'prior.json')
    assert sha(bank/'decoder.u8')==spec['decoder']
    assert sha(base/'weights.npz')==read(dest/'sampler.json')['weights']
    score(base,dest)
    if spec.get('composition'):
        for name,expected in read(dest/'lock.json').items():
            assert sha(dest/name)==expected,('Damaged input',dest/name)
    elif not spec.get('project'):
        with np.load(base/'training.npz') as a:a['assignments'].astype('<u2').tofile(dest/'clusters.u16')
    for flags in [[],['--independent']]:
        command('node','--max-old-space-size=5200','build.mjs',bank,dest,'--layers','--trace',*flags)
    if (dest/'validation.json').exists():
        sealed=read(dest/'validation.json')
        assert sha(dest/'Latent.ttf')==sealed['ttf']
        assert sha(dest/'LatentTrace.ttf')==sealed['trace']
        assert sha(dest/'Selector.ttf')==sealed['selector']['font']
    return sha(dest/'Latent.ttf')
def proof(bank,d,seeds=1):
    command(sys.executable,'-B','-X','utf8','infer.py',bank,d,'--seeds',seeds)
def run(a):
    folder=ROOT/'design/fit/split';base=folder.parent/'pose';bank=folder.parent/'b2k2048'
    print('Compositional model',emit(bank,folder,base),flush=True)
    proof(bank,folder)
    if a.exhaustive:
        command(sys.executable,'-B','-X','utf8','validate.py',folder,'--stages','--preserve')
    if a.browser:
        command(sys.executable,'-B','-X','utf8','matrix.py',folder)
    if a.study:
        for root in ['fit','transfer']:
            d=ROOT/'design'/root/'pose';bank=d.parent/'b2k2048'
            print(root,emit(bank,d,d),flush=True)
            proof(bank,d,3)
        for experiment in ['compare','coherent']:
            dest=ROOT/'audit'/experiment
            comp=read(dest/'metrics.json')
            for name,quantizer in [('low','b4k2048'),('mid','b2k512'),('pixel','b1k32')]:
                d=dest/name
                sha256=emit(ROOT/quantizer,d,d)
                assert sha256==comp['models'][name]['free']['neural']['fontHash']
                proof(ROOT/quantizer,d,3)
    print('Rebuild verified.',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--exhaustive',action='store_true')
    p.add_argument('--browser',action='store_true')
    p.add_argument('--study',action='store_true')
    run(p.parse_args())
