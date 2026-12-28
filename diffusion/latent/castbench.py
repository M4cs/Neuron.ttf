"""Readout tests. Keep oracle-code reconstruction separate from generative samples."""
from detail import *
from castdata import LOW,BIG,check_sources
from hdtree import Decoder
from infer import Sampler
from hdmetrics import counts,summarize
from collections import defaultdict
from check import capture
import subprocess,sys
BASE=OUT/'cast'
def nearest():
    x=np.fromfile(OUT/'castbank/small.u8','u1').reshape(-1,2,2)
    return x.repeat(2,axis=1).repeat(2,axis=2).reshape(-1,16)
def halftone():
    folder=OUT/'cast-nearest'
    folder.mkdir(exist_ok=True)
    nearest().tofile(folder/'decoder.u8')
    m=get(BASE/'codec.json')
    m['projection']=digest(folder/'decoder.u8')
    m['source']=dict(ledger=m['inputRows'],decoder=digest(BASE/'decoder.u8'))
    m['base']='cast';m['latentCodes']=m['codes']
    m['method']='nearest enlargement of paired small projection'
    put(folder/'codec.json',m)
    subprocess.run(['node','--max-old-space-size=6500','build.mjs',str(BASE),str(BASE),'--layers','--pair','--trace','--projection='+str(folder)],cwd=ROOT,check=True)
    small=Sampler(OUT/'cast96',OUT/'cast96')
    doubled=Sampler(folder,folder,source=BASE)
    for i,text in enumerate(small.meta['prompts']):
        line=small.text(text,i)
        z,x=small.test(line)
        u,y=doubled.test(line)
        assert np.array_equal(z,u) and np.array_equal(x.repeat(2,axis=0).repeat(2,axis=1),y)

def compare(names,keys,seeds,out,zoom):
    models=[Sampler(OUT/n,OUT/n,source=BASE) for n in names]
    samples=[]
    for i in keys:
        for seed in seeds:
            prompt=models[0].meta['prompts'][i]
            line=models[0].text(prompt,seed)
            z=None
            for name,model in zip(names,models):
                token,_=model.test(line)
                assert z is None or np.array_equal(z,token)
                z=token
                label={'cast-nearest':'96 x 64 doubled','cast':'192 x 128','refined':'sample-trained','hybrid':'mixed training'}.get(name,name)
                samples.append((label+' / '+str(seed),model.font,line,8))
    capture(OUT/out,samples,len(models),zoom,False)

def audit(names,splits):
    rows,train=check_sources()
    bank=OUT/'castbank'
    m=get(bank/'codec.json')
    assert digest(bank/'codes.u16')==m['codesDigest']
    assert digest(bank/'small.u8')==m['small']
    z=np.memmap(bank/'codes.u16',mode='r',dtype='<u2').reshape(-1,32,48)
    t=np.memmap(BIG/'scenes.u8',mode='r',dtype='u1').reshape(-1,128,192)
    masks=np.memmap(BIG/'masks.u8',mode='r',dtype='u1').reshape(t.shape)
    pal=np.asarray(m['palette'],dtype='int32')
    rgb=np.abs(pal[:,None]-pal[None]).sum(-1).astype('uint16')
    rowsplit=np.array([r['split'] for r in rows])
    test=np.flatnonzero(np.isin(rowsplit,splits))
    assert not np.intersect1d(test,train).size
    splits_={'all':np.arange(len(test))}
    for k in splits:splits_[k]=np.flatnonzero(rowsplit[test]==k)
    for name in names:
        folder=OUT/name
        b=get(folder/'codec.json')
        assert b['projection']==digest(folder/'decoder.u8')
        if b.get('context'):fn=Decoder(folder).decode
        else:
            book=np.fromfile(folder/'decoder.u8','u1').reshape(-1,16)
            fn=lambda x:image(x,book)
        s=defaultdict(list)
        for ix in batches(test,80):
            target=t[ix]
            y=fn(z[ix])
            base=image(z[ix],nearest())
            for k,v in counts(target,y,masks[ix],rgb,base).items():
                s[k].append(v)
        stats={k:np.concatenate(v) for k,v in s.items()}
        suffix='paired' if len(splits)>1 else splits[0]
        np.savez_compressed(folder/(suffix+'.npz'),ids=test,**stats)
        report={key:summarize(stats,index) for key,index in splits_.items()}
        put(folder/(suffix+'.json'),report)
        r=report['all']
        print(name,len(test),'rows',*[round(r[k],5) for k in ('agreement','rgbMAE','isolatedErrorsPerImage','meanNetPixels')],*[round(r[k]['F1'],5) for k in ('edge','detail','seam')],'recall',round(r['detail']['recall'],5),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('task',choices=['compile','proof','evaluate','calibration'])
    p.add_argument('names',nargs='*',default=['cast-nearest','cast'])
    p.add_argument('--prompts',type=int,nargs='+',default=[0,1,2,3])
    p.add_argument('--seeds',type=int,nargs='+',default=[0])
    p.add_argument('--out',default='cast-compare')
    p.add_argument('--zoom',type=int,default=2)
    a=p.parse_args()
    if a.task=='compile':halftone()
    elif a.task=='proof':compare(a.names,a.prompts,a.seeds,a.out,a.zoom)
    elif a.task=='calibration':audit(a.names,['calibration'])
    else:audit(a.names,['test_action','test_design','test_both'])
