"""Independent, offline reconstruction and prompt-only browser panels."""
import argparse
from detail import *
from check import Font, decode, capture
from infer import Sampler

EXAMPLES=[3095,4952,11142,1238]
PROMPTS=[(0,7),(1,10),(3,4),(4,14)]

def reconstruct(names,ids=EXAMPLES,slug='reconstruction',zoom=2):
    ledger,s,z,t=data()
    direct=Font(OUT/'nearest/Direct.ttf')
    decoders=[(name,Font(OUT/name/'Decode.ttf')) for name in names]
    panels=[]
    for idx in ids:
        assert s[idx]!='train'
        r=ledger[idx]
        target=t[idx]
        direct.test(direct.line(target),target)
        panels.append((f'Original {idx}   /   '+r['split'].replace('test_','unseen '),direct,direct.line(target),None))
        for name,font in decoders:
            book=np.fromfile(font.path.parent/'decoder.u8',dtype='u1').reshape(-1,P)
            encoded=z[idx]
            if font.meta.get('packing')==3:
                encoded=np.memmap(font.path.parent/'codes.u16',mode='r',dtype='<u2',shape=z.shape)[idx]
            if font.meta.get('context'):
                from hdtree import Decoder
                expected=Decoder(font.path.parent).decode(z[idx])[0]
            else:expected=decode(encoded,book)
            line=font.line(encoded)
            font.test(line,expected)
            label={'nearest':'Nearest   /   96 x 64 doubled','modal':'Learned   /   local 4 x 4 patches','context':'96 input   /   spatial decoder','native2048':'192 input   /   2,048 codes','native4096':'192 input   /   4,096 codes','native12288':'192 input   /   12,288 codes'}.get(name,name)
            panels.append((label,font,line,None))
    capture(OUT/slug,panels,len(names)+1,zoom,True)

def generate(names,prompts=PROMPTS,slug='sampled',zoom=2):
    base=Sampler(BANK,MODEL)
    models=[(name,Sampler(OUT/name,OUT/name,source=None if (OUT/name/'prior.json').exists() else MODEL)) for name in names]
    panels=[]
    for key,seed in prompts:
        prompt=base.meta['prompts'][key]
        text=base.text(prompt,seed)
        trace=list(base.sample(text))
        for name,sampler in models:
            assert sampler.text(prompt,seed)==text
            for (z0,p0),(z1,p1) in zip(trace,sampler.sample(text)):
                if sampler.prior['decoder']==base.prior['decoder']:assert np.array_equal(z0,z1)
                else:assert np.array_equal(z0==base.mask,z1==sampler.mask)
                if name=='nearest':
                    assert np.array_equal(p0.repeat(2,0).repeat(2,1),p1)
            sampler.test(text)
            title=prompt.split(' beneath')[0].split(' beside')[0].split(' in a')[0].split(' over')[0]
            panels.append((f'{name} / {title} / {seed}',sampler.font,text,8))
    capture(OUT/slug,panels,len(names),zoom,True)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('kind',choices=['generate','reconstruct'])
    ap.add_argument('names',nargs='+')
    ap.add_argument('--zoom',type=int,default=2)
    ap.add_argument('--slug')
    a=ap.parse_args()
    globals()[a.kind](a.names,zoom=a.zoom,**({'slug':a.slug} if a.slug else {}))
