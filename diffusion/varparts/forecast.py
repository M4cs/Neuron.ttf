"""Predict controls absent from the training cohort, with no test-data access."""
from parts import *
from dataclasses import asdict
import hashlib,time
OUT=ROOT/'predictions'
def hash_file(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1<<20),b''):h.update(block)
    return h.hexdigest()

def controls(bank):
    for actor in bank.actors:
        for action in bank.actions:
            if (actor,action) in bank.pairs:continue
            canvases=list(dict.fromkeys(r.canvas for r in bank.q if r.action==action))
            for design in bank.designs:
                if bank.downer[design]!=actor:continue
                for gesture in range(7):
                    for color in bank.colors[actor]:
                        for canvas in canvases:
                            yield Query(actor,design,action,color,gesture,canvas)
def run():
    if (OUT/'lock.json').exists():raise FileExistsError('Already sealed. Run evaluate.py to verify the saved forecasts.')
    model=Model()
    examples=list(controls(model.b))
    OUT.mkdir(exist_ok=True)
    outputs={}
    for key,dtype in [('pred','u1'),('fixed','u1'),('confidence','f4')]:
        outputs[key]=np.lib.format.open_memmap(OUT/(key+'.npy'),mode='w+',dtype=dtype,shape=(len(examples),H,W))
    start=time.perf_counter()
    for i,q in enumerate(examples):
        assert (q.actor,q.action) not in model.b.pairs
        p,prior,_=model.probabilities(q,True)
        assert p.shape==(H,W,17) and np.isfinite(p).all() and np.max(abs(p.sum(axis=2)-1))<1e-5
        outputs['pred'][i]=p.argmax(axis=2)
        outputs['fixed'][i]=prior
        outputs['confidence'][i]=p.max(axis=2)
    for ar in outputs.values():ar.flush()
    ms=1000*(time.perf_counter()-start)/len(examples)
    (OUT/'inputs.json').write_text(json.dumps([asdict(q) for q in examples],indent=2)+'\n',encoding='utf8')
    hashes={path:hash_file(ROOT/path) for path in [
        'parts.py','forecast.py','extract.py','selector.npz','trainonly/train.json','trainonly/idx.npy','trainonly/parts.npy',
        'predictions/inputs.json','predictions/pred.npy','predictions/fixed.npy','predictions/confidence.npy']}
    meta=dict(sourceIdx=model.b.sha,examples=len(examples),folds=len(model.b.pairs),selector=len(model.tree['feature']),
              meanMs=ms,coverageThresholds=[.5,.8,.9,.95,.975,.99,1.0],hashes=hashes)
    (OUT/'lock.json').write_text(json.dumps(meta,indent=2)+'\n',encoding='utf8')
    print('Predictions sealed',len(examples),'ms/frame',round(ms,3),hashes['predictions/pred.npy'])
if __name__=='__main__':run()
