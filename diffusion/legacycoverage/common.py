"""Read-only release and suite access. All derived files live under this directory."""
import os,sys,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['MKL_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import numpy as np
import uharfbuzz as hb
ROOT=Path(__file__).resolve().parent
DIFF=Path(os.environ.get('LEGACY_DIFFUSION',Path.home()/'glyphs/Neuron.ttf/diffusion'))
SUITE=Path(os.environ.get('LEGACY_SUITE',ROOT.parent.parent/'research/unification-v1.json'))
TIER={'xl':('XL',72,48),'hd':('Ultra',96,64),'max':('Max',144,96)}
def digest(data):return hashlib.sha256(data).hexdigest()
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(path):return json.loads(path.read_bytes())
def rows(path):return [json.loads(r) for r in path.read_bytes().splitlines()]
def save(path,data):path.write_bytes((json.dumps(data,indent=2,sort_keys=True,allow_nan=False,ensure_ascii=False)+'\n').encode())
def line(data):return (json.dumps(data,sort_keys=True,separators=(',',':'),allow_nan=False,ensure_ascii=False)+'\n').encode()
assert sha(SUITE)=='c36e1ca3b65a3ae57ef8512b442eb0e5aa7ae2daa0114921d01dc531571f8c97'
PANEL=read(SUITE);PROMPTS=PANEL['prompts'];SEEDS=PANEL['seeds']
assert len(PROMPTS)==64 and len(SEEDS)==10
def release(tier):
    assert tier in TIER
    return DIFF/tier/'out'
def target(tier):
    assert tier in TIER
    return ROOT/'out'/tier
def compare_files(path,names):return {n:sha(path/n) for n in names}
def index(text,seed):return text+' '+str(seed).zfill(4)
