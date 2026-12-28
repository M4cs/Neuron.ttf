"""Read-only check of frozen source tables, text, native hashes and every browser capture."""
from tier_native import *
from tier_page import check_page
from collections import Counter
def audit():
    stamp=get(RUNS/'package.json')
    native=get(RUNS/'native.json')
    assert {k:v for k,v in stamp.items() if k!='page'}==native
    orig=fingerprint()
    for key,row in orig.items():
        assert all(stamp['tiers'][key][k]==v for k,v in row.items())
    assert stamp['trace']==digest(PH/'lens'/'LatentTrace.ttf')
    assert stamp['traceTokens']==313344 and stamp['nativePixels']==6580224 and stamp['nativeFrames']==153
    entries=cases()
    assert entries==[(r['scene'],r['caption'],r['seed']) for r in stamp['cases']]
    lines=(ART/'inputs.txt').read_text(encoding='ascii').splitlines()
    assert len(lines)==3
    check_page(stamp,lines)
    records={r['scene']:r for r in stamp['cases']}
    def resolution(h,w):
        return (768 if h==1440 else 384)//w
    report=get(RUNS/'full/summary.json')
    assert stamp['input']==report['input'] and stamp['page']==report['page']
    assert report['sameBrowserHashes'] and report['restores']==36 and report['pausedSwitches']==24
    assert report['frames']==612 and report['pixels']==150405120 and report['mismatches']==0
    models=Iris('lens',trace=False)
    palette=models.palette
    books={}
    for w,d in SOURCE.items():
        b=w//96
        book=np.fromfile(d/'decoder.u8',np.uint8).reshape(12288,b*b)
        books[w]=np.vstack((book,np.full((1,b*b),len(palette)-1,np.uint8)))
    sizes=(1440,408)
    expected={}
    for (name,prompt,seed),line in zip(entries,lines):
        assert line==models.text(prompt,seed)==(PH/'lens'/'plain/inputs'/(name+'.txt')).read_text(encoding='ascii')
        for step,(z,_) in enumerate(models.sample(line)):
            assert sha256(z.astype('<u2')).hexdigest()==records[name]['latent'][step]
            for w in SOURCE:
                rgb=palette[decode(z,books[w])]
                assert sha256(rgb).hexdigest()==records[name]['rgb'][str(w)][step]
                for vw in sizes:
                    factor=resolution(vw,w)
                    shown=rgb.repeat(factor,axis=0).repeat(factor,axis=1)
                    expected[vw,w,name,step]=sha256(shown).hexdigest()
    assert len(expected)==306
    for browser in ('chrome','firefox'):
        info=get(RUNS/'full'/browser/'report.json')
        assert info['engine']==browser and not info['quick'] and info['sameTextNodes'] and info['scriptDisabled']
        assert info['input']==stamp['input'] and info['page']==stamp['page']
        assert all(item['ttf']==info['ttf'][key] for key,item in orig.items())
        assert (info['frames'],info['pixels'],info['mismatch'])==(306,75202560,0)
        reverse={(c['width'],c['font'],c['name'],c['step']):c['rgb'] for c in info['checks']}
        assert reverse==expected and len(reverse)==len(info['checks'])
        assert all(c['wrong']==0 and c['scale']==resolution(c['width'],c['font']) for c in info['checks'])
        selected=Counter((c['width'],c['font'],c['name'],c['line'],c['characters']) for c in info['selections'])
        assert selected==Counter((vw,w,n,r['inputSHA256'],r['chars']) for vw in sizes for w in SOURCE for n,r in records.items())
        paused={(c['width'],c['font'],c['name'],c['step']):c['rgb'] for c in info['midstep']}
        assert len(paused)==12 and paused=={k:v for k,v in expected.items() if k[-1]==8 and k[1] in (96,192)}
        print(browser,info['version'],'verified',len(reverse),'full screenshot hashes against CPU reference and',len(paused),'paused switches')
if __name__=='__main__':audit()

