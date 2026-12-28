"""Rebuild verified HD OpenType releases without a training corpus, GPU or web service.

Checkpoints contain only the required sufficient statistics, learned
parameters and categorical spatial conditions. Evaluation images and
encoder outputs are unnecessary to compile, execute or check the fonts.
"""
from detail import *
import sys,subprocess,shutil,zlib
from audit_export import score
from infer import Sampler

def call(*args):
    subprocess.run([str(x) for x in args],cwd=ROOT,check=True)

def freeze(names):
    # Maintainer tool for checkpointing a completed, independently checked fit.
    for name in names:
        d=OUT/name
        m=get(d/'Latent.json')
        report=dict(binary=digest(d/'Latent.ttf'),trace=digest(d/'LatentTrace.ttf'),
            selector=digest(d/'Selector.ttf'),bytes=m['bytes'],symbols=m['K'],positions=m['N'],
            projection=digest(d/'decoder.u8'))
        if (d/'prior.json').exists():
            match=get(d/'prior.json')['training']
            assert match==digest(d/'training.npz')
            with np.load(d/'training.npz') as data:
                np.savez_compressed(d/'head.npz',counts=data['counts'],support=data['support'])
            report.update(histogram=digest(d/'head.npz'),fittedFrom=match)
        put(d/'freeze.json',report)
        print(name,report['binary'],flush=True)

def restore(d):
    """Rehydrate lossless large training conditions. Compiled weights remain pinned by lock.json."""
    for p in (d/'actors.u16',d/'prior.json',d.with_name(d.name+'-source')/'plan.json'):
        src=p.with_suffix(p.suffix+'.z')
        if not src.exists():continue
        raw=zlib.decompress(src.read_bytes())
        if p.parent==d:
            assert sha256(raw).hexdigest()==get(d/'lock.json')[p.name],p
        if p.exists():
            assert raw==p.read_bytes(),('existing file differs',p)
        else:p.write_bytes(raw)

def compile_hd(name):
    d=OUT/name
    restore(d)
    seal=get(d/'freeze.json')
    assert digest(d/'decoder.u8')==seal['projection']
    cmd=['node','--max-old-space-size=6000','build.mjs']
    if (d/'prior.json').exists():
        original=d
        if not (d/'field-change.json').exists():
            for f in ('actors.u16','worlds.u16','fusion.u16','factors.npz'):
                assert digest(MODEL/f)==get(d/'lock.json')[f]
                shutil.copyfile(MODEL/f,d/f)
        score(d,d)
        for f,v in get(d/'lock.json').items():assert digest(d/f)==v,(name,f)
        call(*cmd,d,d,'--layers','--pair','--trace')
    else:
        parent=get(d/'codec.json').get('base')
        original=OUT/parent if parent else MODEL
        call(*cmd,original if parent else BANK,original,'--layers','--trace',*(['--pair'] if parent else []),'--projection='+str(d))
    for key,file in [('binary','Latent'),('trace','LatentTrace'),('selector','Selector')]:
        assert digest(d/(file+'.ttf'))==seal[key],(name,file)
    model=Sampler(d,d,source=original)
    for i,text in enumerate(model.meta['prompts']):
        model.test(model.text(text,i))
    print(name,len(model.meta['prompts'])*(model.steps+1),'native frames and three binary digests match',flush=True)

def run(a):
    if a.freeze:
        freeze(a.names)
        return
    for name in a.names:restore(OUT/name)
    if any(not (OUT/name/'prior.json').exists() and not get(OUT/name/'codec.json').get('base') for name in a.names):
        score(SOURCE/'pose',MODEL)
        for f,v in get(MODEL/'lock.json').items():
            assert digest(MODEL/f)==v
    for name in a.names:
        compile_hd(name)
        if a.exhaustive:
            parent=get(OUT/name/'codec.json').get('base')
            args=['--source',OUT/parent if parent else MODEL] if not (OUT/name/'prior.json').is_file() else []
            call(sys.executable,'-B','-X','utf8','validate.py',OUT/name,'--preserve','--stages',*args)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='*',default=['context'])
    p.add_argument('--freeze',action='store_true')
    p.add_argument('--exhaustive',action='store_true')
    run(p.parse_args())
