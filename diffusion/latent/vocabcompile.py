"""End-to-end proof of the shared versus noun-specific readout intervention."""
from vocabscore import *
from infer import Sampler
from check import capture
import subprocess,shutil
def call(*args):subprocess.run([str(x) for x in args],cwd=ROOT,check=True)
def compile_vocab(bank,name,source,mode,device):
    directory=GROUP/name
    directory.mkdir(exist_ok=True,parents=True)
    # Route only from frozen codebook vectors. No image retrieval and no
    # reference data is consumed during projection or synthesis.
    nominal=get(source/'codec.json')
    basis=np.fromfile(source/'decoder.u8','u1').reshape(-1,16)
    distinct=tables(bank)[int(mode=='special')]
    material=distinct.reshape(6 if mode=='special' else 1,-1,16)
    q=Quantizer(basis,distances(nominal['palette']),device)
    labels=np.array([q.nearest(code)[1]+i*len(code) for i,code in enumerate(material)],'<u2')
    labels.tofile(directory/'map.u16')
    distinct.tofile(directory/'decoder.u8')
    names=NOUNS if mode=='special' else []
    spec=dict(palette=nominal['palette'],block=4,width=192,height=128,latentCodes=len(basis),codes=len(distinct),
        projection=digest(directory/'decoder.u8'),source=dict(decoder=digest(source/'decoder.u8'),ledger=nominal['inputRows']),
        vocabulary=dict(names=names,map=digest(directory/'map.u16'),mode=mode),base=source.name)
    put(directory/'codec.json',spec)
    build(directory,source)
def build(d,source):
    call('node','--max-old-space-size=6500','build.mjs',source,source,'--pair','--trace','--layers','--projection='+str(d))
    run=Sampler(d,d,source=source)
    for i,prompt in enumerate(run.meta['prompts']):
        run.test(run.text(prompt,i))
    print('Verified',d.name,108,'full frames and token traces',flush=True)
    seal={k:digest(d/k) for k in ['Latent.ttf','LatentTrace.ttf','Selector.ttf','decoder.u8','map.u16']}
    if (d/'seal.json').exists():assert seal==get(d/'seal.json')
    else:put(d/'seal.json',seal)
def run(a):
    torch.set_num_threads(1)
    torch.backends.cuda.matmul.allow_tf32=True
    source=OUT/a.source
    for b in a.budgets:
        bank=GROUP/str(b)
        for mode in ('shared','special'):
            name=str(b)+'-'+mode
            if a.restore:build(GROUP/name,source)
            else:compile_vocab(bank,name,source,mode,a.device)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('budgets',type=int,nargs='*',default=[6144])
    p.add_argument('--device',default='cpu')
    p.add_argument('--source',default='wide')
    p.add_argument('--restore',action='store_true')
    run(p.parse_args())
