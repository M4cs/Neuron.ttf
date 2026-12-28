"""Independent integer route replay and evidence seal for the TRAIN calibration test only."""
from ctxbase import *
from projection import layers
HERE=Path(__file__).resolve().parent
def check():
    z,code,pal,fit,y=train()
    meta=read(CTX/'route4.json')
    assert filehash(CTX/'route4.npz')==meta['model']
    original=dict(np.load(CTX/'route4.npz'))
    c=np.stack([original['c'+str(i)]//256 for i in range(4)]).astype('u1')
    n=np.stack([original['n'+str(i)]for i in range(4)]).astype('u1')
    pair=np.stack([original['lut%d_4'%i].reshape(256,256)for i in range(4)])
    table=original['table'];route=original['route'];base=original['fallback']
    assert pair.max()<4 and table.max()<255 and route.max()<K
    assert table.shape==(K,16) and layers(table)==meta['stages'][-1]['layers']<=65535
    # The only input to the numerical decoder is a 64x96 token map.
    def replay(ids):
        v=np.pad(ids,1,mode='edge')
        neighbors=(v[1:-1,:-2],v[1:-1,2:],v[:-2,1:-1],v[2:,1:-1])
        addr=np.zeros(ids.shape,'u1')
        for i,neighbor in enumerate(neighbors):
            addr=addr*4+pair[i,c[i,ids],n[i,neighbor]]
        return route[ids,addr]
    # Verify sparse readback of the 3,145,728 possible output routes.
    key=np.flatnonzero((route!=base[:,None]).reshape(-1)).astype('<u4')
    sparse=dict(centers=c,neighbors=n,pair=pair,table=table,base=base,address=key,replace=route.ravel()[key])
    np.savez_compressed(CTX/'routed.npz',**sparse)
    full=np.repeat(base,256)
    full[key]=sparse['replace']
    assert np.array_equal(full.reshape(route.shape),route)
    control=np.load(CTX/'centers.npy')
    records=[]
    for k in np.flatnonzero(~fit):
        ids=z[k];out=replay(ids)
        target=y[k]
        row=dict(order=int(k),tokens=sha(ids),output=sha(out),changed=int((table[out]!=control[ids]).sum()))
        for name,pred in [('route',table[out]),('single',control[ids])]:
            delta=pal[pred].reshape(target.shape).astype('i4')-target
            row[name]=int(np.square(delta).sum(dtype='i8'))
        records.append(row)
    denom=len(records)*H*W*48
    mse=sum(r['route']for r in records)/denom
    baseline=sum(r['single']for r in records)/denom
    assert abs(mse-meta['stages'][-1]['mse'])<1e-7 and len(records)==521
    assert abs(baseline-read(CTX/'controls.json')['mse']['tile']['full'])<1e-7
    summary=dict(sites=denom//48,mse=mse,control=baseline,better=sum(r['route']<r['single']for r in records),
            changedFraction=sum(r['changed']for r in records)/(denom/3),layerCount=layers(table),
            denseRoute=route.nbytes,sparseRoutes=len(key),sparseRawBytes=sum(v.nbytes for v in sparse.values()),
            compactNPZ=(CTX/'routed.npz').stat().st_size,
            method='Left, right, above, below order. Nearest-token replication at the outer border. Four relative neighbor labels in radix four.',
            usage='TRAIN calibration only. Standalone integer tables for research. No font compilation or deployment.')
    put(CTX/'replay.json',dict(summary=summary,rows=records))
    print(summary,flush=True)
def student():
    z,code,pal,fit,y=train()
    meta=read(CTX/'student.json')
    assert filehash(CTX/'student.npz')==meta['sha']
    f=dict(np.load(CTX/'student.npz'))
    assert all(v.dtype.kind=='u' for v in f.values())
    assert f['table'].shape==(K,4) and f['route'].shape==(4*K*16,)
    count=0;sse=0
    for k in np.flatnonzero(~fit):
        ids=z[k]
        pad=np.pad(ids,1,mode='edge')
        h=(pad[1:-1,:-2],pad[1:-1,2:])
        v=(pad[:-2,1:-1],pad[2:,1:-1])
        pred=np.zeros((H,W,4,4,3),'u1')
        for r in range(2):
            for c in range(2):
                q=r*2+c
                idx=ids.astype('i4')+q*K
                for d,n in [(1+c,h[c]),(3+r,v[r])]:
                    key='%d_%d'%(q,d)
                    edge=f['pair'+key][f['c'+key][ids],f['n'+key][n]]
                    idx=idx*4+edge
                colors=pal[f['table'][f['route'][idx]]]
                pred[:,:,r*2:r*2+2,c*2:c*2+2]=colors.reshape(H,W,2,2,3)
        e=np.square(pred.reshape(H,W,48).astype('i4')-y[k])
        sse+=int(e.sum(dtype='i8'));count+=e.size
    assert count==521*H*W*48 and abs(sse/count-meta['output'])<1e-7
    print('Independent quadrant replay',count//48,sse/count)
def seal():
    names=(HERE/'include-context.txt').read_text('utf8').splitlines()
    assert set(p.name for p in HERE.glob('ctx*.py'))<=set(names)
    files='''cache.json centers.npy controls.json edge-fit.json edge-scores.json edge.npz linear.json linear.npz linear255.json
            qdict.json qdict.npz qf.npz quad-scores.json quadrants.npz route4-train.npz route4.json route4.npz signal-vq.json
            signal.json signal.pt student.json student.npz student.pt train.npy replay.json routed.npz'''.split()
    stamp=dict(sources={name:filehash(HERE/name)for name in names},
            files={name:filehash(CTX/name)for name in files},split='TRAIN fit and TRAIN calibration only',
            base=read(OUT/'locked.json')['projection'])
    path=CTX/'manifest.json'
    if path.exists():assert stamp==read(path),'Evidence changed'
    else:put(path,stamp)
    print(len(names),'sources',len(files),'artifacts',filehash(path))
if __name__=='__main__':
    check()
    student()
    if '--replay-only'not in sys.argv:seal()
