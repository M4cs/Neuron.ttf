"""Train-only contrast diagnostics on original foreground placements. No model optimization."""
from clearance import *
from varworld.atmosphere import grade,POLICIES
from varworld import PALETTE
LUMA=np.asarray(PALETTE)@np.array([.2126,.7152,.0722])
Qdiff=np.abs(LUMA[:,None]-LUMA[None,:])
def coordinates(keep):
    inner=[];outer=[]
    for ax in (0,1):
        a,b=np.nonzero(np.diff(keep,axis=ax))
        shift=192 if ax==0 else 1
        tags=a*192+b
        inner.append(tags+(~keep[a,b])*shift);outer.append(tags+keep[a,b]*shift)
    return np.concatenate(inner),np.concatenate(outer)
def sample(row):
    q=row['id']
    return render(row,732+q,DESIGNS[row['setting']]['train'][q%5])
def metrics(v):
    x=np.asarray(v)
    return dict(count=len(x),separation=x[:,0].mean().item(),avgLumaStep=x[:,1].mean().item(),visible24=x[:,2].mean().item(),
                visible40=x[:,3].mean().item(),edited=x[:,4].mean().item(),lostEdges=x[:,5].mean().item(),p05=float(np.percentile(x[:,0],5)))
def run():
    over=HERE.parent/'latent/detail/overparts/train.jsonl'
    scene=HERE.parent/'scenestudy/out2x'
    rows=[json.loads(x) for x in over.read_bytes().splitlines()]
    cfg=json.loads((HERE/'clearance.json').read_bytes())
    assert cfg['inputs']['overland']==digest(over)
    raw=np.memmap(scene/'scenes.u8',mode='r',dtype='uint8').reshape(-1,128,192)
    masks=np.memmap(scene/'masks.u8',mode='r',dtype='uint8').reshape(-1,128,192)
    records=defaultdict(lambda:defaultdict(list))
    hist=defaultdict(lambda:np.zeros((16,16),dtype='int64'))
    ids={int(p['id']) for p in cfg['labels']}
    for row in rows:
        assert row['split']=='train'
        i=row['id'];m=masks[i];x=raw[i]
        if row['facing']=='right':m=m[:,::-1];x=x[:,::-1]
        keep=(m==1)|(m==2)
        fg,bg=coordinates(keep)
        inside=x.ravel()[fg]
        baseline=sample(row)
        vertical=np.diff(baseline,axis=0)!=0
        horiz=np.diff(baseline,axis=1)!=0
        edges=int(vertical.sum()+horiz.sum())
        tags=['all',row['action'],row['setting'],row['light']]
        for key in ('reference',*POLICIES):
            frame=x if key=='reference' else grade(baseline,row,key)
            outside=frame.ravel()[bg]
            diff=Qdiff[inside,outside]
            hist[key]+=np.bincount((inside*16+outside),minlength=256).reshape(16,16)
            if key in ('reference','original'):lost=0
            else:lost=int(((np.diff(frame,axis=0)==0)&vertical).sum()+((np.diff(frame,axis=1)==0)&horiz).sum())/edges
            scores=[np.mean(inside!=outside),diff.mean(),np.mean(diff>=24),np.mean(diff>=40),np.mean(frame!=baseline) if key!='reference' else 0,lost]
            for tag in tags:records[tag][key].append(scores)
    result={str(t):{k:metrics(v) for k,v in pairs.items()} for t,pairs in records.items()}
    for k,v in result['all'].items():
        print(k,{f:round(v[f],4) for f in v},flush=True)
    for tag,k in [('all','all'),('city','city'),('riding','riding')]:
        assert abs(result[tag]['original']['separation']-cfg['contrast'][k]['new'])<1.e-12
        assert abs(result[tag]['reference']['separation']-cfg['contrast'][k]['original'])<1.e-12
    record=dict(summary=result,equalByInk={k:np.diag(h).tolist() for k,h in hist.items()},monochrome=[float(x) for x in LUMA])
    (HERE/'contrast.json').write_bytes((json.dumps(record,sort_keys=True,indent=2)+'\n').encode())
    lookup={r['id']:r for r in rows}
    cases=[]
    for q in [2,0,3,8]:
        item=cfg['labels'][q]
        i=item['id']
        row=dict(lookup[i],setting=item['setting'])
        before=render(row,item['seed'],item['design'])
        src=raw[i];mask=masks[i]
        assert row['facing']=='left'
        for key in ('original','lift','distance','full'):
            pix=np.where((mask==1)|(mask==2),src,grade(before,row,key))
            cases.append((key+' / '+item['design'],pix))
    panel(cases,'contrast')
if __name__=='__main__':run()
