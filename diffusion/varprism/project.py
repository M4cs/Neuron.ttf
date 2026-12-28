"""Compile a new Lumen model using pre-frozen readouts, without touching its training files."""
from prism import *
from fontTools.ttLib import TTFont
TABLES=('GSUB','GPOS','GDEF','cmap','fvar','CPAL')
def signature(p):
    with TTFont(p,lazy=True)as f:
        return {k:dict(bytes=len(f.getTableData(k)),sha256=sha(f.getTableData(k)))if k in f else None for k in TABLES}
def build(model,tier,edition=None):
    src=BASE/label(model)
    dst=OUT/label(edition or model)/tier
    if dst.exists():raise FileExistsError(dst)
    original,_,_=loadcode(src)
    raw=TRAIN/tier
    locked=read(raw/'locked.json')
    spec=read(raw/'codec.json')
    assert spec['projection']==digest(raw/'decoder.u16')==locked['projection']
    assert digest(raw/'codec.json')==locked['codec']and spec['source']['decoder']==BOOK
    assert spec['palette']==original['palette']
    if 'edition'in original:spec['edition']=original['edition']
    assert spec['source'].get('ledger')==original.get('inputRows')
    parent=digest(src/'Latent.ttf');prior=signature(src/'Latent.ttf')
    dst.mkdir(parents=True)
    put(dst/'codec.json',spec)
    shutil.copyfile(raw/'decoder.u16',dst/'decoder.u16')
    notices(dst)
    js=(HERE/'../latent/build.mjs').resolve()
    args=['node','--max-old-space-size=8192',str(js),str(src),str(src),'--projection='+str(dst),'--layers','--pair']
    t=time.perf_counter()
    with (dst/'compile.log').open('xb') as log:res=subprocess.run(args,cwd=HERE,stdout=log,stderr=subprocess.STDOUT)
    elapsed=time.perf_counter()-t
    if res.returncode:raise RuntimeError((dst/'compile.log').read_text('utf-8')[-1500:])
    p=dst/'Latent.ttf'
    assert digest(src/'Latent.ttf')==parent
    tables=signature(p)
    report=dict(model=model,parent=parent,projection=spec['projection'],font=digest(p),bytes=p.stat().st_size,compiler=digest(js),seconds=elapsed,tables=tables,parentTables=prior,exact=tables==prior)
    put(dst/'build.json',report)
    print(model,tier,round(elapsed,1),'s',report['bytes'],'bytes',report['font'],'exact',report['exact'],flush=True)
    assert tables==prior,[(k,prior[k],tables[k])for k in prior if prior[k]!=tables[k]]
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('model',nargs='+',type=label)
    p.add_argument('--tier',choices=['small','large','both'],default='both')
    p.add_argument('--edition',type=label)
    a=p.parse_args()
    assert not a.edition or len(a.model)==1
    for m in a.model:
        for t in (['small','large']if a.tier=='both'else[a.tier]):build(m,t,a.edition)
