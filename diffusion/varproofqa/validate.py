"""Check input hashes, measured controls, evidence consistency and coverage."""
from fixtures import *
def verify():
    stats=get(ROOT/'stats.json');profiles=get(ROOT/'branching.json')
    matched=0
    for name in FONTS:
        manifest=get(ROOT/(name+'.json'))
        for fn,expected in manifest['files'].items():assert digest(OUT/name/fn)==expected,(name,fn)
        assert digest(OUT/(name+'-source/plan.json'))==manifest['plan']
        assert manifest['frames']==1728 and manifest['mismatchedPixels']==0
        lines=manifest['evidence']
        assert len(lines)==len(PROMPTS)
        for j,p in enumerate(PROMPTS):
            row=lines[j];cases=row['samples']
            assert row['prompt']==p and row['frames']==288 and len(cases)==32
            assert cases[0]==cases[16]
            assert len(set(x['input'] for x in cases))==31
            assert [c['selector'] for c in cases]==[*range(16),*([0]*16)]
            a=stats[name]['prompts'][j];b=profiles[name]['perPrompt'][j]
            assert a['prompt']==b['prompt']==p
            for v in a['variance'].values():
                assert abs(v['header']+v['tape']+v['interaction']-100)<.00001
            for k,l in [('fixed','noNeighbor'),('natural','naturalNoNeighbor')]:
                assert abs(a['paired'][l]['latent']-100*b[k]['sameRollChanged'])<1.e-6
            assert a['classification']['accuracy']==100.
            matched+=row['frames']
    whitelist=(ROOT/'include.txt').read_text(encoding='utf-8-sig').splitlines()
    assert len(set(whitelist))==len(whitelist)
    assert all(Path(s).name==s and (ROOT/s).is_file() for s in whitelist)
    print('Validated',matched,'frame records and',len(whitelist),'inclusion files.')
if __name__=='__main__':verify()

