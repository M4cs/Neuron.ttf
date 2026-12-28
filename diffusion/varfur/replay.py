"""Check the immutable bundle, reproduce the source bytes and the CPU probes."""
from pathlib import Path
import hashlib,subprocess,os,sys,json
os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1',CUDA_VISIBLE_DEVICES='-1')
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parent
os.chdir(root)
def run(*args):subprocess.run(list(args),check=True)
def sha(path):
    with Path(path).open('rb') as f:
        h=hashlib.sha256()
        for buf in iter(lambda:f.read(1<<20),b''):h.update(buf)
    return h.hexdigest()
run('node','verify.mjs')
for name,h in json.loads(Path('sources.json').read_bytes()).items():
    path=Path(name)
    if path.suffix in {'.mjs','.py','.json'}:
        actual=hashlib.sha256(path.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
    else:actual=sha(path)
    if actual!=h:raise ValueError('Source digest drift in '+str(path))
if Path('out2x').is_dir():run('node','generate.mjs','--check')
else:run('node','generate.mjs')
assert json.loads(Path('expected.json').read_bytes())==json.loads(Path('out2x/manifest.json').read_bytes())
run(sys.executable,'-B','audit.py','--heads','--check')
sys.path.insert(0,str(root.parent))
import varfur as src
import numpy as np
d=src.load(verify=True)
for split in ('train','test_pose','test_design','test_both'):
    row=next(q for q in d.rows if q['split']==split)
    a=src.render(row,parts=True)
    b=src.render(dict(row,facing='right'),parts=True)
    assert all(np.array_equal(i[:,::-1],j) for i,j in zip(a[:4],b[:4]))
    assert all(b[4][key]==[95-u,v] for key,(u,v) in a[4].items())
    try:src.render_train(row)
    except ValueError:assert split!='train'
    else:assert split=='train'
print('All frozen layers, controls, held partitions, mirrored render, and CPU fit checks passed.')
