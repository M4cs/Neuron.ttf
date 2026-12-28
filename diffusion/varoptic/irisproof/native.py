"""Iris, Studio and Lens numerical and native parity for saved offline examples."""
import os,sys,re,json,time
from hashlib import sha256
from pathlib import Path
from argparse import ArgumentParser
for env in ('MKL','NUMEXPR','OPENBLAS','OMP'):
    os.environ[env+'_NUM_THREADS']='1'
os.environ['CUDA_VISIBLE_DEVICES']=''
HERE=Path(__file__).resolve().parent
BASE=HERE.parents[1]
sys.path.insert(0,str(BASE/'varphoto'))
sys.path.insert(0,str(BASE/'varplain'))
from numerical import Iris,PH
from build import digest
import numpy as np
CASES=[
    ('garden','a sunflower in the garden',1),
    ('daisy','a daisy',2),
    ('dandelion','a dandelion in the forest',0),
    ('rose','a rose',1),
    ('tulip','a tulip in the dark',2),
    ('sky','a sunflower against the sky',7),
]
STUDIO=[
    ('rose','a rose',1),
    ('tulips','a field of tulips',0),
    ('daisy','a daisy',7),
    ('sky','a sunflower against the sky',1),
    ('dandelion','a dandelion',7),
    ('closeup','a sunflower closeup',1),
]
def family(key):
    if key.lower().startswith('lens'):return 'Lens'
    return 'Studio' if key.lower().startswith('studio') else 'Iris'
def selection(key,example_file=None,three=False):
    rows=STUDIO if family(key)=='Studio' else CASES
    if family(key)=='Lens' and not example_file:
        picks=json.loads((bank(key)/'picks.json').read_bytes())
        rows=[('pick'+str(i),picks[i][0],picks[i][1]) for i in (0,2,3,4,6,9)]
    if example_file:
        source=json.loads(Path(example_file).read_text(encoding='utf-8-sig'))
        assert isinstance(source,list) and len(source) in (3,6)
        rows=[]
        for i,r in enumerate(source):
            text,seed=r['prompt'],r['seed']
            assert re.fullmatch(r'[a-z]+(?: [a-z]+)*',text),text
            assert type(seed)==int and 0<=seed<2**32
            rows.append((f'case{i+1}',text,seed))
        assert len(set((p,s) for n,p,s in rows))==len(rows)
    return rows[:3] if three else rows
def cases_from(stamp):
    return [(r['scene'],r['caption'],r['seed']) for r in stamp['cases']]
def bank(key):
    if not re.fullmatch('[a-zA-Z][a-zA-Z0-9_-]*',key):raise ValueError('Use a valid export directory name')
    path=(PH/key).resolve()
    if path.parent!=PH.resolve(): raise ValueError(path)
    if not (path/'Latent.ttf').is_file():raise FileNotFoundError(path/'Latent.ttf')
    return path
def save(file,data):
    file.parent.mkdir(parents=True,exist_ok=True)
    file.write_bytes((json.dumps(data,sort_keys=True,ensure_ascii=False,indent=2)+'\n').encode())
def reference(key,trace=True,cases=None):
    before=time.perf_counter()
    if cases is None:cases=selection(key)
    d=bank(key)
    trace=bool(trace and (d/'LatentTrace.ttf').is_file())
    sampler=Iris(key,trace=trace)
    m=sampler.meta
    assert sampler.steps==16 and (sampler.font.W,sampler.font.H)==(192,128)
    assert (d/'TF-FLOWERS-CREDITS.txt').stat().st_size>0
    assert len(m['alphabet'])==len(set(m['alphabet']))==32
    assert m['prefix']==sampler.b['S']+2
    count=m['prefix']+2*sampler.n
    frames={}; lines=[]; records=[]
    for case,prompt,seed in cases:
        line=sampler.text(prompt,seed)
        cap,noise=line[:-1].split('|')
        assert cap==prompt and line.endswith('.') and len(noise)==count and set(noise)<=set(m['alphabet'])
        assert noise[0]==m['alphabet'][seed&31]
        _,choice=sampler.inspect(prompt,[m['alphabet'].index(ch) for ch in noise[:m['prefix']]])
        lines.append(line)
        steps=[];rgb=[];latent=[]
        for stage,(codes,expected) in enumerate(sampler.sample(line)):
            actual=sampler.font.shape(line,stage)
            if not np.array_equal(actual,expected):
                bad=np.argwhere(actual!=expected)
                raise RuntimeError(f'{key} {prompt!r} seed {seed} step {stage}, mismatch {len(bad)}, first sites {bad[:8].tolist()}')
            frames[case,stage]=sampler.palette[actual]
            steps.append(sha256(actual.tobytes()).hexdigest())
            rgb.append(sha256(frames[case,stage].tobytes()).hexdigest())
            latent.append(sha256(codes.astype('<u2').tobytes()).hexdigest())
        assert sampler.choices==choice
        assert len(steps)==len(set(steps))==sampler.steps+1
        if trace:
            # Independent verification of every intermediate bank token, including the masked state.
            sampler.test(line)
        records.append(dict(scene=case,caption=prompt,seed=seed,chars=len(line),
            inputSHA256=sha256(line.encode('ascii')).hexdigest(),choices=choice,steps=steps,rgb=rgb,latent=latent))
        print(key,repr(prompt),seed,len(steps),'steps matched, trace',trace,flush=True)
    assert len(set(r['steps'][-1] for r in records))==len(cases)
    n=len(frames)
    stamp=dict(model=key,family=family(key),ttf=digest(d/'Latent.ttf'),ttfBytes=(d/'Latent.ttf').stat().st_size,
        meta=digest(d/'Latent.json'),credits=digest(d/'TF-FLOWERS-CREDITS.txt'),steps=sampler.steps,
        width=sampler.font.W,height=sampler.font.H,noiseCharacters=count,prefix=m['prefix'],
        input=sha256(('\n'.join(lines)+'\n').encode()).hexdigest(),cases=records,
        samplerFrames=n,matchedNativeSites=n*sampler.font.W*sampler.font.H,
        traceTTF=digest(d/'LatentTrace.ttf') if trace else None,
        matchedLatents=n*sampler.n if trace else None,medianHarfBuzzMs=round(float(np.median(sampler.font.times)),3),
        nativeSeconds=round(time.perf_counter()-before,3))
    save(d/'plain/checks/native.json',stamp)
    print(key,n,'native frames,',stamp['matchedNativeSites'],'sites,',stamp['matchedLatents'],'trace tokens',flush=True)
    return stamp,frames,lines
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('model',nargs='?',default='iris')
    p.add_argument('--examples',type=Path)
    p.add_argument('--three',action='store_true')
    args=p.parse_args()
    reference(args.model,cases=selection(args.model,args.examples,args.three))

