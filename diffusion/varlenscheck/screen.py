"""CPU-only local screen for Lumen look, vista and compatible six-region font variants."""
from audit import *
from crossed import once,variance
from retrieval import closest
from refine import tighten
from cases import prepare
import subprocess,csv

def describe(args):
    root=args.out
    spec=read(root/'audit.json')
    m=read(root/'generation.json');v=read(root/'variation.json')
    c=read(root/'closest.json');s=read(root/'neighbors.json')['sets'];disp=read(root/'cases.json')
    selections=records(root/'closest.jsonl')
    with (root/'categories.csv').open('w',encoding='utf8',newline='')as f:
        w=csv.writer(f)
        w.writerow(['category','prompt','neutralPrompt','reachableModes','sampledModes','seedFrames',
            'regionMedianLumaCorrelation','fineMedianLumaCorrelation','regionMedianRGB16','fineMedianRGB16',
            'nearestCandidateRMSE','closestPossibleRMSE','largestTrainLayoutCorrelation','verifiedNearest'])
        for r in m['reachable']:
            cl=r['label'];info=v['categories'][cl]
            subset=[k for k in selections if k['category']==cl]
            def stat(k,j):return round(info['changes'][k][j]['median'],5)
            w.writerow([cl,r['caption'],r['neutral'],r['reachable'],info['modesInSeeds'],info['seedFrames'],
                stat('regions','lumaNCC'),stat('fine','lumaNCC'),stat('regions','coarseRMSE'),stat('fine','coarseRMSE'),
                round(min(k['color']['rmse']for k in subset),5),round(min(k['lower']for k in subset),5),
                round(max(k['layout']['ncc']for k in subset),5),sum(k['certified']for k in subset)])
    report=['# '+spec['model']+' · Private source and diversity screen','',
        f"{c['queries']:,} text runs produced {c['unique']:,} distinct RGB frames. The fixed caption grid uses {spec['modes']} modes, {spec['draws']} regional draws and {spec['draws']} fine tapes per category. An additional {spec['seeds']} ordinary seeds per category use the supplied prompts.",
        '',f"The native font matched {m['native']} HarfBuzz checks during sampling and all {disp['shaped']} displayed records during independent playback. Both counts include repeated inputs. The submitted font SHA-256 is `{spec['files']['Latent.ttf']}`.",'',
        '## Which characters move the image?','',
        '| Changed input | Median pixels changed | Median coarse RGB RMSE | Median layout correlation | Unchanged outputs |',
        '|---|---:|---:|---:|---:|']
    for tag,name in [('mode','Mode digit'),('regions','Six region digits'),('fine','Fine tape'),('order','Reveal order'),('roll','Fine draw'),('letter','One regional digit'),('sky','Background digit')]:
        a=v['paired'][tag]
        report.append(f"| {name} | {a['pixelPct']['median']:.2f}% | {a['coarseRMSE']['median']:.3f} | {a['lumaNCC']['median']:.5f} | {a['identical']}/{a['pixelPct']['n']} |")
    report+=['','| Variance measure | Mode | Regions within mode | Fine within mode and regions |','|---|---:|---:|---:|']
    for k,name in [('raw','Raw RGB'),('coarse','12 × 8 RGB'),('structure','Normalized 24 × 16 luma'),('edges','Normalized 24 × 16 edge strength')]:
        a=v['shares'][k]
        report.append(f"| {name} | {a['mode']:.3f}% | {a['regions']:.3f}% | {a['fine']:.3f}% |")
    report+=['','Finite, nested decomposition of within-caption variance, retaining interactions in the later factor. Coarse changes measure lighting and framing along with shape. A correlation near one can coexist with different colors. These paired draws do not establish the number of possible compositions.']
    for r in m['reachable']:
        if r['caption']!=r['neutral']:report+=['',f"The literal caption “{r['caption']}” reaches {r['reachable']} modes. Ordinary seeds keep it. The balanced grid uses “{r['neutral']}” to reach every mode."]
    report+=['','## Closest training photographs','',
      f"The search included {spec['sources']:,} training photographs and their horizontal reflections. There were {c['exact']} exact whole-frame matches. The lowest observed root-mean-square error was {c['distances']['min']:.3f} on a 0–255 scale. The lower bound across all searches was {c['bounds']['min']:.3f}. Bounded refinement established the nearest full-size candidate for {c['certified']} of {c['queries']} inputs. For the others, the best candidate gives an upper bound on the nearest distance.",
      '',f"Median candidate RMSE was {c['distances']['median']:.2f}. A separate first-pass screen on 76 training photos excluding their own source group yielded median {s['leaveGroupOut']['directRMSE']['median']:.2f}. Compare this control with the first-pass model median of {s['all']['directRMSE']['median']:.2f}. The closest candidate shared the requested label for {c['matchingCategory']} of {c['queries']} runs. Color resemblance does not establish a subject match.",
      '',f"The highest normalized luma correlation was {c['ncc']['max']:.4f}. Shared horizons can produce high correlation. The search recovered the correct training source for {s['positiveExact']['recovered']}/19 unchanged, {s['positiveMirror']['recovered']}/19 mirrored and {s['positiveBlurMirror']['recovered']}/19 block-averaged mirrored positive controls.",
      '','These checks cover aligned photographs and horizontal reflections. They cannot exclude transformed crops, learned fragments or memorized teacher responses. The experiment uses training-only reference pixels. Commons creator identity is incomplete.']
    if not spec['matchedDictionaryTrain']:report+=['','The selected reference pool differs from the dictionary training ledger. Treat this as an alternate reference-pool screen.']
    report+=['','See variation.png, closest-rgb.png and closest-layout.png. The four topic sheets use ordinary seeds zero through three. The adjacent SHEET-CREDITS.txt lists sources, changes and photo links. Keep TF-FLOWERS-CREDITS.txt, COMMONS-CREDITS.txt and LICENSE-Metadata.txt with these private results.','']
    (root/'REPORT.md').write_bytes('\n'.join(report).encode())
def verify(args,replay=False):
    root=args.out
    spec=read(root/'audit.json')
    assert spec['model']==args.model and spec['photos']==args.photos
    for k,h in spec['files'].items():assert digest(args.d/k)==h,k
    for k,h in spec['credits'].items():assert digest(root/k)==h
    frames=np.load(root/'frames.npy',mmap_mode='r')
    rows=records(root/'frames.jsonl')
    generation=read(root/'generation.json')
    assert sha(frames)==generation['pixels']and digest(root/'frames.jsonl')==generation['records']
    assert len(rows)==len(frames)and all(sha(x)==r['pixels']for x,r in zip(frames,rows))
    assert digest(root/'one-letter.jsonl')==generation['probes']
    assert digest(root/'neighbors.jsonl')==read(root/'neighbors.json')['records']
    assert digest(root/'closest.jsonl')==read(root/'closest.json')['records']
    reports=records(root/'closest.jsonl')
    assert all(x['hash']==r['pixels']and x['lower']<=x['color']['rmse']+1e-5 for x,r in zip(reports,rows))
    spec_cases=read(root/'cases.json')
    assert digest(root/'cases.rgb')==spec_cases['images']and digest(root/'shown.jsonl')==spec_cases['displayed']
    labels,photos=sources(args)
    assert labels==records(root/'train.jsonl')
    checks=read(root/'neighbors.json')['sets']
    assert all(checks[k]['recovered']==19 for k in ['positiveExact','positiveMirror','positiveBlurMirror'])
    if replay:
        model=Probe(args)
        for r in records(root/'shown.jsonl'):model.verify(r,frames[r['slot']])
        assert model.checks==spec_cases['shaped']
        for row in labels:source(row,photos)
    keys=(HERE/'include.txt').read_text('utf8').splitlines()
    results={p.name:digest(p)for p in root.iterdir()if p.is_file()and p.name!='manifest.json'}
    evidence=dict(results=results,sources={k:digest(HERE/k)for k in keys})
    path=root/'manifest.json'
    if path.exists():assert read(path)==evidence,'Local sources or evidence changed'
    else:put(path,evidence)
    print('Verified',len(evidence['sources']),'sources and',len(results),'artifacts',digest(path),flush=True)
def run(args):
    setup(args)
    model=Probe(args)
    once(model);variance(args);closest(args);tighten(args)
    prepare(args,model)
    subprocess.run(['node',str(HERE/'boards.mjs'),args.run],check=True)
    describe(args);verify(args)
if __name__=='__main__':
    options=cli()
    if options.verify:verify(options,True)
    else:run(options)
