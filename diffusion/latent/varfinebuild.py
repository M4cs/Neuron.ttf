"""Independent posterior check, native compiler, cross-tier parity."""
from castbuild import *
from fontTools.ttLib import TTFont
def low(source):
    d=OUT/(source.name+'96');d.mkdir(exist_ok=True)
    assert not (d/'freeze.json').exists()
    for fn in ['actors.u16','worlds.u16','fusion.u16','route.u16','factors.npz','field-change.json','weights.npz',
            'sampler.json','independent.u16','transition.u16','export-check.json','training.npz','fit.json']:
        shutil.copyfile(source/fn,d/fn)
    m=get(source/'prior.json');c=get(source/'codec.json')
    shutil.copyfile(OUT/'varfinebank/small.u8',d/'decoder.u8')
    assert c['small']==digest(d/'decoder.u8')
    m.update(decoder=c['small'])
    c.update(projection=c['small'],width=96,height=64,block=1,method='Categorical medoid projection of the shared 96x64 latent')
    put(d/'prior.json',m);put(d/'codec.json',c)
    return d
def compile(d):
    assert not (d/'freeze.json').exists()
    score(d)
    lock(d.name)
    call('node','--max-old-space-size=6100','build.mjs',d,d,'--trace','--pair','--layers')
    m=get(d/'Latent.json')
    print(d.name,m['bytes'],digest(d/'Latent.ttf'),flush=True)
def audit(name,small=False):
    high=OUT/name
    if small:
        sm=low(high)
        compile(sm)
    else:compile(high)
    stats={}
    for file in ['Latent.ttf','LatentTrace.ttf','Selector.ttf']:
        with TTFont(high/file,lazy=True) as hi:
            r=dict(hash=digest(high/file),bytes=(high/file).stat().st_size,shaGSUB=sha256(hi.reader['GSUB']).hexdigest(),
                 glyphs=hi['maxp'].numGlyphs,sameGSUB=small,tables={k:v.length for k,v in hi.reader.tables.items()})
            if small:
                with TTFont(sm/file,lazy=True) as lo:assert hi.reader['GSUB']==lo.reader['GSUB']
                r.update(small=digest(sm/file),bytesSmall=(sm/file).stat().st_size)
            stats[file]=r
    print(stats['Latent.ttf'],flush=True)
    put(high/'programs.json',stats)
    from infer import Sampler
    d=sm if small else high
    model=Sampler(d,d)
    for p,s in [('a pelican riding a bicycle in a rainbow valley',0),('a dog driving a car in a forest',1),('a robot riding a motorcycle through the mountains',2),('a cow jumping over the moon',3)]:
        print('Testing',p,flush=True)
        model.test(model.text(p,s))
if __name__=='__main__':audit(sys.argv[1],'--small' in sys.argv)
