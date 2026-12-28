"""Offline Gaussian proposals for a small set of weak classes, with train-only
screening diagnostics. Nothing except the compiled categorical student is
required for generating a line of text. Separation of proposal and test seeds.
"""
from portrait import *
from guided import AIMS,NEG
def identify(path):
    path=(STORE/path).resolve()
    assert path.is_relative_to(STORE) and path.suffix=='.pt' and path.is_file()
    return path
def produce(a):
    configure();init()
    ck=identify(a.model)
    net=layoutnet.read_net(ck)
    assert tuple(net.classes)==tuple(NAMES)
    d=PH/a.dest
    d.mkdir(exist_ok=True)
    assert d.parent==PH and set(a.labels).issubset(set(AIMS))
    conf=dict(config=vars(a),hash=sha(ck.read_bytes()),oracle=semantics.CHECKPOINT,words=semantics.POSSIBLE,targets=AIMS,negative=NEG)
    if (d/'run.json').exists():assert read(d/'run.json')==json.loads(json.dumps(conf))
    put(d/'run.json',conf)
    credits(d);shutil.copyfile(STORE/'pd12/focused/CREDITS.txt',d/'COMMONS-CREDITS.txt')
    enc=semantics.Encoder()
    start=time.perf_counter()
    ids=np.random.default_rng(a.seed).choice(90_000_000,a.count,replace=False)+850000000
    cfg=np.resize(np.array(a.cfg,'f'),a.count)
    for k in a.labels:
        path=d/(k+'.npz')
        if path.exists():continue
        blocks=[]
        for off in range(0,len(ids),48):
            j=slice(off,off+48);s=ids[j].tolist()
            block=varvista.draw(net,[k]*len(s),s,steps=a.steps,cfg=cfg[j].tolist())
            blocks.append(block)
        x=np.concatenate(blocks)
        z,s=batch_embed(enc,x)
        term=enc.text(list(AIMS[k])+NEG).cpu().numpy()
        v=z@term.T
        np.savez(path,x=x,z=z,s=s,aim=v,ids=ids,cfg=cfg)
        print('Proposed',k,len(ids),'recognized',int((s.argmax(1)==enc.groups.index(k)).sum()),
            'elapsed',round(time.perf_counter()-start,1),flush=True)
    put(d/'bank.json',dict(labels=a.labels,sha={k:sha((d/(k+'.npz')).read_bytes()) for k in a.labels},elapsed=time.perf_counter()-start))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('dest');p.add_argument('model');p.add_argument('labels',nargs='+')
    p.add_argument('--steps',type=int,default=36);p.add_argument('--seed',type=int,default=3248491)
    p.add_argument('--cfg',type=float,nargs='+',default=[2.25,2.7,3.2,3.8])
    p.add_argument('--count',type=int,default=384)
    produce(p.parse_args())
