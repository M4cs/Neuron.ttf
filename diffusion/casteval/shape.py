"""Public text only. Compare both real font renders to numerical output and
verify all latent states stay paired across output resolutions."""
from data import *
import sys,statistics,time
sys.path.insert(0,str(LAT))
import uharfbuzz as hb
from infer import Sampler
from grammar import Parse
META=read(ROOT/'protocol.json')
import os,re
MODEL=os.environ.get('CAST_MODEL','cast')
assert re.fullmatch('(?:cast|wide)[-0-9a-z]*',MODEL)
def location(s):return LAT/'detail'/(MODEL+('96' if s==1 else ''))
def preflight():
    grammar=read(LAT/'cast/grammar.json')
    assert digest(LAT/'cast/grammar.json')==META['model_grammar_sha256']
    checks=read(LAT/'cast/plan.json')['featured']
    rights=np.load(LAT/'cast/banks.npz')['right']
    parser=Parse(grammar); output=[]
    assert grammar['actions']==META['actions']
    for case in META['cases']:
        assert parser(case['prompt'])==(case['subject'],case['world'])
        for seed in range(32):
            slot=seed%16
            planned=checks[case['id']][slot]
            assert planned['actor']==case['actor'] and planned['action']==case['action']
            assert case['color'] is None or planned['color']==case['color']
            right=bool(rights[case['subject']*16+slot])
            assert right==(slot>=10)
            a=attributes(planned)
            # The corpus's latent annotations and images are inaccessible
            # to the shaper. Only the public caption and tape enter text().
            output.append(dict(case=case['id'],prompt=case['prompt'],actor=case['actor'],action=case['action'],
                 action_id=case['action_id'],pose=case['pose'],request_color=case['color'],
                 split='held' if case['heldAction'] else 'seen',world=case['world'],setting=case['setting'],light=case['light'],
                 design=a['design'],color=a['color'],paint=a['paint'],hipX=95-a['hipX'] if right else a['hipX'],
                 hipY=a['hipY'],reach=a['reach'],facing='right' if right else 'left',seed=seed,slot=slot))
    return output
def draw(s,targets):
    folder=location(s)
    model=Sampler(folder,folder,trace=False)
    assert (model.font.W,model.font.H)==(96*s,64*s)
    assert model.meta['palette'][:16]==read(SOURCE/'out/palette.json')
    output=ROOT/f'shaped-{s}.u8'
    codes=[];unique=set()
    pairing=[]
    start=time.perf_counter()
    with output.open('wb') as f:
        for j,r in enumerate(targets):
            text=model.text(r['prompt'],r['seed'])
            frame=model.font.shape(text,model.steps)
            assert frame.shape==(64*s,96*s) and frame.max()<16
            trace=hashlib.sha256()
            for z,reference in model.sample(text):
                trace.update(z.astype('<u2').tobytes())
            assert np.array_equal(frame,reference)
            line_hash=hashlib.sha256(text.encode()).hexdigest()
            fp=hashlib.sha256(frame.tobytes()).hexdigest()
            unique.add(fp);codes.append(z.astype('<u2'))
            pairing.append((line_hash,trace.hexdigest()))
            r['text_sha256']=line_hash;r['trace_sha256']=trace.hexdigest();r['visible_'+str(s)]=fp
            f.write(frame.tobytes())
            if j%64==63:print(s,j+1,round(time.perf_counter()-start,1),'seconds',flush=True)
    result=dict(shape=[len(targets),64*s,96*s],sha256=digest(output),font=digest(folder/'Latent.ttf'),
             reference_mismatches=0,steps=model.steps,distinct=len(unique),median_shaping_ms=statistics.median(model.font.times))
    return result,pairing,np.stack(codes)
def main():
    targets=preflight()
    if '--check-inputs' in sys.argv:
        print(len(targets),'pairs',targets[0]);return
    native,key,a=draw(1,targets)
    high,other,b=draw(2,targets)
    assert key==other and np.array_equal(a,b)
    path=ROOT/'shaped.jsonl'
    path.write_bytes((''.join(json.dumps(r,sort_keys=True)+'\n' for r in targets)).encode())
    result=dict(model=MODEL,scales={1:native,2:high},latent_shape=list(a.shape),latent_sha256=hashlib.sha256(a.tobytes()).hexdigest(),
        metadata=digest(path),grammar=digest(LAT/'cast/grammar.json'),plan=digest(LAT/'cast/plan.json'),
        pairs=len(key),paired_numerical_trajectories=True,harfbuzz=hb.version_string(),uharfbuzz=hb.__version__)
    store(ROOT/'shaped.json',result)
    print(result)
if __name__=='__main__':main()
