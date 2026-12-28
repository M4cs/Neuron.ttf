"""Run the exact panel in released Neuron.ttf binaries, validating full final state."""
from actual import *
import subprocess
WORKERS={'xl':1,'hd':2,'max':3}
TYPES={'colors':'<u2','states':'u1','conditioning':'<u2','owner':'u1'}
def worker(tier,part):
    m=Release(tier);r=load_ref(tier);dest=target(tier);dest.mkdir(parents=True,exist_ok=True)
    assert m.meta['conditions']==320 and m.meta['steps']==16
    data={k:[] for k in TYPES}
    records=[]
    start=time.perf_counter()
    for j,seed in enumerate(SEEDS):
        if j%WORKERS[tier]!=part:continue
        for i,q in enumerate(PROMPTS):
            trace,y,ms,side,h=verify(m,r,q['prompt'],seed)
            assert trace[0][0]*100+trace[0][1]==seed
            assign={'colors':y[:,2],'states':y[:,5]-m.meta['center'],'conditioning':y[:,4]-m.meta['cond'][0],'owner':side}
            row=dict(id=q['id'],prompt=q['prompt'],seed=seed,slot=i*len(SEEDS)+j,inputSha256=h,
                route=trace[0],cast=trace[1],final=trace[2],ms=round(ms,5),cells=m.n,matched=True)
            for k,z in assign.items():
                buf=z.astype(TYPES[k])
                assert np.array_equal(z,buf)
                data[k].append(buf)
                row[k]=digest(buf.tobytes())
            records.append(row)
        print(tier,part,'seed',seed,'verified',len(records),'elapsed',round(time.perf_counter()-start,1),flush=True)
        np.savez(dest/f'part-{part}.npz',**{k:np.stack(v) for k,v in data.items()})
        (dest/f'part-{part}.jsonl').write_bytes(b''.join(line(r) for r in records))
def collect(tier):
    dest=target(tier);release_path=release(tier)
    rr=[];a={k:[] for k in TYPES}
    meta=read(release_path/'Neuron.json')
    for part in range(WORKERS[tier]):
        batch=rows(dest/f'part-{part}.jsonl')
        rr.extend(batch)
        with np.load(dest/f'part-{part}.npz') as q:
            for k in TYPES:
                assert len(q[k])==len(batch);a[k].append(q[k])
    order=np.argsort([r['slot'] for r in rr]);rr=[rr[i] for i in order]
    assert [r['slot'] for r in rr]==list(range(640))
    results={}
    for k,dtype in TYPES.items():
        vals=np.concatenate(a[k])[order]
        assert all(digest(v.tobytes())==r[k] for v,r in zip(vals,rr))
        path=dest/(k+'.'+('u8' if dtype=='u1' else 'u16'))
        vals.tofile(path);results[k]=dict(file=path.name,dtype=dtype,sha256=sha(path))
    labels=dest/'captures.jsonl'
    labels.write_bytes(b''.join(line(r) for r in rr))
    shape=[len(rr),meta['h'],meta['w']]
    manifest=dict(shape=shape,tier=meta['model'],ttf=sha(release_path/'Neuron.ttf'),suite=sha(SUITE),labels=sha(labels),
        source=compare_files(release_path,['Neuron.json','Parser.ttf','Parser.json','noise.txt','vocab.json','learned.bin','matrix.i8','bias.i16','reverse.u8']),
        arrays=results,reference=compare_files(DIFF/'engine',['reference.py','fit_reference.py']),
        checked=len(rr),exact=True,seed_order=SEEDS,hb=hb.version_string(),traced_gsub=[1063,1064,1065],
        cells=int(np.prod(shape)),activation_fields=8,all_placements=True)
    save(dest/'capture.json',manifest)
    print('verified',tier,manifest['checked'],manifest['cells'],flush=True)
if __name__=='__main__':
    if sys.argv[1:2]==['worker']:worker(sys.argv[2],int(sys.argv[3]))
    elif sys.argv[1:2]==['collect']:
        for k in sys.argv[2:] or TIER:collect(k)
    else:
        procs=[];base=ROOT/'out';base.mkdir(exist_ok=True)
        for tier in ('max','hd','xl'):
            for i in range(WORKERS[tier]):
                path=base/f'job-{tier}-{i}.log'
                with path.open('wb') as f:
                    p=subprocess.Popen([sys.executable,'-B',str(ROOT/'capture.py'),'worker',tier,str(i)],stdout=f,stderr=f,
                       creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                procs.append((p,path))
        failed=[]
        for p,path in procs:
            status=p.wait()
            if status:failed.append((path.name,status,path.read_text()[-1200:]))
        assert not failed,failed
        for k in TIER:collect(k)
