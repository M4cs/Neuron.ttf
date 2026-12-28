"""Project the Harbor sampler through the frozen Solis readouts, with no refitting."""
from prism import *
from project import signature
from solis import DECODE, checks as check_solis

SRC=BASE/'harbor'
LAB=OUT/'harbor'
OLD=OUT/'solis'
FONT='674a652ccf9e766bdfe66b0328d7ed2bf2133d007e337fc07d35c92da6fb78b6'
SOLIS_PROOF='3bbd453e6b6a6ccef74d4d4e75a95d28768f131d7db13cc6806fc725b500d38f'
COMPILER=HERE.parent/'latent'/'build.mjs'
PHOTO=COMPILER.with_name('photography.mjs')

def checks():
    assert not os.environ.get('NEURON_PRISM_RUN') and LAB==ROOT/'layers/harbor'
    assert digest(OLD/'solis-proof.json')==SOLIS_PROOF
    original=check_solis()
    new=loadcode(SRC)[0]
    assert new==dict(original,edition='Neuron Harbor')
    assert digest(SRC/'Latent.ttf')==FONT and read(SRC/'prior.json')['ring']['wings']
    assert all(digest(SRC/n)==digest(BASE/'solis'/n)for n in CREDITS)
    cases=read(SRC/'picks.json')
    assert len(cases)==19 and cases==[[r['prompt'],r['seed']]for r in read(BASE/'solis'/'cards.json')]
    for key,h in DECODE.items():
        assert digest(OLD/key/'decoder.u16')==h
        assert read(OLD/key/'codec.json')['projection']==h
    return cases

def build(tier):
    checks()
    raw=OLD/tier
    dst=LAB/tier
    dst.mkdir(parents=True,exist_ok=False)
    notices(dst,SRC)
    spec=read(raw/'codec.json')
    put(dst/'codec.json',dict(spec,edition='Neuron Harbor'))
    shutil.copyfile(raw/'decoder.u16',dst/'decoder.u16')
    args=['node','--max-old-space-size=8192',str(COMPILER),str(SRC),str(SRC),'--projection='+str(dst),'--layers','--pair']
    start=time.monotonic()
    with (dst/'compile.log').open('xb')as log:res=subprocess.run(args,cwd=HERE,stdout=log,stderr=subprocess.STDOUT)
    if res.returncode:raise RuntimeError((dst/'compile.log').read_text()[-2000:])
    ttf=dst/'Latent.ttf';tt=signature(ttf)
    assert all(tt.values())and tt==signature(SRC/'Latent.ttf') and digest(SRC/'Latent.ttf')==FONT
    body=dict(model='harbor',parent=FONT,font=digest(ttf),bytes=ttf.stat().st_size,compiler=digest(COMPILER),
        photography=digest(PHOTO),tables=tt,exact=True,projection=digest(dst/'decoder.u16'),solisProof=SOLIS_PROOF,
        fit=digest(TRAIN/tier/'locked.json'),credits={n:digest(dst/n)for n in CREDITS},seconds=time.monotonic()-start)
    put(dst/'build.json',body)
    print(tier,body['font'],body['bytes'],'bytes, six exact tables',round(body['seconds'],1),'s',flush=True)

if __name__=='__main__':
    for t in DECODE:build(t)
