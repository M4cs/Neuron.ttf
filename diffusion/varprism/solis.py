"""Rebind sealed Prism readouts to the new Solis denoiser and its own source credits."""
from prism import *
from project import signature
SRC=BASE/'solis'
LAB=OUT/'solis'
SOLIS='8981b70dd18f4b0768fe812a31fbbb789e87859a443dc68f60aa8f35c6629478'
DECODE={'small':'241fef00f851d097f36055428fadd764b2358ba175132904b473815edce4be50',
        'large':'5ffa77e8967a181103399983b3b49f71fff815a224c1eeaf6f1cc56d80ce6d18'}
def checks():
    assert digest(SRC/'Latent.ttf')==SOLIS
    original,_,_=loadcode(SRC)
    dictionary,_,_=loadcode()
    assert original['edition']=='Neuron Solis'
    assert {k:v for k,v in original.items()if k!='edition'}==dictionary
    assert digest(SRC/'COMMONS-CREDITS.txt')=='005fbc9b94b59091de91c6395062d0d69cb87540d6aa3b13a0a909ef5ad58baa'
    for tier,projection in DECODE.items():
        d=TRAIN/tier
        lock=read(d/'locked.json')
        assert digest(d/'codec.json')==lock['codec']
        assert digest(d/'decoder.u16')==projection==lock['projection']
        assert digest(TRAIN/(tier+'-pairs.jsonl'))==lock['pairs']
    return original
def build(tier):
    original=checks()
    d=LAB/tier
    if d.exists():raise FileExistsError(d)
    d.mkdir(exist_ok=False,parents=True)
    notices(d,SRC)
    meta=read(TRAIN/tier/'codec.json')
    assert meta['source']['decoder']==BOOK and meta['palette']==original['palette']
    assert meta['train_count']=={'small':7389,'large':5407}[tier]
    put(d/'codec.json',dict(meta,edition=original['edition'],credits=original['credits']))
    shutil.copyfile(TRAIN/tier/'decoder.u16',d/'decoder.u16')
    js=(HERE/'../latent/build.mjs').resolve()
    start=time.monotonic()
    args=['node','--max-old-space-size=8192',str(js),str(SRC),str(SRC),'--projection='+str(d),'--layers','--pair']
    with (d/'compile.log').open('xb')as log:
        result=subprocess.run(args,cwd=HERE,stdout=log,stderr=subprocess.STDOUT)
    if result.returncode:raise RuntimeError((d/'compile.log').read_text()[-2000:])
    elapsed=time.monotonic()-start
    path=d/'Latent.ttf'
    tables=signature(path);baseline=signature(SRC/'Latent.ttf')
    assert all(tables.values())and tables==baseline
    assert digest(SRC/'Latent.ttf')==SOLIS
    report=dict(model='solis',parent=SOLIS,projection=digest(d/'decoder.u16'),compiler=digest(js),tables=tables,
       parentTables=baseline,exact=True,font=digest(path),bytes=path.stat().st_size,seconds=elapsed,
       credits={k:digest(d/k)for k in CREDITS},fit=digest(TRAIN/tier/'locked.json'))
    put(d/'build.json',report)
    print(tier,report['font'],report['bytes'],'six tables identical',flush=True)
if __name__=='__main__':
    for tier in DECODE:build(tier)
