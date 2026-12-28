"""Localization controls for image probes, separate from native font renders.

teacher: sampled global controls, softmax modes of the trained neural field.
additive: same fields, object drawn behind character regardless of learned order.
quantized: encode that generated teacher using VQ, no new target or masks.
"""
from overfield import OverField,arguments
from overworld import *
from nativefit import unique,Quantizer,distances,gather
from castdata import tiles
from itertools import islice
def write(path,rows,large,small,case):
    for w,x in [('96',small),('192',large)]:
        d=path/w;d.mkdir(exist_ok=True,parents=True)
        x.tofile(d/'scenes.u8')
        (d/'rows.jsonl').write_bytes(rows)
    put(path/'checks.json',dict(note=case,rows=len(large),selection=digest(path/'96/rows.jsonl'),
        high=digest(path/'192/scenes.u8'),small=digest(path/'96/scenes.u8')))
def draw(f,ids,background):
    q=np.zeros(len(ids),bool)
    pix=[];lo=[]
    for i in range(0,len(ids),24):
        k=slice(i,i+24)
        ink,opacity=f.predict(ids[k],q[k],mode='actor')
        b=f.predict(background[k],q[k],mode='world')
        c=ink*opacity+b*(1.-opacity)
        pix.append(c.argmax(-1).to(torch.uint8).cpu().numpy())
        ys=c.reshape(-1,64,2,96,2,16).mean((2,4))
        lo.append(ys.argmax(-1).to(torch.uint8).cpu().numpy())
    return np.concatenate(pix),np.concatenate(lo)
def run(a):
    torch.set_num_threads(1);torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
    f=OverField(a)
    d=OUT/a.name
    rows=(d/'panel-balanced/192/rows.jsonl').read_bytes()
    table=list(map(json.loads,rows.splitlines()))
    data=np.asarray([f.controls(r['prompt'],r['tape']) for r in table])
    indices=data[:,0]-f.person_ids[0];world=data[:,1]-f.place_ids[0]
    assert np.array_equal(indices,[r['latentRow'] for r in table]) and np.array_equal(world,[r['worldRow'] for r in table])
    hp=d/'panel-teacher'
    hp.mkdir(exist_ok=True)
    anchors=[dict(id=i,anchors=f.people[idx]['anchors']) for i,idx in enumerate(indices)]
    (hp/'plan.jsonl').write_bytes(''.join(json.dumps(x)+'\n' for x in anchors).encode())
    high,small=draw(f,*data.T)
    write(hp,rows,high,small,'Trained distributions before field clustering, high argmax and low 2x2 mean probability argmax')
    print('Free teacher',len(high),'ready.',flush=True)
    gear={'back','controls','door','hub'}
    f.actorConfig['order']={k:sorted(order,key=lambda it:it not in gear) for k,order in f.actorConfig['order'].items()}
    write(d/'panel-additive',rows,*draw(f,*data.T),'Forced all actor parts in front of gear, preserving order within each group.')
    print('Order ablation ready.',flush=True)
    bank=OUT/a.bank
    k=get(bank/'codec.json')['codes']
    dictionary=np.fromfile(bank/'decoder.u8','u1').reshape(k,16)
    tiny=np.fromfile(bank/'small.u8','u1').reshape(k,4)
    keys,v,cnt=unique(tiles(high))
    result=Quantizer(v,distances(get(bank/'codec.json')['palette']),a.device).nearest(dictionary)
    z=np.zeros((len(high),32,48),dtype='<u2')
    gather(z,np.arange(len(high)),high,keys,result[1])
    def cells(book,s):return book[z].reshape(-1,32,48,s,s).transpose(0,1,3,2,4).reshape(-1,32*s,48*s)
    write(d/'panel-quantized',rows,cells(dictionary,4),cells(tiny,2),'VQ nearest of generated teacher. Diagnostic bound before generative approximation.')
    print('Quantized teacher ready.',flush=True)
if __name__=='__main__':run(arguments().parse_args())
