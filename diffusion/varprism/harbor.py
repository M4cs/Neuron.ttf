"""Run only Harbor's 64 native cat and dog frames through the sealed Solis probes."""
from patchscore import *
from patchscale import Zoom,sample
from patchdetail import Detail
import gc
HARBOR='674a652ccf9e766bdfe66b0328d7ed2bf2133d007e337fc07d35c92da6fb78b6'
BATCH='7500ce0407489190bbb2fefc487442f458fb9e4f2563144d63059cff820d9be5'
CONTROL='9732727bf0209f863105530310102c9101e6c56c56582f5e23ee929427915343'
PAIR=ROOT/'camera/comparisons/harbor-solis'
HEREOUT=PATCH/'harbor'
if os.environ.get('NEURON_HARBOR_CHECK'):HEREOUT=HEREOUT/'runs'/label(os.environ['NEURON_HARBOR_CHECK'])
PROBES=[('integer',Retriever,'calibration.json','native.jsonl'),('zoom',Zoom,'zoom.json','zoom-native.jsonl'),('central',Detail,'detail.json','detail-native.jsonl')]

def inputs():
    lock=PATCH/'manifest.json'
    assert digest(lock)==CONTROL
    sealed=read(lock)
    for name,h in sealed['source'].items():assert digest(HERE/name)==h
    for name,h in sealed['files'].items():assert digest(PATCH/name)==h
    data,rows=dataset()
    assert rows==items(PATCH/'train.jsonl')and len(rows)==194 and all(r['usable']for r in rows)
    meta=read(PAIR/'result.json')
    assert list(meta['fonts'])==['solis','harbor']and meta['fonts']['harbor']==HARBOR==digest(BASE/'harbor/Latent.ttf')
    assert meta['fonts']['solis']==SOLISFONT and meta['seeds']==list(range(32))
    arr=np.load(PAIR/'native.npy',allow_pickle=False,mmap_mode='r')
    assert arr.shape==(2,19,32,128,192,3)and arr.dtype==np.uint8 and sha(arr)==meta['digest']==BATCH
    q=[];cases=[]
    prior=items(PATCH/'native.jsonl')
    for cat in ('cat','dog'):
        index=meta['labels'].index(cat)
        for j in range(32):
            row=meta['hashes'][index][j];im=arr[1,index,j];old=prior[len(q)]
            assert row['seed']==j==old['seed']and cat==old['category']
            assert sha(im)==row['rgb'][1]and row['rgb'][0]==old['rgb']and row['text']==old['input']
            assert row['rgb'][0]!=row['rgb'][1]
            x=np.rint(im.reshape(64,2,96,2,3).mean((1,3))).astype('u1')
            cases.append(dict(query=len(q),category=cat,seed=j,prompt=meta['prompts'][index],input=row['text'],rgb=sha(im),reduced=sha(x)))
            q.append(x)
    return data,rows,np.stack(q),cases

def main():
    start=time.monotonic()
    data,rows,query,cases=inputs()
    root=HEREOUT
    if root.exists()and any(root.iterdir()):raise FileExistsError(root)
    root.mkdir(parents=True,exist_ok=True)
    for k in CRED:
        assert digest(PAIR/k)==digest(BASE/'harbor'/k)
        shutil.copyfile(PAIR/k,root/k)
    exact=Exact(data,rows)
    hits=[dict(**r,match=exact.test(x))for x,r in zip(query,cases)]
    del exact
    save(root/'exact.jsonl',hits)
    result=dict(model=HARBOR,array=BATCH,calibrationManifest=CONTROL,queries=len(cases),train=len(rows),
                exact=sum(r['match']['hit']for r in hits),anchors=sum(r['match']['offsets']>0 for r in hits),probes={})
    print('Harbor exact',result['exact'],'anchor hits',result['anchors'],flush=True)
    for name,cls,cfg,baseline in PROBES:
        locked=read(PATCH/cfg);cut=locked['threshold'];review=locked['review']
        prior=items(PATCH/baseline)
        obj=cls(data,rows)
        matches=[]
        for im,r in zip(query,cases):
            found=obj.search(im)
            m=found['rich']
            matches.append(dict(r,**found,flag=bool(m and m['score']>=cut),review=bool(m and m['score']>=review)))
        del obj;gc.collect()
        path=root/(name+'.jsonl');save(path,matches)
        summaries={}
        for cat in ['all','cat','dog']:
            here=[r for r in matches if cat=='all'or r['category']==cat]
            z=summaries[cat]=groupstat(here,cut,review)
            z['reviews']=[r['query']for r in here if r['review']]
            z['leading']=sorted([r['query']for r in here if r['rich']],key=lambda j:-matches[j]['rich']['score'])[:3]
            delta=[r['rich']['score']-prior[r['query']]['rich']['score']for r in here if r['rich']and prior[r['query']]['rich']]
            z['pairedScoreDifference']=stats(delta)
        result['probes'][name]=dict(threshold=cut,review=review,calibration=digest(PATCH/cfg),records=digest(path),sets=summaries)
        z=summaries['all']
        print(name,'scored',z['scored'],'scores',z['rich'],'flags',z['richFlags'],'review',z['reviews'],'top',z['leading'],flush=True)
    result['seconds']=time.monotonic()-start
    put(root/'summary.json',result)
if __name__=='__main__':main()
