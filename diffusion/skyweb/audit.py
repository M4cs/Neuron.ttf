"""Test the actual web tape against the independent cascade and native shaper."""
import sys, subprocess, json, hashlib, os
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'latent'))
from skycheck import Cascade
import uharfbuzz as hb

def read(folder):
    dest=here/folder
    info=json.loads((dest/'build.json').read_bytes())
    model=here.parent/'latent/detail'/info['model']
    assert hashlib.sha256((model/'Sky.ttf').read_bytes()).hexdigest()==info['transport']['source']
    return dest,info,model

def run(folder):
    dest,info,model=read(folder)
    data=subprocess.check_output(['node','tapes.mjs',folder],cwd=here)
    examples=[json.loads(s) for s in data.splitlines()]
    engine=Cascade(model)
    assert info['prompts']==engine.meta['prompts']
    assert info['first']==examples[-8]['prompt']
    assert info['lineDigest']==hashlib.sha256(examples[-8]['line'].encode()).hexdigest()
    counts=[]
    for i,row in enumerate(examples):
        text=row['line'];key=row['prompt']
        if i<len(info['prompts']):
            assert text==engine.text(key,i%8)
        a,b,c=engine.parse(text)
        assert np.array_equal(a,engine.parse(engine.text(key,row['layout']))[0])
        assert np.array_equal(b,engine.parse(engine.text(key,row['coarse']))[1])
        assert np.array_equal(c,engine.parse(engine.text(key,row['fine']))[2])
        engine.test(text)
        if i>=len(info['prompts']):
            frames=[p for _,_,p in engine.frames(text)]
            counts.append((row,frames))
        if (i+1)%32==0:print(folder,i+1,'inputs verified',flush=True)
    first=counts[0][1]
    assert all(np.array_equal(first[j],counts[3][1][j]) for j in range(9)), 'Fine noise changed the coarse preview'
    changes={}
    for index,field in enumerate(['layout','coarse','fine'],1):
        values=[int((x!=y).sum()) for x,y in zip(first,counts[index][1])]
        assert values[-1]>0,field
        changes[field]=values
    n=len(examples)
    r=dict(cases=n,prompts=len(info['prompts']),parentsExact=384*9*n,childrenExact=1536*9*n,
       pixelsExact=192*128*17*n,medianMs=float(np.median(engine.font.times)),p95Ms=float(np.percentile(engine.font.times,95)),
       font=info['transport']['source'],version=hb.version_string(),controlChanges=changes,
       previewVsFull=int((first[8]!=first[16]).sum()),controlInputs=[{k:v for k,v in row.items() if k!='line'} for row,_ in counts])
    dst=dest/'checks';dst.mkdir(exist_ok=True)
    (dst/'native.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf8')
    print(folder,n,r['pixelsExact'],'pixels exact, changes',changes,'ms',r['medianMs'],r['p95Ms'],flush=True)
if __name__=='__main__':
    for folder in sys.argv[1:]:run(folder)
