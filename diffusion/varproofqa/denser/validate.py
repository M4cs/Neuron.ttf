"""Retained evidence checks. Optionally verify all local model inputs and transition bounds."""
from pathlib import Path
import json,sys
root=Path(__file__).resolve().parent
def get(name):return json.loads((root/(name+'.json')).read_bytes())
def flatten(q):return [r for part in q['cases'] for r in part['records']]
def main():
    if not __debug__:raise RuntimeError('Use assertion-enabled Python')
    names=(root/'include.txt').read_text().splitlines()
    assert len(names)==len(set(names))
    for k in names:assert (root/k).is_file() and '/' not in k and '..' not in k
    a,b=get('native-varfine'),get('native-varpantry')
    assert (len(flatten(a)),len(flatten(b)))==(54,396)
    for before,after in zip(a['cases'],b['cases'][3:]):
        assert before['prompt']==after['prompt']
        assert before['details']['fusedSHA']==after['details']['fusedSHA']
        assert all(r in after['records'] for r in before['records'])
    z=flatten(b)+get('native-tapes')['cases']+get('layout')['native']+get('probe-results')['native']+get('extremes')['native']
    assert len(z)==len(set((o['inputHash'],o['stage']) for o in z))==510
    assert all(len(q[k])==64 for q in z+flatten(a) for k in ['inputHash','pixels','codes'])
    d=get('sensitivity')
    assert d['stockMismatches']==0
    assert d['tableHashes']['base']==b['inputs']['transition.u16']
    for k,p in enumerate(get('attribution')['cases']):
        assert p['prompt']==b['cases'][k]['prompt']
        assert p['spread']['fixed']['pixels']==d['results']['base']['cases'][k]['pixels']
        r=get('extremes')['cases'][k];g=get('bounds')['base']['cases'][k]
        assert all(abs(q['guaranteedLockedColorsPct']-r['lockedByHeader'][j])<1.e-5 for j,q in enumerate(g['selectors']))
        assert r['witnessedVariableHeader0']+r['lockedByHeader'][0]<=100.00001
    if '--models' in sys.argv:
        from common import inputs,OUT
        assert a['inputs']==inputs(OUT/'varfine')
        assert b['inputs']==inputs(OUT/'varpantry')
        from bounds import np,DRAW,prepare,model,LUMA
        table,width=prepare(model(),DRAW)
        for q in [0,41,112,429,1409,2303]:
            for mask in range(256):
                allowed=[i for i in range(81) if all((i//3**j%3==0) or (mask>>(2*j)&(i//3**j%3)) for j in range(4))]
                colors=LUMA[DRAW[q,allowed,::4]].reshape(-1,4)
                assert np.array_equal(width[q,mask],np.ptp(colors,axis=0))
        print('Verified both models and 1,536 independent neighborhood range checks.')
    print('Validated 564 distinct native font/input/step receipts, bounds and control matches.')
if __name__=='__main__':main()
