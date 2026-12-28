"""Paired summaries after source replay, calibration and both font snapshots."""
from data import *
from predict import position_stats
from score import measured_geometry
from collections import Counter
import csv,re,sys

NAMES=['replay','replayed','cast-first','cast']
METRICS=['actor','color','action','pose','design','paint','contact_majority','contact_all']
def source_files(s,name):
    if name in NAMES[:2]:
        p=ROOT/f'{name}-{s}.u8'
        assert digest(p)==read(ROOT/'replay-summary.json')['scales'][str(s)][name]
        return p,ROOT/f'{name}-scores-{s}.csv'
    p=ROOT/name/f'shaped-{s}.u8'
    assert digest(p)==read(p.parent/'shaped.json')['scales'][str(s)]['sha256']
    return p,p.parent/f'scores-{s}.csv'
def check_metadata():
    raw,codec=[rows(ROOT/f/'shaped.jsonl') for f in NAMES[2:]]
    matched=rows(ROOT/'replay.jsonl')
    for model in NAMES[2:]:
        assert read(ROOT/model/'shaped.json')['plan']==read(ROOT/'replay-summary.json')['plan']
    assert len(raw)==len(codec)==len(matched)==384
    for i,(x,y,z) in enumerate(zip(raw,codec,matched)):
        assert all(x[k]==y[k] for k in x if k not in ['trace_sha256','visible_1','visible_2'])
        z=attributes(z)
        assert all(z[k]==x[k] for k in CATS+['case','facing','setting','light'])
        assert x['seed']==z['tape']==i%32
    return matched
def check_contact(s,matched):
    # The masks here belong to the replay sources, never to free generation.
    target=ROOT/f'roles-{s}.u8'
    assert digest(target)==read(ROOT/'replay-summary.json')['scales'][str(s)]['roles']
    seg=np.fromfile(target,dtype='u1').reshape(-1,64*s,96*s)
    seg[seg==3]=0
    kp=np.array([anchors(q) for q in matched])
    cov,gaps=position_stats(seg,kp,s)
    measurement=measured_geometry(dict(kp=kp,coverage=cov,gaps=gaps,confidence=np.zeros((len(seg),9)),singleton=np.zeros(len(seg))),
        {key:np.array([r[key] for r in matched]) for key in ('action','facing')})
    assert measurement['contact'].all()
    return int(measurement['contact'].sum())
def features(s,x,matched):
    # Fixed margins, 25x25 area around authored eyes and 9x9 areas around
    # authored grips. Same windows applied to every image version. Measure
    # density only. Corresponding pixels need not be the same across images.
    y,xs=np.indices((64*s,96*s))
    y=y//s;xs=xs//s
    margins=(y<8)|(xs<16)|(xs>=80)
    a=np.array([anchors(q)[:4] for q in matched])
    def box(anchor,r):
        cx,cy=a[:,anchor,:,None,None].transpose(1,0,2,3)
        return (np.abs(xs-cx)<=r)&(np.abs(y-cy)<=r)
    result={}
    centers=x[:,1:-1,1:-1]
    isolated=np.ones_like(centers,dtype='bool')
    for i in range(3):
        for j in range(3):
            if (i,j)!=(1,1):isolated &= x[:,i:i+centers.shape[1],j:j+centers.shape[2]]!=centers
    blocked=x.reshape(len(x),32,2*s,48,2*s)
    varied=blocked.min((2,4))!=blocked.max((2,4))
    windows=dict(outer=np.broadcast_to(margins,x.shape),face=box(0,12),grip=box(2,4)|box(3,4))
    for name,m in windows.items():
        r=result[name]={}
        acc=0;total=0
        for first,last in [(np.s_[:,:,:-1],np.s_[:,:,1:]),(np.s_[:,:-1,:],np.s_[:,1:,:])]:
            selected=m[first]&m[last]
            acc=acc+np.sum(selected&(x[first]!=x[last]),axis=(1,2))
            total=total+np.sum(selected,axis=(1,2))
        r['edge_density']=acc/total
        r['isolated']=np.sum(isolated&m[:,1:-1,1:-1],axis=(1,2))/m[:,1:-1,1:-1].sum((1,2))
        mask=m.reshape(len(x),32,2*s,48,2*s).all((2,4))
        r['mixed_tile']=np.sum(varied&mask,axis=(1,2))/mask.sum((1,2))
    return result
def report(s,matched):
    sets=dict(held=np.arange(192),seen=np.arange(192,384))
    sets.update({str(k):np.arange(32*k,32*(k+1)) for k in range(12)})
    out={group:dict(images=len(ix),versions={},change={}) for group,ix in sets.items()}
    scores={}
    for name in NAMES:
        path,table=source_files(s,name)
        x=np.memmap(path,dtype='u1',mode='r',shape=(384,64*s,96*s))
        summary=features(s,x,matched)
        with table.open(encoding='utf8') as f:r=list(csv.DictReader(f))
        assert all(int(k['case'])==i//32 and int(k['seed'])==i%32 for i,k in enumerate(r))
        for k,z in zip(r,matched):
            assert all(k[label]==attributes(z)[label] for label in CATS+['facing'])
        score={key:np.array([float(k[(key+'_match') if key in CATS else key] or 'nan') for k in r]) for key in METRICS}
        scores[name]=score
        gestures=read(ROOT/(name+'-gestures.json') if name in NAMES[:2] else ROOT/name/'shaped-gestures.json')[str(s)]
        for group,ix in sets.items():
            stats=out[group]['versions'][name]={}
            stats['hits']={key:int(np.nansum(v[ix])) for key,v in score.items() if np.isfinite(v[ix]).any()}
            stats['hit_total']={key:int(np.isfinite(v[ix]).sum()) for key,v in score.items() if np.isfinite(v[ix]).any()}
            stats['gesture']=gestures[group]
            stats['spatial']={field:{key:round(float(v[ix].mean()),7) for key,v in d.items()} for field,d in summary.items()}
            stats['errors']={k:dict(Counter(r[i][k]+' -> '+r[i][k+'_pred'] for i in ix if score[k][i]==0)) for k in CATS}
            stats['contact_misses_by_design']=dict(Counter(r[i]['design'] for i in ix if score['contact_majority'][i]==0))
    for group,ix in sets.items():
        for a,b in [('replay','replayed'),('replayed',NAMES[3]),(NAMES[2],NAMES[3])]:
            diff=out[group]['change'][a+' to '+b]={}
            for key in METRICS:
                lhs=scores[a][key][ix];rhs=scores[b][key][ix]
                assert np.array_equal(np.isnan(lhs),np.isnan(rhs))
                if np.all(np.isnan(lhs)):continue
                gain=(lhs==0)&(rhs==1);loss=(lhs==1)&(rhs==0)
                diff[key]=dict(gain=int(gain.sum()),loss=int(loss.sum()))
                if key=='contact_majority' and len(ix)==32:
                    diff[key].update(gain_seeds=np.flatnonzero(gain).tolist(),loss_seeds=np.flatnonzero(loss).tolist())
    print('Scale',s,'held, rows in',NAMES)
    for region in ('outer','face','grip'):
        for key in ('edge_density','isolated','mixed_tile'):
            print(region,key,[round(r['spatial'][region][key]*100,3) for r in out['held']['versions'].values()])
    for k in ['held','seen']:
        print(k,'majority contact',[(a,b['contact_majority']) for a,b in out[k]['change'].items()])
    return dict(groups=out,verified_source_contacts=check_contact(s,matched))
if __name__=='__main__':
    destination=ROOT/'contrast.json'
    if len(sys.argv)>1:
        candidate=sys.argv[1]
        assert re.fullmatch('(?:cast|wide)[-0-9a-z]*',candidate)
        assert candidate not in NAMES
        NAMES[2:]=['cast',candidate]
        destination=ROOT/(candidate+'-contrast.json')
    matched=check_metadata()
    store(destination,{s:report(s,matched) for s in [1,2]})
