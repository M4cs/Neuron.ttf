"""Build a script-free local Iris, Studio or Lens package and compare native and browser pixels."""
from native import *
from package import build,check
import tempfile,traceback
from concurrent.futures import ThreadPoolExecutor,as_completed
def configure(folder):
    root=folder/'checks/profiles'
    root.mkdir(parents=True,exist_ok=True)
    for key in ('TEMP','TMP','TMPDIR','VARPLAIN_PROFILES'):os.environ[key]=str(root)
    tempfile.tempdir=str(root)
def one_browser(engine,folder,stamp,frames,lines,quick):
    started=time.perf_counter()
    cases=cases_from(stamp)
    from live import probe
    save_dir=folder/'checks'/('quick' if quick else 'full')
    save_dir.mkdir(exist_ok=True,parents=True)
    result=probe(engine,folder,save_dir,stamp,frames,lines,quick,cases)
    result['elapsedSeconds']=round(time.perf_counter()-started,3)
    save(save_dir/(engine+'.json'),result)
    expected=6 if quick else len(cases)*(stamp['steps']+1)*2
    assert result['framesChecked']==expected and result['pixelMismatch']==0
    return result
def collect(folder,stamp,results):
    from collections import Counter
    cases=cases_from(stamp)
    expected=Counter((w,n,s) for w in (1440,408) for n,_,_ in cases for s in range(stamp['steps']+1))
    selectors=Counter((w,r['scene'],r['chars']) for w in (1440,408) for r in stamp['cases'])
    hashes={};stats={}
    for name,result in results.items():
        assert result['fontSHA256']==stamp['ttf'] and result['pageSHA256']==stamp['page']
        assert result['fileURL'] and result['scriptingDisabled'] and result['scriptTags']==0
        assert result['framesChecked']==len(expected) and result['mode']=='complete'
        assert result['pixelMismatch']==result['centerMismatch']==0
        assert Counter((x['width'],x['scene'],x['step']) for x in result['frames'])==expected
        assert Counter((x['width'],x['scene'],x['selectedCharacters']) for x in result['selections'])==selectors
        assert all(t['identicalNode'] and t['restored'] for t in result['selections'])
        assert all(t['peak']==t['centers']==t['mismatch']==0 for t in result['frames'])
        assert result['samplePixels']==(768*512+384*256)*len(cases)*(stamp['steps']+1)
        hashes[name]={(x['width'],x['scene'],x['step']):x['sha'] for x in result['frames']}
        stats[name]={k:result[k] for k in ('version','fileURL','scriptingDisabled','framesChecked','samplePixels','pixelMismatch','centerMismatch','viewportWidths')}
        stats[name]['selectionsAndRestores']=len(selectors)
        stats[name]['elapsedSeconds']=result['elapsedSeconds']
        stats[name]['receiptSHA256']=digest(folder/'checks/full'/(name+'.json'))
    assert len(hashes)==2 and hashes['chrome']==hashes['firefox']
    summary=dict(model=stamp['model'],nativeFrames=stamp['samplerFrames'],traceTokens=stamp['matchedLatents'],
        nativePixels=stamp['matchedNativeSites'],equalBrowserHashes=True,ttf=stamp['ttf'],page=stamp['page'],
        credits=stamp['credits'],input=stamp['input'],browsers=stats,
        browserFrames=sum(v['framesChecked'] for v in stats.values()),
        browserPixels=sum(v['samplePixels'] for v in stats.values()),pixelMismatch=0,
        selectionsAndRestores=sum(v['selectionsAndRestores'] for v in stats.values()))
    save(folder/'checks/full/summary.json',summary)
    print('Complete',summary['browserFrames'],'captures,',summary['browserPixels'],'pixels,',summary['selectionsAndRestores'],'restores, zero mismatches',flush=True)
def main():
    start=time.perf_counter()
    p=ArgumentParser(description=__doc__)
    p.add_argument('model',nargs='?',default='iris')
    p.add_argument('--examples',type=Path,help='JSON array of three or six prompt and seed objects')
    p.add_argument('--three',action='store_true',help='Use only the first three examples')
    p.add_argument('--browser',choices=['none','chrome','firefox','both'],default='both')
    p.add_argument('--quick',action='store_true',help='One prompt and three stages per width in the browser, full native checks')
    p.add_argument('--serial',action='store_true',help='Run browsers one at a time')
    args=p.parse_args()
    stamp,frames,lines=reference(args.model,cases=selection(args.model,args.examples,args.three))
    folder=build(stamp,lines)
    print('Ready',folder/'index.html',flush=True)
    if args.browser=='none':return
    configure(folder)
    names=['chrome','firefox'] if args.browser=='both' else [args.browser]
    results={}
    with ThreadPoolExecutor(max_workers=1 if args.serial else 2) as pool:
        jobs={pool.submit(one_browser,engine,folder,stamp,frames,lines,args.quick):engine for engine in names}
        for task in as_completed(jobs):
            try:results[jobs[task]]=task.result()
            except Exception:
                print('Failed',jobs[task],flush=True)
                traceback.print_exc()
    if len(results)!=len(names): raise RuntimeError('Incomplete browser run')
    if len(results)==2 and not args.quick:
        collect(folder,stamp,results)
        timing=dict(elapsedSeconds=round(time.perf_counter()-start,3),nativeSeconds=stamp['nativeSeconds'],
                    medianHarfBuzzMs=stamp['medianHarfBuzzMs'],browserSeconds={k:r['elapsedSeconds'] for k,r in results.items()})
        save(folder/'checks/full/timing.json',timing)
        print(timing,flush=True)
if __name__=='__main__':main()

