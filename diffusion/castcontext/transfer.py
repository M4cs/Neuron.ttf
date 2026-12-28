"""Confirm fixed review25-edge9 on different colors, settings and tape draws for every paired action family."""
from inputs import np,ROOT,OUT,LAT,EVAL,load,save,sha,check
from grammar import Parse
METHOD='review25-edge9'
def records():
    meta=load(EVAL/'protocol.json')
    g=load(LAT/'cast/grammar.json')
    parser=Parse(g)
    cases=[]
    for panel in (1,2):
        for c in meta['cases']:
            alts=[i for i,a in enumerate(g['subjects']) if a['actor']==c['actor'] and a['action']==c['action']
                  and a['color'] and a['color']!=c['color']]
            subject=alts[panel-1]
            world=(c['world']+[5,11][panel-1])%16
            a=g['subjects'][subject]
            w=g['settings'][world]
            world+=16*c['action_id']
            text=a['phrase']+' '+w['phrase']
            assert parser(text)==(subject,world),(text,subject,world,parser(text))
            cases.append(dict(case=len(cases),basis=c['id'],split='held' if c['heldAction'] else 'seen',prompt=text,
                subject=subject,world=world,actor=a['actor'],action=a['action'],color=a['color'],pose=c['pose'],
                request_color=a['color'],firstSeed=32*panel,lastSeed=32*panel+31))
    assert len({r['prompt'] for r in cases})==24
    assert not {r['prompt'] for r in cases}&{c['prompt'] for c in meta['cases']}
    frozen=load(ROOT/'exports.json')[METHOD]
    spec=dict(method=METHOD,base='cast',transition=frozen['transition'],review=frozen['review'],
        threshold=frozen['threshold'],endpoints=['gridExcess','sameInkContinuity','strict','singleton8',
         'actor_action_pose','contact_majority','explicit_color','fault_clean'],protocol=sha(EVAL/'protocol.json'),cases=cases)
    path=ROOT/'transfer-panel.json'
    if path.exists():assert load(path)==spec
    else:save(path,spec)
    return [dict(r,seed=seed,facing='right' if seed%16>=10 else 'left') for r in cases for seed in range(r['firstSeed'],r['lastSeed']+1)]
if __name__=='__main__':print(len(records()),sha(ROOT/'transfer-panel.json'))
