"""Verify saved browser receipts against reference RGB, input strings and packaged font."""
import argparse
from vista import checked,get,sha256,digest,np
from packageproof import check,page

def audit(key,mode='full'):
    d,m,lines,rgb=checked(key)
    out=d/'plain';checks=out/'checks';dst=checks/mode
    package=get(checks/'page.json')
    assert package==check(out,m,lines)
    assert (out/'index.html').read_bytes()==page(m,lines).encode()
    assert m['pixels']==m['frames']*128*192 and m['sites']==m['frames']*64*96
    assert len(m['cases'])*17==m['frames']
    expected={}
    raw={}
    for i,c in enumerate(m['cases']):
        if i and mode=='quick':break
        for width,factor in [(1440,4),(408,2)]:
            raw[width,c['id']]=(c['chars'],c['sha256'])
            for k in (range(17) if mode=='full' else (0,8,16)):
                scaled=rgb[i,k].repeat(factor,0).repeat(factor,1)
                expected[width,c['id'],k]=(scaled.shape[0]*scaled.shape[1],sha256(scaled).hexdigest())
    summary=get(dst/'summary.json')
    assert (summary['key'],summary['mode'],summary['page'],summary['ttf'])==(key,mode,package['html'],package['ttf'])
    assert summary['chromeFirefoxIdentical'] and summary['scripts']==0 and summary['nativeFrames']==m['frames']
    assert summary['selections']==len(raw)*2 and summary['browserFrames']==len(expected)*2
    assert summary['pixels']==sum(pix for pix,_ in expected.values())*2 and summary['mismatchedPixels']==0
    transient=0
    for engine in ('chrome','firefox'):
        report=get(dst/(engine+'.json'))
        assert report['engine']==engine and report['version']==summary['versions'][engine]
        assert report['mode']==mode and report['fileURL'] and report['disabled'] and report['scripts']==0
        assert report['page']==package['html'] and report['native']==package['native'] and report['ttf']==package['ttf']
        assert {320,390,645,961,1440}<=set(report['widths'])
        frames=report['comparisons'];texts=report['selections']
        assert report['frames']==len(expected)==len(frames) and len(raw)==len(texts)
        assert report['pixels']*2==summary['pixels'] and report['settledDifferences']==0
        assert all(q['sameNode'] and q['exactRestoration'] for q in texts)
        assert {(q['width'],q['id']):(q['chars'],q['selected']) for q in texts}==raw
        assert all(q['mismatch']==0 for q in frames)
        assert {(q['width'],q['id'],q['t']):(q['pixels'],q['rgb']) for q in frames}==expected
        assert report['transientFrames']==sum(r['initialDifference']>0 for r in frames)
        transient+=report['transientFrames']
    assert transient==summary['transientFrames']
    print(key,mode,'passed independently from receipt hashes:',summary['browserFrames'],'browser frames,',
          summary['pixels'],'pixels,',summary['selections'],'text selections,',transient,'retries.')
if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('key')
    cli.add_argument('--mode',choices=['quick','sample','full'],default='full')
    args=cli.parse_args();audit(args.key,args.mode)

