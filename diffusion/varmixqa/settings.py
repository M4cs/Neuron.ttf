"""CPU paths and frozen inputs for the Varstudent audit."""
from pathlib import Path
import json,hashlib,sys,os
for k in ('OPENBLAS','OMP','MKL','NUMEXPR'):os.environ[k+'_NUM_THREADS']='1'
os.environ['CUDA_VISIBLE_DEVICES']='-1'
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
SRC=ROOT.parent/'latent'
D=SRC/'detail'
MIX=D/'vardata/mixture'
sys.path[:0]=[str(SRC),str(ROOT.parent)]
import numpy as np
def get(path):return json.loads(Path(path).read_bytes())
def sha(x):return hashlib.sha256(x).hexdigest()
def digest(path):
    with path.open('rb') as f:
        h=hashlib.sha256()
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def put(path,obj):path.write_bytes((json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n').encode())
PANEL=get(ROOT/'panel.json')
assert digest(ROOT/'panel.json')=='1d1c2a7416d8a596826b9f2db552baccaa3e3c0651feced02ef3361e05248ace'
MODELS=PANEL['base'],PANEL['student']
def directory(name):
    if not name.replace('-','').replace('_','').isalnum():raise ValueError('Expected a simple subfolder')
    path=ROOT/name
    path.mkdir(exist_ok=True)
    return path
def tasks():
    for q in PANEL['prompts']:yield 'primary',q
    for noun,act,place,light,text in PANEL['prompts']:
        if 'at the beach' in text:
            yield 'wording',[noun,act,place,light,text.replace('at the beach','on a beach')]
def hashes(folder):
    return {filename:digest(folder/filename) for filename in ['Latent.ttf','Selector.ttf','Selector.json','Latent.json','prior.json','decoder.u8','actors.u16','worlds.u16','route.u16','fusion.u16','transition.u16','independent.u16','training.npz'] if (folder/filename).exists()}
