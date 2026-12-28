"""Fit and compile a matched pair. The same native reverse decisions are shared."""
from detail import *
import subprocess,sys,shutil
from nativeprior import lock
from audit_export import score

def call(*args):
    subprocess.run([str(x) for x in args],cwd=ROOT,check=True)

def snapshot(src,dest,expected):
    meta=get(src/'figure.json')
    assert meta['steps']==expected,(meta['steps'],expected)
    dest.mkdir(exist_ok=True)
    for fn in ['controls.npz','settings.json','figure.npz','figure.json','street.npz','street.json']:
        if (dest/fn).exists():assert digest(dest/fn)==digest(src/fn)
        else:shutil.copyfile(src/fn,dest/fn)
    assert digest(dest/'figure.npz')==meta['checkpoint']

def compact(folder,bank,dest):
    dest.mkdir(exist_ok=True,parents=True)
    for fn in ['actors.u16','worlds.u16','fusion.u16','factors.npz','field-change.json','weights.npz',
               'sampler.json','independent.u16','transition.u16','export-check.json','training.npz','fit.json']:
        shutil.copyfile(folder/fn,dest/fn)
    if (folder/'route.u16').exists():shutil.copyfile(folder/'route.u16',dest/'route.u16')
    c=get(folder/'codec.json')
    p=get(folder/'prior.json')
    assert c['small']==digest(bank/'small.u8')
    shutil.copyfile(bank/'small.u8',dest/'decoder.u8')
    p.update(decoder=c['small'])
    c.update(block=2,width=96,height=64,projection=c['small'],method='2x2 categorical readout of native 4x4 latent')
    put(dest/'prior.json',p);put(dest/'codec.json',c)
    lock(dest.name)

def build(d):
    call('node','--max-old-space-size=5700','build.mjs',d,d,'--trace','--pair','--layers')
    meta=get(d/'Latent.json')
    assert meta['K']==12288 and meta['paired']
    print(d.name,'compiled',digest(d/'Latent.ttf'),flush=True)

def run(a):
    name=a.name
    d=OUT/name;small=OUT/(name+'96')
    fields=OUT/a.fields
    if a.snapshot:
        snapshot(fields,OUT/(name+'-source'),a.snapshot)
        fields=OUT/(name+'-source')
    if not (d/'prior.json').exists():
        call(sys.executable,'-u','-B','castplan.py','--fields',fields.name,'--name',name)
    if not (d/'sampler.json').exists():
        call(sys.executable,'-u','-B','denoise.py',d,'--updates',a.updates,'--temperature',a.temperature)
    score(d)
    lock(name)
    build(d)
    compact(d,OUT/'castbank',small)
    build(small)
    for fn in ('actors.u16','worlds.u16','fusion.u16','transition.u16','weights.npz','Selector.json'):
        assert digest(d/fn)==digest(small/fn)
    from fontTools.ttLib import TTFont
    for file in ('Selector.ttf','Latent.ttf','LatentTrace.ttf'):
        with TTFont(d/file,lazy=True) as hi,TTFont(small/file,lazy=True) as lo:
            assert hi.reader['GSUB']==lo.reader['GSUB'],file
    print('Matched decisions and all GSUB program bytes at both scales.',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name',default='cast')
    p.add_argument('--fields',default='cast-model')
    p.add_argument('--snapshot',type=int)
    p.add_argument('--updates',type=int,default=12500)
    p.add_argument('--temperature',type=float,default=.45)
    run(p.parse_args())
