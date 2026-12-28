"""Compile the context projection via unmodified latent/build.mjs."""
from ctxcollect import *
from project import signature

def build(model,width):
    src=BASE/model;d=CTX/str(width);dst=CTX/model/str(width)
    original,book,pal=loadcode(src)
    rs=read(d/'result.json')
    spec=read(d/'codec.json')
    assert rs['tree']==digest(d/'tree.json')and rs['table']==digest(d/'decoder.u16')
    assert rs['codec']==digest(d/'codec.json')and spec['source']['decoder']==BOOK
    assert spec['observationStride']==8 and spec['observations']==OBS
    parent=digest(src/'Latent.ttf')
    if dst.exists():raise FileExistsError(dst)
    spec['edition']=original.get('edition',model.title())+' Neighbor'
    dst.mkdir(parents=True)
    put(dst/'codec.json',spec)
    notices(dst)
    for k in ['tree.json','decoder.u16']:shutil.copyfile(d/k,dst/k)
    js=(HERE/'../latent/build.mjs').resolve()
    args=['node','--max-old-space-size=8192',str(js),str(src),str(src),'--projection='+str(dst),'--layers','--pair']
    t=time.perf_counter()
    with (dst/'compile.log').open('xb')as log:res=subprocess.run(args,cwd=HERE,stdout=log,stderr=subprocess.STDOUT)
    if res.returncode:raise RuntimeError((dst/'compile.log').read_text('utf-8')[-1500:])
    elapsed=time.perf_counter()-t
    p=dst/'Latent.ttf'
    meta=read(dst/'Latent.json');before=read(src/'Latent.json')
    assert digest(src/'Latent.ttf')==parent
    assert meta['contextPasses']==1 and meta['layers']==rs['layers'] and meta['width']==width
    assert meta['glyphs']<65536 and meta['paired']
    stats=['glyphs','layers','GSUB','GPOS','lookups','passes','bytes']
    report=dict(model=model,parent=parent,font=digest(p),compiler=digest(js),seconds=elapsed,
        stats={k:meta[k]for k in stats},delta={k:meta[k]-before[k] for k in stats},tables=signature(p),parentTables=signature(src/'Latent.ttf'))
    put(dst/'build.json',report)
    print(width,report['stats'],report['delta'],report['font'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('model',type=label)
    p.add_argument('width',type=int,choices=[192,384])
    a=p.parse_args()
    build(a.model,a.width)
