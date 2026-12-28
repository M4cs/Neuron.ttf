"""Validate archive identities, invariances, controlled routes and browser reports."""
from measure import *
def checks(folder):
    m=get(folder/'run.json')
    summary=get(folder/'metrics.json')
    assert m['panel']==digest((HERE/'panel.json').read_bytes())
    assert summary['source']==digest((folder/'run.json').read_bytes())
    for key in NAMES:
        x,info=loadrun(folder,key)
        assert all(np.array_equal(x['pixels'][0],x[k][0]) for k in ('noise0','layout0','actorOnly','worldOnly'))
        # A bijection of pigment IDs never alters edges.
        assert np.array_equal(edges(x['pixels']),edges(15-x['pixels']))
        fg,bg=info['controls'][0]['actorRow'],info['controls'][0]['worldRow']
        for i,r in enumerate(info['controls']):
            if r['actorRow']==fg:assert np.array_equal(x['noise0'][i],x['worldOnly'][i])
            if r['worldRow']==bg:assert np.array_equal(x['noise0'][i],x['actorOnly'][i])
        with np.load(folder/(key+'-pairs.npz')) as f:
            assert np.array_equal(f['pair'],PAIRS)
            for t in THRESHOLDS:
                expected=summary['summary'][key]['nearDuplicates'][f'{t:.2f}']
                flags=(f['actorIoU']>=t)&(f['actorEdgeF1']>=t)
                assert expected['pairs']==count(flags)
                keep=set(expected['exampleSeeds'])
                assert all(not alike or i not in keep or j not in keep for (i,j),alike in zip(PAIRS,flags))
    for engine in ('chrome','firefox'):
        d=folder/'proof'
        if not (d/(engine+'.json')).exists():continue
        qa=get(d/(engine+'.json'))
        assert qa['panel']==m['panel'] and qa['rawTTF']==m['sourceHashes']['ttf']
        assert qa['source']==digest((d/'index.html').read_bytes())
        assert not qa['different']
        seen=set()
        for case in NAMES:
            rows=[r for r in qa['samples'] if r['case']==case]
            if not rows:continue
            data,_=loadrun(folder,case)
            assert [r['seed'] for r in rows]==SEEDS
            for r in rows:
                item=(case,r['seed']);assert item not in seen;seen.add(item)
                target=data['palette'][data['pixels'][r['seed']]]
                target=np.repeat(np.repeat(target,2,0),2,1)
                assert r['support']==digest(target.tobytes())
        assert len(seen)==qa['frames']
        print(folder.name,engine,qa['frames'],'exact frame hashes')
    print(folder.name,'archive and controls verified')
if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('run',nargs='+',type=name)
    for x in arg.parse_args().run:checks(HERE/x)
