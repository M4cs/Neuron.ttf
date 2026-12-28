"""Paired error and new-edge audit on the untouched held-out sources.

Evaluates compression of the SAME low-resolution codes. Metrics on prompt-only
generations are separate. Each image contributes its own vector of counts.
"""
import argparse
from detail import *
from collections import defaultdict

def ratio(a,b):
    return float(a)/float(b) if b else 0.

def counts(t,p,masks,rgb,base):
    # Count each horizontal and vertical edge once. Odd / even alignment
    # separates detail within doubled pixels from conventional boundaries.
    counts=defaultdict(lambda:np.zeros(len(t),np.int64))
    def add(k,x): counts[k]+=x.sum(axis=(1,2),dtype=np.int64)
    match=t==p
    add('match',match)
    add('channel',rgb[t,p])
    add('newCorrect',match&(t!=base))
    add('newWrong',(~match)&(t==base))
    add('altered',p!=base)
    for i,name in enumerate(('sky','actor','gear','foreground')):
        v=masks==i
        add(name,v)
        add(name+'Match',v&match)
    for a,b in [(t,p),(t.transpose(0,2,1),p.transpose(0,2,1))]:
        u=a[:,:,:-1]!=a[:,:,1:];v=b[:,:,:-1]!=b[:,:,1:]
        w=(a[:,:,:-1]==b[:,:,:-1])&(a[:,:,1:]==b[:,:,1:])
        for key,sl in [('edge',slice(None)),('detail',slice(0,None,2)),('seam',slice(3,None,4))]:
            x=u[:,:,sl];y=v[:,:,sl]
            add(key+'Target',x);add(key+'Output',y);add(key+'TP',x&y)
            add(key+'ColorTP',x&w[:,:,sl])
    def isolated(x):
        mid=x[:,1:-1,1:-1]
        return (mid!=x[:,:-2,1:-1])&(mid!=x[:,2:,1:-1])&(mid!=x[:,1:-1,2:])&(mid!=x[:,1:-1,:-2])
    add('isolatedError',isolated(p)&(~isolated(t))&(~match[:,1:-1,1:-1]))
    return counts

def summarize(data,idx):
    d={k:int(v[idx].sum()) for k,v in data.items()}
    n=len(idx);pixels=n*128*192
    positive=data['newCorrect'][idx]-data['newWrong'][idx]
    result=dict(images=n, pixels=pixels, agreement=d['match']/pixels,
        rgbMAE=d['channel']/(3*pixels),newCorrect=d['newCorrect'],newWrong=d['newWrong'],
        pixelsChanged=d['altered'],meanNetPixels=float(positive.mean()),
        better=int((positive>0).sum()),worse=int((positive<0).sum()),ties=int((positive==0).sum()),
        isolatedErrorsPerImage=d['isolatedError']/n)
    for key in ('sky','actor','gear','foreground'):
        result[key+'Agreement']=ratio(d[key+'Match'],d[key])
    for key in ('edge','detail','seam'):
        a,b,c,e=[d[key+k] for k in ['Target','Output','TP','ColorTP']]
        result[key]=dict(target=a,output=b,matched=c,colors=e,precision=ratio(c,b),recall=ratio(c,a),
            F1=ratio(2*c,a+b),colorRecall=ratio(e,a),colorF1=ratio(2*e,a+b))
    return result

def audit(names):
    ledger,s,z,t=data()
    test=np.flatnonzero(s!='train')
    masks=np.memmap(HR/'masks.u8',mode='r',dtype='u1',shape=t.shape)
    pal=np.array(get(BANK/'codec.json')['palette'],np.int32)
    rgb=np.abs(pal[:,None]-pal[None]).sum(-1).astype('uint16')
    groups={'heldOut':np.arange(len(test))}
    for name in np.unique(s[test]):
        groups[name]=np.flatnonzero(s[test]==name)
    families=np.array([ledger[i]['family'] for i in test])
    for family in np.unique(families):
        groups[family]=np.flatnonzero(families==family)
    for name in names:
        start=time.perf_counter()
        folder=OUT/name
        book=np.fromfile(folder/'decoder.u8',dtype='u1').reshape(-1,P)
        meta=get(folder/'codec.json')
        assert digest(folder/'decoder.u8')==meta['projection']
        results=defaultdict(list)
        encoded=z
        if 'codesDigest' in meta:
            assert digest(folder/'codes.u16')==meta['codesDigest']
            encoded=np.memmap(folder/'codes.u16',mode='r',dtype='<u2',shape=z.shape)
        if meta.get('context'):
            from hdtree import Decoder
            context=Decoder(folder)
        for ix in batches(test,80):
            high=t[ix]
            nearest=image(z[ix],enlarged())
            decoded=image(encoded[ix],book) if not meta.get('context') else context.decode(z[ix])
            for k,b in counts(high,decoded,masks[ix],rgb,nearest).items():
                results[k].append(b)
        totals={k:np.concatenate(b) for k,b in results.items()}
        np.savez_compressed(folder/'measurements.npz',ids=test,**totals)
        summary={g:summarize(totals,idx) for g,idx in groups.items()}
        put(folder/'quality.json',summary)
        d=summary['heldOut']
        print(name,'seconds',round(time.perf_counter()-start,1),
              *[f'{k}={d[k]:.5f}' for k in ['agreement','actorAgreement','gearAgreement','rgbMAE','meanNetPixels','isolatedErrorsPerImage']],
              *[f'{k}={d[k]["F1"]:.5f}' for k in ['edge','detail','seam']],
              'better/tie/worse',d['better'],d['ties'],d['worse'],flush=True)
        print(d['detail'],flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('names',nargs='+')
    audit(parser.parse_args().names)
