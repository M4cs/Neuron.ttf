"""Dense-grid attribution helpers. Keep the earlier experiment read-only."""
from pathlib import Path
import sys,os,base64,hashlib,time,gc,json
for key in ('MKL','OMP','OPENBLAS','NUMEXPR'):os.environ[key+'_NUM_THREADS']='1'
os.environ['CUDA_VISIBLE_DEVICES']=''
HERE=Path(__file__).resolve().parent
OLD=HERE.parent
sys.path.insert(0,str(OLD))
from native import Sampler, select, replay, mode, sha, digest, OUT, PROMPTS, get, hb, np
from metrics import variance, coarse, tidy, count
from branches import entropy
CONFIG=get(HERE/'frozen.json')
assert CONFIG['control']==PROMPTS and CONFIG['seeds']==list(range(16))
ALL=CONFIG['handling']+PROMPTS
N=len(CONFIG['seeds'])
D=np.arange(N)
PAIRS=np.triu_indices(N,1)
CACHE=HERE/'cache'
def publish(name,q):
    (HERE/name).write_bytes((json.dumps(tidy(q),sort_keys=True,indent=2,allow_nan=False)+'\n').encode('utf8'))
def decode(z,book):
    return book[z].reshape(*z.shape[:-2],64,96,2,2).swapaxes(-3,-2).reshape(*z.shape[:-2],128,192)
def line(prompt,header,timing,roll,alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'):
    q=np.stack((timing*4,roll),-1).reshape(-1)
    return prompt+'|'+alphabet[header]+''.join(alphabet[i] for i in q)+'.'
def layout(m,p):
    a,b=m.parse(p)
    g=m.prior['composition'];r=m.prior['R']
    route=[select(g,a,b,j) for j in range(N)]
    attachment=m.parse.flex.attachment(p)
    actor=np.stack([m.parse.flex.recolor(p,m.actors[i],i) for i,_ in route])
    world=m.worlds[[j for _,j in route]]
    out=actor.copy()
    ix=actor>=r
    out[ix]=m.fusion[world[ix],actor[ix]-r]
    assert np.array_equal(out,np.stack([m.select(p,j) for j in range(N)]))
    # Recover the actually occupied object cells of the source condition stencil.
    cover=np.zeros_like(actor,dtype=bool)
    hand=g['stencil'].get('handling')
    if hand and attachment:
        unpack=lambda s:np.frombuffer(base64.b64decode(s),dtype='<u2')
        for k,(i,j) in enumerate(route):
            if str(i) not in hand['masks']:continue
            token=attachment[1]
            base=m.parse.flex.tools[token]
            more=m.parse.flex.variants[hand['custom'].index(token)] if token in hand['custom'] else [base,base]
            idx=unpack(hand['masks'][str(i)]).reshape(m.h,m.w)
            cover[k]=np.concatenate([[r],base,*more])[idx]!=r
    if p in CONFIG['handling']:assert np.all(cover.sum((1,2))>0)
    return out,actor,world,cover,dict(routes=route,subject=a,setting=b,attachment=attachment,action=g['subjects'][a]['action'],
                    actorFields=count(actor),worldFields=count(world),conditions=count(out),fusedSHA=sha(out.tobytes()),
                    actorSHA=sha(actor.tobytes()),worldSHA=sha(world.tobytes()),objectSupport=cover.sum((1,2)).tolist())
def tapes(m,p):
    raw=[m.text(p,j) for j in range(N)]
    arr=np.array([[m.alphabet.index(k) for k in line.split('|')[1][:-1]] for line in raw],dtype='u1')
    assert np.array_equal(arr[:,0],D)
    pairs=arr[:,1:].reshape(N,m.h,m.w,2)
    return raw,pairs[...,0]//4,pairs[...,1]
def packed(path):
    with np.load(path,allow_pickle=False) as data:return dict(data)
def raw_cache(i):
    return packed(CACHE/('panel-'+str(i)+'.npz'))
def held(line):
    prefix,tape=line.split('|')
    return prefix+'|A'+tape[1:]
def mixed(line,j,alphabet):
    prefix,tape=line.split('|')
    return prefix+'|'+alphabet[j]+tape[1:]
def native_record(m,text,stage,z):
    before=time.perf_counter()
    pixels=m.font.shape(text,stage)
    elapsed=(time.perf_counter()-before)*1000
    assert np.array_equal(pixels,decode(z,m.decoder)),(text[:55],stage)
    return dict(inputHash=sha(text.encode()),stage=stage,pixels=sha(pixels.tobytes()),codes=sha(z.tobytes())),m.font.times[-1],elapsed
def inputs(path):
    paths='Latent.ttf Latent.json actors.u16 worlds.u16 route.u16 fusion.u16 prior.json decoder.u8 transition.u16 independent.u16 sampler.json weights.npz training.npz codec.json freeze.json'.split()
    files={k:digest(path/k) for k in paths}
    assert files['Latent.ttf']==get(path/'freeze.json')['binary']
    assert files['weights.npz']==get(path/'sampler.json')['weights']
    return files
