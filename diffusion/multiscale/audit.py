"""Inspect Neuron.ttf and independently recover its neural parameters.

Use --posterior for a complete numerical rebuild of the sampler from DIFW.
Requires the checked-in model directory and its compiled Neuron.ttf.
"""
from pathlib import Path
import argparse, hashlib, io, json, struct, sys
import numpy as np
from fontTools.ttLib import TTFont

HOME=Path(__file__).resolve().parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
def check(root,posterior=False):
    if not __debug__:raise SystemExit('Assertions must be enabled.')
    binary=(root/'Neuron.ttf').read_bytes()
    assert binary[:4]==b'\0\1\0\0' and len(binary)%4==0
    assert int(np.frombuffer(binary,dtype='>u4').sum(dtype=np.uint64))%(1<<32)==0xb1b0afba
    f=TTFont(io.BytesIO(binary),lazy=True,recalcTimestamp=False,checkChecksums=2)
    tables=f.reader
    for tag in tables.keys():tables[tag]
    assert not {'SVG ','sbix','CBDT','CBLC','EBDT','EBLC','fpgm','prep'}.intersection(tables.keys())
    # Empty glyphs encode state. All nonempty glyph outlines must be
    # the exact same square with one contour and no executed bytecode.
    head=tables['head']
    long=struct.unpack_from('>h',head,50)[0]
    assert long in (0,1)
    loc=np.frombuffer(tables['loca'],dtype='>u4' if long else '>u2').astype(int)*(1 if long else 2)
    assert len(loc)==1+struct.unpack_from('>H',tables['maxp'],4)[0]
    glyf=tables['glyf']
    outlines={glyf[i:j] for i,j in zip(loc[:-1],loc[1:]) if j>i}
    assert len(outlines)==1,len(outlines)
    square=next(iter(outlines))
    n,x,y,x1,y1,point,instructions=struct.unpack_from('>hhhhhHH',square)
    assert n==1 and x1-x==y1-y>0 and point==3 and instructions==0
    assert struct.unpack_from('>H',tables['COLR'])[0]==0
    assert struct.unpack_from('>I',tables['GSUB'])[0]==0x00010001
    assert [a.axisTag for a in f['fvar'].axes]==['PLAY']
    manifest=json.loads(tables['DIFS'])
    spec=manifest['spec']
    assert json.loads((root/'spec.json').read_bytes())==spec
    assert manifest['training']==json.loads((root/'training.json').read_bytes())
    assert sha(tables['GSUB'])==manifest['samplerSha256']
    weights=tables['DIFW']
    assert sha(weights)==manifest['weightsSha256'] and weights==(root/'weights.npz').read_bytes()
    rev=(root/'reverse.u8').read_bytes()
    assert sha(rev)==manifest['reverseSha256']
    assert len(rev)==manifest['rows']*(spec['symbols']-1)
    tab=np.frombuffer(rev,dtype='uint8').reshape(spec['steps'],spec['conditions'],spec['stencils'],-1)
    assert tab.max()<=spec['bins'] and np.all(tab[:,:,:,1:]>=tab[:,:,:,:-1])
    with np.load(io.BytesIO(weights),allow_pickle=False) as z:
        from pack import load as embedding
        bits=embedding(z)
        kernel=z['projection.kernel']
        bias=z['projection.bias']
        assert bits.max()==1 and bits.min()==0
        assert bits.shape==((len(spec['subjects'])+len(spec['scenes']))*spec['blocks'],spec['features'])
        assert kernel.shape==(spec['features'],spec['block']**2)
        assert np.packbits(bits,axis=1,bitorder='little').tobytes()==(root/'learned.bin').read_bytes()
        assert kernel.astype('int8').tobytes()==(root/'matrix.i8').read_bytes()
        assert bias.astype('<i2').tobytes()==(root/'bias.i16').read_bytes()
        with np.load(root/'projection.npz',allow_pickle=False) as pr:
            for k in pr.files:assert np.array_equal(bits if k=='embedding' else z['projection.'+k],pr[k])
        params=bits.size+kernel.size+bias.size
        denoiser=sum(z[k].size for k in z.files if not k.startswith('projection.') and k!='hot')
        assert denoiser==manifest['training']['denoiser']
        assert params+denoiser==manifest['training']['params']
    # The modular adders are exact on the entire learned codebook.
    lo=hi=None
    wt=kernel.astype('float32')
    for i in range(0,len(bits),2048):
        raw=bits[i:i+2048].astype('float32')@wt+bias
        low,high=int(raw.min()),int(raw.max())
        lo=low if lo is None else min(lo,low)
        hi=high if hi is None else max(hi,high)
    assert spec['origin']<=lo and hi<spec['origin']+spec['modulus'],(lo,hi)
    print(manifest['name'],len(binary),'bytes. SHA-256',sha(binary),flush=True)
    print('One unique square,',len(loc)-1,'glyph IDs,',params+denoiser,'parameters,',manifest['rows'],'CDFs. Raw projection range',lo,hi,flush=True)
    if posterior:
        # Re-run every conditional neural prediction rather than trusting
        # a manifest or a comparison of hashes alone.
        sys.path.insert(0,str(HOME/'engine'))
        from finetune import configure
        from sweep import lower
        import torch
        assert (spec['w'],spec['h']) in {(72,48),(96,64),(144,96)}
        import score as model
        torch.set_num_threads(3)
        configure(model,spec['steps'],spec['masks'])
        net=model.load(io.BytesIO(weights))
        checked=[]
        def compare(name,i,data):
            diff=np.count_nonzero(tab[i]!=data)
            assert diff==0,(i,diff)
            checked.append(i)
        lower(model,net,{'selected':spec['temperatures']},compare)
        assert checked==list(range(spec['steps']))
        print('DIFW reproduced all',len(rev),'reverse probability bytes.')
    return manifest
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model',help='xl, hd, max or path to a model output folder')
    parser.add_argument('--posterior',action='store_true')
    a=parser.parse_args()
    check(HOME/a.model/'out' if (HOME/a.model/'out/spec.json').is_file() else Path(a.model),a.posterior)
