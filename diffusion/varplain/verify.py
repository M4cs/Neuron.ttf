"""Verify an existing varplain build. Optional live probes need local Chrome / Firefox."""
from build import *
import os,io,sys,time,contextlib
for k in ['MKL','NUMEXPR','OMP','OPENBLAS']:os.environ[k+'_NUM_THREADS']='1'
os.environ['CUDA_VISIBLE_DEVICES']=''
sys.path.insert(0,str(MODELS.parent))
from infer import Sampler
import numpy as np
SAVE=ROOT/'evidence'

def dump(folder,name,obj):
    (folder/(name+'.json')).write_bytes((json.dumps(obj,sort_keys=True,indent=2)+'\n').encode())

def original(folder):
    found={}
    for name in ['animals','controls']:
        path=ROOT.parent/'vareval'/folder.name/(name+'.json')
        if path.is_file():
            for pair in json.loads(path.read_bytes()):found[pair['text'],pair['seed']]=pair
    return found

def inspect(model,dest,save,samples=SAMPLES):
    from html.parser import HTMLParser
    out=Path(dest).resolve();file=out/'index.html'
    markup=file.read_text(encoding='utf8')
    class Inspect(HTMLParser):
        def __init__(self):super().__init__();self.lines=[];self.text=False
        def handle_starttag(self,tag,attrs):
            assert tag not in ['img','script','canvas','video','object','iframe','link','svg','embed']
            assert all(not k.startswith('on') for k,_ in attrs)
            if tag=='pre':self.text=True
        def handle_endtag(self,tag):
            if tag=='pre':self.text=False
        def handle_data(self,q):
            if self.text:self.lines.append(q)
    parser=Inspect();parser.feed(markup);parser.close()
    assert len(parser.lines)==len(samples)
    assert re.findall(r'url\((.*?)\)',markup)==['"./Neuron.ttf"']
    assert "script-src 'none'" in markup
    assert (out/'inputs.txt').read_bytes()==('\n'.join(parser.lines)+'\n').encode()
    for (name,_,_),text in zip(samples,parser.lines):assert (out/'inputs'/(name+'.txt')).read_bytes()==text.encode()
    assert digest(out/'Neuron.ttf')==digest(model/'Latent.ttf')
    sam=Sampler(model,model,trace=False)
    prior=original(model)
    frames={};checks=[]
    pal=np.asarray(sam.meta['palette'],dtype='u1')
    for (name,caption,seed),text in zip(samples,parser.lines):
        assert text==sam.text(caption,seed)
        traces=[]
        for t,(_,mode) in enumerate(sam.sample(text)):
            shaped=sam.font.shape(text,t)
            assert np.array_equal(shaped,mode),(name,t)
            frames[name,t]=pal[mode]
            traces.append(sha256(mode.tobytes()).hexdigest())
        assert len(traces)==sam.steps+1 and len(set(traces))==len(traces)
        key=sha256(text.encode()).hexdigest()
        saved=prior.get((caption,seed))
        if saved:assert saved['hash']==key and saved['output']==traces[-1],name
        checks.append(dict(scene=name,caption=caption,seed=seed,inputSHA256=key,chars=len(text),nativeArchive=bool(saved),steps=traces))
    result=dict(model=model.name,ttf=digest(out/'Neuron.ttf'),page=digest(file),steps=sam.steps,width=sam.font.W,height=sam.font.H,
        input=digest(out/'inputs.txt'),cases=checks,samplerFrames=len(frames),matchedNativeSites=len(frames)*sam.font.W*sam.font.H)
    print('Matched',len(frames),'HarfBuzz frames and',len(checks),'input strings to CPU Sampler.',flush=True)
    dump(save,'native',result)
    return result,frames,parser.lines

def cli():
    p=ArgumentParser(description=__doc__)
    p.add_argument('--model');p.add_argument('--out',type=Path)
    p.add_argument('--save',type=Path);p.add_argument('--browser',choices=['chrome','firefox','both'])
    p.add_argument('--quick',action='store_true')
    add_cases(p)
    a=p.parse_args();model=targets(a);a.save.mkdir(parents=True,exist_ok=True)
    stamp,frames,lines=inspect(model_path(model),a.out,a.save,CASES[a.cases])
    if a.browser:
        from live import probe
        for engine in (['chrome','firefox'] if a.browser=='both' else [a.browser]):
            result=probe(engine,a.out.resolve(),a.save,stamp,frames,lines,a.quick,CASES[a.cases])
            dump(a.save,engine,result)
            assert result['pixelMismatch']==0 and result['framesChecked']>0,result['pixelMismatch']
if __name__=='__main__':cli()
