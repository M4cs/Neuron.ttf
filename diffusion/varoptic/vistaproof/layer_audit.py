"""Replay all expected pixels without a browser, compare to saved screenshot receipts."""
from layer_core import WIDTHS,paths,base_hashes,fingerprint,get,sha256,dictionary,Iris,decode
from layer_page import validate
from layer_browser import selected,states,displayed,SIZES

def audit(key,mode):
    src,out=paths(key);checks=out/'checks';dst=checks/mode
    m=get(checks/'native.json');proof=get(checks/'package.json')
    lines=(out/'inputs.txt').read_bytes().decode('ascii').splitlines()
    assert m['key']==key and len(lines)==len(m['cases']) and 1<=len(lines)<=(8 if key=='harbor' else 6)
    assert base_hashes(src[192])==m['base']
    for w,meta in fingerprint(key).items():
        assert all(m['tiers'][w][k]==v for k,v in meta.items())
    stages=len(lines)*17
    assert (m['sharedLatents'],m['nativeFrames'],m['nativePixels'],m['fullFontLatents'])==(
        stages*6144,stages*3,stages*sum(w*w*2//3 for w in WIDTHS),stages*3*6144)
    assert proof==validate(out,m,lines)
    model=Iris('lumen/'+key,trace=False)
    books={w:dictionary(src[w],w) for w in WIDTHS}
    expected={};restores={};paused={}
    active={c['id'] for c in selected(m,mode)}
    for c,line in zip(m['cases'],lines,strict=True):
        name=c['id']
        assert line==model.text(c['prompt'],c['seed']) and line.count('|')==1
        assert len(line)==c['chars'] and sha256(line.encode('ascii')).hexdigest()==c['sha256']
        for t,(grid,_) in enumerate(model.sample(line)):
            assert c['latents'][t]==sha256(grid.astype('<u2')).hexdigest()
            for w,book in books.items():
                indices=decode(grid,book);frame=model.palette[indices]
                assert sha256(indices.astype('<u2')).hexdigest()==c['indices'][str(w)][t]
                assert sha256(frame).hexdigest()==c['rgb'][str(w)][t]
                if name not in active or t not in states(mode):continue
                for width,_ in SIZES:
                    shot=displayed(frame,width);k=(width,w,name,t)
                    expected[k]=(shot.size//3,sha256(shot).hexdigest())
                    if t==8 and w in (96,192):paused[k]=expected[k]
                    if t==16:restores[width,w,name]=(c['chars'],c['sha256'])
        assert model.choices==c['choices']
    summary=get(dst/'summary.json')
    assert summary['package']==proof and summary['key']==key and summary['mode']==mode
    assert summary['sameBrowserHashes'] and summary['nativeFrames']==m['nativeFrames'] and summary['mismatchedPixels']==0
    assert len(expected)*2==summary['browserFrames'] and len(paused)*2==summary['pausedSwitches']
    assert len(restores)*2==summary['selections'] and sum(v[0] for v in expected.values())*2==summary['displayedPixels']
    delays=0
    for engine in ('chrome','firefox'):
        r=get(dst/engine/'report.json')
        assert r['version']==summary['versions'][engine] and r['engine']==engine and r['mode']==mode
        assert r['package']==proof and r['sameTextNodes'] and r['disabled'] and r['scripts']==0 and r['fileURL'] and r['offline']
        assert r['frames']==len(expected) and r['pixels']*2==summary['displayedPixels'] and r['mismatch']==0
        assert set((320,390,408,768,1024,1440)).issubset(r['widths'])
        for field,values in (('checks',expected),('paused',paused)):
            assert len(values)==len(r[field])
            assert {(c['width'],c['tier'],c['id'],c['t']):(c['pixels'],c['rgb']) for c in r[field]}==values
        assert len(r['selections'])==len(restores)
        assert {(c['width'],c['tier'],c['id']):(c['chars'],c['line']) for c in r['selections']}==restores
        delays+=len(r['latePaints'])
    assert summary['latePaints']==delays
    print('Verified from numerical replay',key,mode,summary['browserFrames'],'browser frames,',
          summary['displayedPixels'],'pixels,',summary['selections'],'selections,',summary['pausedSwitches'],'paused switches.',flush=True)

