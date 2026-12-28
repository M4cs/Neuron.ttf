"""Shared frozen test conditions. All generated files stay in this directory."""
from pathlib import Path
import os,sys,json,hashlib,time
for k in ('MKL','OPENBLAS','OMP','NUMEXPR'):os.environ[k+'_NUM_THREADS']='1'
os.environ['CUDA_VISIBLE_DEVICES']=''
ROOT=Path(__file__).resolve().parent
D=ROOT.parent
sys.path[:0]=[str(D/'latent'),str(D)]
from infer import Sampler,get
from overgrammar import select
import numpy as np
OUT=D/'latent/detail'
FONTS=('varbeasts','varstudent')
PROMPTS=[
 'a pelican riding a bicycle in a rainbow valley',
 'a robot riding a motorcycle in the mountains',
 'a fox fishing beside a city canal at dawn',
 'an owl driving a car in a city',
 'a raccoon running in a forest',
 'a spaceship approaching a planet']
def sha(x):return hashlib.sha256(x).hexdigest()
def digest(p):
    with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def save(name,x):
    (ROOT/name).write_bytes((json.dumps(x,sort_keys=True,indent=2)+'\n').encode())
def probe():
    path=OUT/'varstudent';m=Sampler(path,path,trace=False)
    g=m.prior['composition']
    plan=get(OUT/'varstudent-source/plan.json')
    print('selectors',m.meta.get('structural'),m.alphabet, m.steps, list(plan))
    for p in PROMPTS:
        try:
            route=[select(g,*m.parse(p),i) for i in range(16)]
            a,w=route[0];person=plan['people'][a];world=plan['worlds'][w]
            native=m.font.shape(m.text(p,0),m.steps);ref=list(m.sample(m.text(p,0)))[-1][-1]
            print(p,'=>',person.get('kind'),person.get('design'),person.get('action'),world.get('setting'),world.get('light'),len(set(route)),len(set(x for x,y in route)),len(set(y for x,y in route)),bool(np.array_equal(native,ref)))
        except Exception as e:print(repr(e)[:150])
if __name__=='__main__':probe()

