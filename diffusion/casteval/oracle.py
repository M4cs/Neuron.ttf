"""Check the grading rule directly on visible source labels, plus diagnose
generalization to entirely unseen designs. These results are calibration."""
from score import *
from predict import position_stats

def verify(s):
    tr,fit=select(); ids=np.array([r['id'] for r in tr if r['split']!='train'])
    source=inputs(s,'masks')
    outcome=[]
    for j in range(0,len(ids),128):
        subset=ids[j:j+128]
        p=np.array([anchors(tr[i]) for i in subset],int)
        seg=source[subset]
        seg[seg==3]=0
        c,g=position_stats(seg,p,s)
        seen=measured_geometry(dict(kp=p,coverage=c,gaps=g,confidence=np.zeros((len(p),9)),singleton=np.zeros(len(p))),
            {k:np.array([tr[i][k] for i in subset]) for k in ('action','facing')})
        outcome.extend(seen['contact'].tolist())
    passed=np.array(outcome)
    records=[]
    for action in META['actions']:
        ix=np.array([tr[i]['action']==action for i in ids])
        records.append(dict(action=action,n=int(ix.sum()),pass_count=int(passed[ix].sum()),failures=ids[ix&~passed][:12].tolist()))
    print('Authored oracle',s,len(ids),int(passed.sum()),[r for r in records if r['failures']])
    return records

def diagnosis(s):
    tr,_=select()
    probs=[];held={}
    for seed in META['probe_seeds']:
        with np.load(ROOT/f'reference-{s}-{seed}.npz') as a:
            ids=a['ids'];probs.append(a['prob'][:,:14])
        vocab=read(ROOT/f'run-{s}-{seed}.json')['vocab']
    q=np.mean(probs,axis=0)
    actors=np.array(vocab['actor'])[q[:,:6].argmax(1)]
    colors=np.array(vocab['color'])[q[:,6:14].argmax(1)]
    for actor,profile in PLAN['actors'].items():
        name=profile['test'][0]
        mask=np.array([tr[i]['design']==name for i in ids])
        held[name]=dict(actor=actor,n=int(mask.sum()),actor_accuracy=float((actors[mask]==actor).mean()),
          color_accuracy=float((colors[mask]==[tr[i]['color'] for i in ids[mask]]).mean()),
          classified_as=dict(Counter(actors[mask].tolist())))
    return held
if __name__=='__main__':
    out={s:dict(geometry=verify(s)) for s in (1,2)}
    if '--labels-only' not in sys.argv:
        for s in out:out[s]['unseen_designs']=diagnosis(s)
        store(ROOT/'oracle.json',out)
