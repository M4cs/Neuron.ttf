"""Compare the draft browser's accepted prompts to real HarfBuzz glyph output."""
from pathlib import Path
from hashlib import sha256
import argparse, json, sys
import numpy as np
from tape import line, tape
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent/'latent'))
from check import Font
def config(args):
    root=(here/args.out).resolve()
    assert root.is_relative_to(here)
    model=(here/args.model).resolve()
    font=Font(model/'Latent.ttf')
    meta=json.loads((root/'build.json').read_bytes())
    assert sha256((model/'Latent.ttf').read_bytes()).hexdigest()==meta['source']
    for field in ('width','height','block'):
        if field in meta:assert meta[field]==font.meta[field],field
    for item in meta['seeds']:
        assert sha256(tape(item['seed'],meta['structural']).encode()).hexdigest()==item['sha256']
    assert sha256(line(meta['first'],meta['seed'],meta['structural']).encode()).hexdigest()==meta['lineDigest']
    return root,font,meta

def arguments():
    p=argparse.ArgumentParser()
    p.add_argument('--model',default='../latent/design/fit/joint')
    p.add_argument('--out',default='out')
    p.add_argument('--browser',default='chrome')
    p.add_argument('--bank',help='Override the 4 × 4 decoder.u8 directory for the numerical audit.')
    p.add_argument('--prior',help='Override the prior.json directory for the numerical audit.')
    return p.parse_args()

def verify(args):
    root,font,m=config(args)
    classes={}
    for form, expected in m['forms']:
        prepared=line(form,5218,m['structural'])
        canonical=line(expected,5218,m['structural'])
        shaped=font.shape(prepared,8)
        if canonical not in classes:classes[canonical]=font.shape(canonical,8)
        assert np.array_equal(shaped,classes[canonical]),(form,expected)
    if not m.get('composition'):assert len(classes)==m['promptCount']
    states=[]
    opening=line(m['first'],m['seed'],m['structural'])
    if font.B==4 and m.get('composition'):
        from infer import Sampler
        model=font.path.parent
        prior=(here/args.prior).resolve() if args.prior else model
        if not args.prior and font.meta['K']==2048 and not (prior/'prior.json').exists():
            prior=here.parent/'latent/design/fit/split'
        bank=(here/args.bank).resolve() if args.bank else model
        sampler=Sampler(bank,model,source=prior)
        assert sampler.text(m['first'],m['seed'])==opening
        sampler.test(opening)
        print('All nine stages match the independent numerical sampler, latent trace and decoded pixels.')
    masked=len(font.meta['palette'])-1
    for k in range(9):
        q=font.shape(opening,k)
        assert q.shape==(font.H,font.W)
        if k:
            good=states[-1]!=masked
            # A contextual decoder can refine a visible block when another
            # latent becomes visible. Only the token and mask are monotonic.
            assert (q[good]!=masked).all()
            if not font.meta.get('context'):
                assert np.array_equal(q[good],states[-1][good])
        states.append(q)
    mask_counts=[int(np.count_nonzero(frame==masked)) for frame in states]
    assert mask_counts[0]==font.H*font.W and mask_counts[8]==0 and all(a>b for a,b in zip(mask_counts,mask_counts[1:]))
    print(len(m['forms']),'exact spellings match',len(classes),'canonical HarfBuzz renders.')
    print('Nine PLAY settings. Masked pixels remaining',mask_counts)
    print('UI entropy vectors and startup line match Python.')

if __name__=='__main__':verify(arguments())
