"""Audit the exported sampler and build two optically matched TTF programs."""
from castbuild import *
from fontTools.ttLib import TTFont
def build_pair(name,bank='overbank',low=True,folded=False,sparse=False):
    high=OUT/name
    small=OUT/(name+'96')
    if folded:
        m=get(high/'prior.json')
        if not m.get('folded'):
            assert not (high/'freeze.json').exists(), 'Protect a frozen program. Run this in a new output folder.'
            m['folded']=True;put(high/'prior.json',m)
    if sparse:
        m=get(high/'prior.json')
        if not m.get('sparse'):
            assert not (high/'freeze.json').exists()
            m['sparse']=True;put(high/'prior.json',m)
    score(high)
    lock(name)
    build(high)
    if low:
        compact(high,OUT/bank,small)
        build(small)
    results={}
    for filename in ('Selector.ttf','LatentTrace.ttf','Latent.ttf'):
        with TTFont(high/filename,lazy=True) as hi:
            if low:
                with TTFont(small/filename,lazy=True) as lo:assert hi.reader['GSUB']==lo.reader['GSUB'],filename
            r=dict(hash=digest(high/filename),bytes=(high/filename).stat().st_size,shaGSUB=sha256(hi.reader['GSUB']).hexdigest(),
                sameGSUB=low,glyphs=hi['maxp'].numGlyphs,tables={k:v.length for k,v in hi.reader.tables.items()})
            if low:r.update(small=digest(small/filename),bytesSmall=(small/filename).stat().st_size)
            results[filename]=r
    put(high/'programs.json',results)
    print(results['Latent.ttf'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('name',nargs='?',default='overland')
    p.add_argument('--bank',default='overbank')
    p.add_argument('--high',action='store_true')
    p.add_argument('--fold',action='store_true')
    p.add_argument('--sparse',action='store_true')
    a=p.parse_args()
    build_pair(a.name,a.bank,not a.high,a.fold,a.sparse)
