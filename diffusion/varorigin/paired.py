"""Matched Studio-versus-candidate layouts, tapes, and membership sensitivity."""
from nearest import *
from factorial import variance
from scipy.spatial.distance import pdist,squareform
from collections import defaultdict

def nested(a):
    out={}
    for block in [1,16]:
        v=[variance(average(x,block))for x in a]
        u=np.asarray([x['total']for x in v])
        out[str(block)]={k:float(np.average([x['nested'][k]for x in v],weights=u))for k in v[0]['nested']}
    # Paired scales: all comparisons change one factor under identical samples.
    for axis,name in [(2,'regional'),(3,'local')]:
        b=np.moveaxis(a,axis,0)
        data=[]
        for i in range(b.shape[1]):
            x=b[0,i].reshape(-1,128,192,3);y=b[1,i].reshape(-1,128,192,3)
            data.extend(rgbpairs(p,q)for p,q in zip(x,y))
        out[name]=loss_summary(data)
    return out
def distances(images):
    summaries=[]
    for k in [4,16]:
        blocks=np.stack([average(x,k)for x in images])
        d=blocks.reshape(len(blocks),-1)
        v=pdist(d)/np.sqrt(d.shape[1]);matrix=squareform(v)
        np.fill_diagonal(matrix,np.inf)
        summaries.append(dict(block=k,pairs=stats(v),nearest=stats(matrix.min(1)),close5=int((v<5).sum()),close12=int((v<12).sum())))
    return summaries
def within(frames,manifest):
    classes=sorted(set(r['classId']for r in manifest));summaries=[]
    for cl in classes:
        group=[r for r in manifest if r['classId']==cl]
        cells=frames[[r['slot']for r in group]]
        summary=distances(cells)
        summaries.append(dict(label=group[0]['prompt'],modes=len({r['group']for r in group}),scales=summary))
    out={}
    for j,k in enumerate([4,16]):
        out[str(k)]={metric:float(np.mean([r['scales'][j][metric]['median']for r in summaries]))for metric in ['pairs','nearest']}
        for m in ['close5','close12']:out[str(k)][m]=sum(r['scales'][j][m]for r in summaries)
    return dict(byCaption=summaries,meanCaptionMedians=out)
def compare(target,baseline):
    paths=[baseline,target]
    cfg=[read(p/'inputs.json')for p in paths]
    names=[c['model']for c in cfg]
    assert len(set(names))==2
    assert cfg[0]['license']==cfg[1]['license']
    da,db=[c['sourceQuery']for c in cfg]
    assert da['classes']==db['classes']
    count=min(da['n'],db['n'])
    assert da['seeds'][:count]==db['seeds'][:count]
    sf=[read(p/'factorial.json')for p in paths]
    for key in ['rseeds','tseeds']:assert sf[0][key][:2]==sf[1][key][:2]
    manifest=[rows(p/'natural.jsonl')for p in paths]
    for l,r in zip(*manifest,strict=True):
        assert l['sha']==r['sha'] and l['prompt']==r['prompt'] and l['seed']==r['seed']
    grids=[np.load(p/'grid.npy',mmap_mode='r')for p in paths]
    natural=[np.load(p/'natural.npy',mmap_mode='r')for p in paths]
    report=dict(editions=names,overlapModes=count,matchedText=len(manifest[0]),draws=2,
       note='Across editions, teacher checkpoint, denoising steps, correlation, response count and mode count can differ. Compare output behavior only.',
       shared={},full={},natural={},teacher={})
    for i,key in enumerate(names):
        report['teacher'][key]={k:cfg[i]['sourceQuery'][k]for k in ('teacher','source','n','rho','steps','cfg','copies')}
        small=grids[i][:,:count,:2,:2]
        report['shared'][key]=nested(small)
        report['full'][key]=nested(grids[i][:,:,:2,:2]) if count!=grids[i].shape[1] else report['shared'][key]
        report['natural'][key]=within(natural[i],manifest[i])
        print(key,'shared',report['shared'][key]['1'],report['shared'][key]['16'],'region16',report['shared'][key]['regional']['rmse16']['median'],'tape16',report['shared'][key]['local']['rmse16']['median'],flush=True)
        print('Fixed seeds',report['natural'][key]['meanCaptionMedians'],flush=True)
    report['sameTextRGB']=loss_summary([rgbpairs(x,y)for x,y in zip(*natural)])
    # Display the same full strings for a fixed subset. Save the native witness for each.
    selected=[0,7,21]
    witness=[]
    for i,key in enumerate(names):
        m=Iris(key,trace=False)
        for r in manifest[i]:
            if r['seed'] not in selected:continue
            line=m.text(r['prompt'],r['seed'])
            assert sha(line.encode())==r['sha']
            image=m.palette[m.font.shape(line,m.steps)]
            assert np.array_equal(natural[i][r['slot']],image)
            witness.append(dict(model=key,rgb=sha(image),slot=r['slot'],prompt=r['prompt'],seed=r['seed'],textSHA=r['sha'],group=r['group']))
    report['witness']=witness;report['seeds']=selected
    report['baselineFolder']=baseline.name
    save(target/'paired.json',report)
    print(len(witness),'paired images match native TTF')
if __name__=='__main__':
    p=options(__doc__);p.add_argument('--baseline',type=slug,default='studio')
    a=p.parse_args()
    target,*_=dirs(a)
    compare(target,HOME/'origin'/a.baseline)
