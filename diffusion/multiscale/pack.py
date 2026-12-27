"""Lossless archive of the binary activations. The sampler program is unchanged."""
from pathlib import Path
import argparse,os,json,shutil
import numpy as np

def save(folder,tensors,projection):
    hidden=projection['embedding']
    assert hidden.dtype==np.uint8 and hidden.max()==1 and hidden.shape[1]%8==0
    bits=np.packbits(hidden,axis=1,bitorder='little')
    assert np.array_equal(np.unpackbits(bits,axis=1,bitorder='little'),hidden)
    filename=folder/'weights.npz'
    with open(folder/'weights.tmp','wb') as f:
        np.savez_compressed(f,**tensors,**{'projection.embedding_u1le':bits,
            'projection.kernel':projection['kernel'],'projection.bias':projection['bias']})
    os.replace(folder/'weights.tmp',filename)

def load(data):
    if 'projection.embedding_u1le' in data.files:
        return np.unpackbits(data['projection.embedding_u1le'],axis=1,bitorder='little')
    return data['projection.embedding']

def stage(src,dst):
    assert src.resolve()!=dst.resolve()
    dst.mkdir(exist_ok=True,parents=True)
    for k in ['inks.json','language.json','noise.txt','spec.json','training.json','projection.json','subjects.json','scenes.json',
              'learned.bin','matrix.i8','bias.i16','reverse.u8','projection.npz','vocab.json','Parser.ttf','Parser.json']:
        if (src/k).is_file():shutil.copyfile(src/k,dst/k)
    with np.load(src/'weights.npz',allow_pickle=False) as f, np.load(src/'projection.npz',allow_pickle=False) as p:
        assert np.array_equal(load(f),p['embedding'])
        for k in ('bias','kernel'):assert np.array_equal(p[k],f['projection.'+k])
        save(dst,{k:f[k] for k in f.files if not k.startswith('projection.')},p)
    with np.load(dst/'weights.npz',allow_pickle=False) as f, np.load(src/'weights.npz',allow_pickle=False) as g:
        assert np.array_equal(load(f),load(g))
        for key in g.files:
            if not key.startswith('projection.embedding'):assert np.array_equal(f[key],g[key])
    print('Full checkpoint', (src/'weights.npz').stat().st_size,'=>',(dst/'weights.npz').stat().st_size,'lossless bytes',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('src',type=Path);p.add_argument('dst',type=Path)
    a=p.parse_args();stage(a.src,a.dst)
