"""Hash and verify only the named local pilot or later comparison group."""
from petscore import *

def verify(run,suite,tags):
    root,cal,data,rows=loadcal(run)
    inventory=(HERE/'include-pet.txt').read_text().splitlines()
    assert inventory==sorted(set(inventory))and all(Path(k).name==k for k in inventory)
    files={};code={k:digest(HERE/k)for k in inventory}
    audit=read(root/'audit.json')
    def add(path):files[path.relative_to(ROOT).as_posix()]=digest(path)
    pilot=PET/audit['dataset']
    for k in ['inputs.json','raw.npy',*CREDIT]:add(pilot/k)
    for d in [root]+[root/label(t)for t in tags]:
        for k in CREDIT:assert digest(pilot/k)==digest(d/k)
        assert digest(d/'sheet.rgb')==read(d/'sheet.json')['rgb']and (d/'inspection.png').stat().st_size>1024
        reflected=read(d/'reflected.json')
        assert reflected['primary']==digest(root/'calibration.json')and reflected['method']==digest(HERE/'petplus.py')
        assert reflected['records']==digest(d/'reflected.jsonl')
        if d==root:
            for k in ['audit.json','calibration.json','sources.jsonl','probes.jsonl','sheet.json','sheet.rgb','sheet-credits.jsonl',
                      'inspection.png','reflected.json','reflected.jsonl',*CREDIT]:add(d/k)
            continue
        for file in d.iterdir():
            if file.is_file():add(file)
        r=read(d/'summary.json')
        assert r['calibration']==digest(root/'calibration.json')and r['records']==digest(d/'neighbors.jsonl')
        arr=ROOT/r['source']
        add(arr);images=np.load(arr,mmap_mode='r')
        if 'inputs'in r:
            assert digest(arr.parent/'input.json')==r['inputs']
            add(arr.parent/'input.json')
        assert sha(images)==r['pixels']
        matches=items(d/'neighbors.jsonl');q=images.reshape(-1,64,96,3)
        reflected=items(d/'reflected.jsonl')
        assert len(q)==len(matches)==len(reflected)
        assert len(matches)==r['sets']['all']['all']['n']
        for j,m in enumerate(matches):
            assert sha(q[j])==m['hash']==reflected[j]['hash']
            assert m['exact']==(m['rgb']['rmse']==0)
            assert m['flag']==(m['registered']['score']>=r['threshold'])
            assert m['review']==(m['registered']['score']>=r['review'])
            candidate=m['rgb'];ref=data[candidate['slot']]
            if candidate['flip']:ref=ref[:,::-1]
            assert abs(np.sqrt(np.mean((ref.astype('f8')-q[j])**2))-candidate['rmse'])<1e-8
    series=root/(suite+'.json')
    if series.exists():
        meta=read(series)
        assert meta['metadata']=={k:digest(root/k/'summary.json')for k in tags}
        add(series)
    dst=root/(suite+'-manifest.json')
    result=dict(source=code,evidence=files)
    if dst.exists():assert read(dst)==result
    else:put(dst,result)
    print(len(code),'sources,',len(files),'private artifacts verified',digest(dst))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('run',type=label);p.add_argument('suite',type=label);p.add_argument('tags',type=label,nargs='+')
    a=p.parse_args();verify(a.run,a.suite,a.tags)
