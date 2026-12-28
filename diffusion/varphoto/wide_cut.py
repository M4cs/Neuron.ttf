"""Offline silhouette teacher, isolated ONNX weights and CPU inference. No executable model code."""
import os, sys, json, argparse, requests, time
from pathlib import Path
import numpy as np
from PIL import Image
import wide_weights as pins
KEY='onnx-community/BiRefNet_lite-ONNX'
VERSION='de15b22ba131738a16dff04aab8bdf8dc32e3ac1'
STORE=pins.ROOT.parent/'matte'
FILES=['config.json','preprocessor_config.json','README.md','onnx/model.onnx']
def fetch():
    assert STORE.drive.upper()!='C:' and STORE.resolve()==STORE
    STORE.mkdir(exist_ok=True)
    r=requests.get('https://huggingface.co/api/models/'+KEY+'/revision/'+VERSION+'?blobs=true',timeout=30)
    r.raise_for_status()
    m=r.json()
    assert m['sha']==VERSION and m['cardData']['license']=='mit' and m['gated']==False
    plan=[next(row for row in m['siblings']if row['rfilename']==name)for name in FILES]
    assert sum(s['size']for s in plan)<226000000
    p=STORE/'metadata.json'
    meta={'model':KEY,'version':VERSION,'files':plan,'license':m['cardData']['license']}
    if p.exists():assert json.loads(p.read_bytes())==meta
    else:p.write_text(json.dumps(meta,indent=2),encoding='utf8')
    for v in plan:pins.download(v,source=KEY,revision=VERSION,destination=STORE)
def session(threads=3):
    import onnxruntime as ort
    meta=json.loads((STORE/'metadata.json').read_bytes())
    assert (meta['model'],meta['version'])==(KEY,VERSION)
    assert [r['rfilename']for r in meta['files']]==FILES and all(pins.verify(STORE/s['rfilename'],s)for s in meta['files'])
    cfg=json.loads((STORE/'preprocessor_config.json').read_bytes())
    options=ort.SessionOptions()
    options.intra_op_num_threads=threads;options.inter_op_num_threads=1
    options.log_severity_level=3
    return ort.InferenceSession(str(STORE/'onnx/model.onnx'),sess_options=options,providers=['CPUExecutionProvider']),cfg
def matte(model,cfg,x):
    assert x.dtype==np.uint8 and x.ndim==3 and x.shape[-1]==3
    prep=np.array(Image.fromarray(x).resize((cfg['size']['width'],cfg['size']['height']),Image.Resampling.BILINEAR),dtype='f')
    y=prep*cfg['rescale_factor']
    y=(y-np.asarray(cfg['image_mean'],'f'))/np.asarray(cfg['image_std'],'f')
    data=np.ascontiguousarray(y.transpose(2,0,1)[None])
    preds=model.run(None,{'input_image':data})[0][0,0]
    if float(preds.min())<0 or float(preds.max())>1:
        preds=1/(1+np.exp(-np.clip(preds,-32,32)))
    assert np.isfinite(preds).all()
    return np.array(Image.fromarray(preds).resize((x.shape[1],x.shape[0]),Image.Resampling.BILINEAR),dtype='f')
def study(model,cfg,names,which='r1'):
    train=STORE.parent/'reference'/which
    out=STORE/which
    out.mkdir(exist_ok=True)
    t=time.monotonic()
    for idx,n in enumerate(names):
        f=train/(n+'.npy')
        p=out/(n+'.npz')
        if p.exists():
            with np.load(p,allow_pickle=False) as record:
                assert record['digest'].item()==pins.hashlib.sha256(f.read_bytes()).hexdigest()
            continue
        xs=np.load(f).mean(1,dtype='f').round().astype('u1')
        a=np.array([matte(model,cfg,x) for x in xs])
        tmp=p.with_suffix('.part.npz')
        np.savez_compressed(tmp,digest=pins.hashlib.sha256(f.read_bytes()).hexdigest(),alpha=a)
        tmp.replace(p)
        if idx<4 or idx%20==0:print(idx,n,'fraction',np.round((a>.5).mean((1,2)),2).tolist(),'seconds',round(time.monotonic()-t,2),flush=True)
    print(len(names),'items complete')
def show(names):
    pic=Image.new('RGB',(4*192,len(names)*130),'#192420')
    for y,n in enumerate(names):
        x=np.load(STORE.parent/'reference/r1'/(n+'.npy')).mean(1,dtype='f')
        a=np.load(STORE/'r1'/(n+'.npz'))['alpha'][...,None]
        for i in range(2):
            for j,m in enumerate([x[i],x[i]*a[i]+(1-a[i])*np.array([23,32,54])]):
                pic.paste(Image.fromarray(m.astype('u1')),((i*2+j)*192,130*y))
    pic.save(STORE/'masks.png')
if __name__=='__main__':
    if '--fetch' in sys.argv:fetch()
    model,cfg=session()
    if '--pilot' in sys.argv:
        names='fox-00 fox-01 frog-00 tiger-00 cow-00 bicycle-00 elephant-00 zebra-00'.split()
        study(model,cfg,names);show(names)
    elif '--keys' in sys.argv:study(model,cfg,sys.argv[sys.argv.index('--keys')+1:])
    else:print(cfg,[(v.name,v.shape,v.type)for v in model.get_inputs()+model.get_outputs()])
