"""Verify and summarize a complete two-resolution Trail run without copying large artifacts."""
import json,sys,re
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from build import TRAIL,digest,model_path

SIZES={'vartrail':(192,128),'vartrail96':(96,64)}
WIDTHS={1440:(768,512),408:(384,256)}
VIEWPORTS=[320,360,390,412,480,645,646,768,900,901,1024,1215,1216,1280,1440]
read=lambda p:json.loads(p.read_bytes())
def summary(root,model,size):
    archive=root/'_checks'/model
    out=root/model
    source=model_path(model)
    stamp=read(archive/'native.json')
    assert stamp['model']==model
    assert stamp['steps']==8 and (stamp['width'],stamp['height'])==size
    assert stamp['ttf']==digest(out/'Neuron.ttf')==digest(source/'Latent.ttf')
    assert stamp['input']==digest(out/'inputs.txt') and stamp['page']==digest(out/'index.html')
    assert stamp['samplerFrames']==54 and stamp['matchedNativeSites']==54*size[0]*size[1]
    assert len(stamp['cases'])==len(TRAIL)
    for row,(name,prompt,seed) in zip(stamp['cases'],TRAIL):
        text=(out/'inputs'/(name+'.txt')).read_bytes()
        assert (row['scene'],row['caption'],row['seed'])==(name,prompt,seed)
        assert row['inputSHA256']==sha256(text).hexdigest() and row['chars']==len(text)
        assert re.fullmatch(re.escape(prompt)+r'\|[A-Z2-7]{12289}\.',text.decode('ascii'))
        assert len(row['steps'])==len(set(row['steps']))==9
    result=dict(native=stamp,nativeSHA256=digest(archive/'native.json'),fontBytes=(out/'Neuron.ttf').stat().st_size,browsers={})
    panel_hashes=[]
    for browser in ['chrome','firefox']:
        path=archive/(browser+'.json')
        check=read(path)
        assert check['mode']=='complete' and check['browser']==browser
        assert check['fileURL'] and check['scriptingDisabled'] and check['scriptTags']==0
        assert check['fontSHA256']==stamp['ttf'] and check['pageSHA256']==stamp['page']
        assert check['viewportWidths']==VIEWPORTS
        assert check['framesChecked']==len(check['frames'])==108
        expect=Counter((w,n,k) for w in WIDTHS for n,_,_ in TRAIL for k in range(9))
        assert Counter((x['width'],x['scene'],x['step']) for x in check['frames'])==expect
        assert check['centerMismatch']==check['pixelMismatch']==0
        mapping={}
        for frame in check['frames']:
            assert frame['peak']==frame['centers']==frame['mismatch']==0
            w,h=WIDTHS[frame['width']]
            assert frame['pixels']==w*h
            mapping[(frame['width'],frame['scene'],frame['step'])]=frame['sha']
        assert check['samplePixels']==sum(x['pixels'] for x in check['frames'])==26542080
        selections=check['selections']
        expect=Counter((w,r['scene'],r['chars']) for w in WIDTHS for r in stamp['cases'])
        assert Counter((x['width'],x['scene'],x['selectedCharacters']) for x in selections)==expect
        assert all(x['identicalNode'] and x['restored'] for x in selections)
        panel_hashes.append(mapping)
        slim={k:check[k] for k in ('version','fileURL','scriptingDisabled','scriptTags','framesChecked','samplePixels','pixelMismatch','centerMismatch')}
        slim.update(receiptSHA256=digest(path),identicalNodeSelections=len(selections),exactRestores=len(selections))
        result['browsers'][browser]=slim
    assert panel_hashes[0]==panel_hashes[1]
    result['sameBrowserPixels']=True
    result['orderedPanelDigest']=sha256(b''.join(bytes.fromhex(v) for k,v in sorted(panel_hashes[0].items()))).hexdigest()
    return result
def collect(root):
    results={m:summary(root,m,sz) for m,sz in SIZES.items()}
    assert len({item['native']['input'] for item in results.values()})==1
    totals=Counter()
    for item in results.values():
        n=item['native']
        totals.update(nativeFrames=n['samplerFrames'],nativeSites=n['matchedNativeSites'])
        for info in item['browsers'].values():
            totals.update(browserFrames=info['framesChecked'],browserPixels=info['samplePixels'],
                          pixelMismatch=info['pixelMismatch'],selections=info['identicalNodeSelections'],restores=info['exactRestores'])
    assert totals==dict(nativeFrames=108,nativeSites=1658880,browserFrames=432,browserPixels=106168320,pixelMismatch=0,selections=48,restores=48)
    return dict(models=results,totals=dict(totals),displaySizes={str(k):list(v) for k,v in WIDTHS.items()},viewportChecks=VIEWPORTS)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path,help='Folder holding vartrail, vartrail96 and _checks')
    p.add_argument('--dest',type=Path,default=HERE/'receipts.json')
    args=p.parse_args()
    report=collect(args.root)
    args.dest.write_bytes((json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps(report['totals'],sort_keys=True))

