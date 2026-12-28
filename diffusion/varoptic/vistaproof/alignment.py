"""Read-only cross-check of the editor examples, single-font page and three-tier page."""
from layer_core import paths,get,digest,np,sha256,WIDTHS,Iris,dictionary,decode
from pathlib import Path
import argparse
def check_alignment(key,require_browsers=True):
    sources,levels=paths(key);base=sources[192];plain=base/'plain'
    primary=get(plain/'checks/native.json');multiple=get(levels/'checks/native.json')
    a=get(plain/'checks/page.json');b=get(levels/'checks/package.json')
    assert a['html']==digest(plain/'index.html') and b['page']==digest(levels/'index.html')
    assert a['ttf']==b['fonts']['192']==digest(base/'Latent.ttf')
    assert a['credits']==b['credits']
    editor=get(base/'demo.json');assert editor['spec']['ttfSHA256']==a['ttf']
    editor_examples={(prompt,seed):r for (prompt,seed),r in zip(editor['spec']['examples'],editor['checks'],strict=True)}
    subjects={(c['prompt'],c['seed']):c for c in primary['cases']}
    model=Iris('lumen/'+key,False);count=0
    books={w:dictionary(src,w) for w,src in sources.items()}
    variation={192:[0,0,0],384:[0,0,0]}
    alternate=0
    for c in multiple['cases']:
        pair=(c['prompt'],c['seed'])
        x=(levels/'inputs'/(c['id']+'.txt')).read_bytes()
        if 'petControl' in c:
            assert key=='harbor'
            folder=plain/'checks/local-kit'
            receipt=get(folder/'kit.json')
            assert receipt['zip']==get(folder/'verified.json')['zip']
            pet=c['petControl'];ctrl=receipt['controls'][pet]['controls'][1]
            assert pair==(ctrl['prompt'],ctrl['seed'])
            assert x==(folder/Path(ctrl['path']).name).read_bytes()==model.text(*pair).encode('ascii')
            assert c['sha256']==ctrl['textHash']==receipt['members'][ctrl['path']]==sha256(x).hexdigest()
            assert c['choices']==ctrl['choices'] and c['rgb']['192']==ctrl['rgbSHA256']
            alternate+=1
        else:
            r=subjects[pair];e=editor_examples[pair]
            y=(plain/'inputs'/(r['id']+'.txt')).read_bytes()
            assert x==y==model.text(*pair).encode('ascii')
            assert c['sha256']==r['sha256']==e['text']==sha256(x).hexdigest()
            assert c['choices']==r['choices']==e['choices']
            assert c['latents']==r['trace'] and c['rgb']['192']==r['rgb']
            assert c['indices']['192']==r['indices'] and c['indices']['192'][-1]==e['pixels']
        final=list(model.sample(x.decode('ascii')))[-1][0]
        assert sha256(final.astype('<u2')).hexdigest()==c['latents'][-1]
        frames={w:model.palette[decode(final,books[w])] for w in WIDTHS}
        for w,rgb in frames.items():assert sha256(rgb).hexdigest()==c['rgb'][str(w)][-1]
        for w in (192,384):
            f=frames[w];low=frames[w//2].repeat(2,axis=0).repeat(2,axis=1)
            variation[w][0]+=int((f!=low).any(axis=2).sum())
            variation[w][1]+=f.size//3
            variation[w][2]+=int(np.count_nonzero(np.ptp(f.reshape(f.shape[0]//2,2,w//2,2,3),axis=(1,3)).any(axis=2)))
        count+=len(c['latents'])
    print(key,len(multiple['cases'])-alternate,'identical editor examples and',alternate,'paired control lines,',count,'equal 192 frames and',
          count*6144,'shared latent choices.',flush=True)
    for w,(changed,total,vary) in variation.items():
        print(w,'compared with nearest-neighbor 2x of the previous tier:',changed,'of',total,'RGB pixels differ.',
            vary,'of',total//4,'aligned 2x2 neighborhoods contain more than one color.',flush=True)
    if not require_browsers:return
    pl=get(plain/'checks/full/summary.json');tr=get(levels/'checks/full/summary.json')
    assert pl['page']==a['html'] and tr['package']==b
    assert not pl['mismatchedPixels'] and not tr['mismatchedPixels']
    ids={(c['prompt'],c['seed']):c['id'] for c in primary['cases']}
    mapping={c['id']:ids[c['prompt'],c['seed']] for c in multiple['cases'] if 'petControl' not in c}
    n=0
    for engine in ('chrome','firefox'):
        q=get(plain/('checks/full/'+engine+'.json'));z=get(levels/('checks/full/'+engine+'/report.json'))
        assert q['page']==a['html'] and z['package']==b and q['disabled'] and z['disabled']
        captures={(c['id'],c['width'],c['t']):c['rgb'] for c in q['comparisons']}
        for shot in z['checks']:
            if shot['tier']!=192 or shot['id'] not in mapping:continue
            assert shot['rgb']==captures[mapping[shot['id']],shot['width'],shot['t']]
            n+=1
    assert n==4*17*len(mapping)
    print(n,'matched 192 screenshot hashes across the two browser proofs',flush=True)
if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('key');cli.add_argument('--native-only',action='store_true')
    args=cli.parse_args();check_alignment(args.key,not args.native_only)

