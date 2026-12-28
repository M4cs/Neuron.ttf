"""Paired local source comparison. Only the first pass runs a live font."""
from pathlib import Path
import os,sys,json,hashlib,time
for k in ('MKL','OPENBLAS','OMP','NUMEXPR'):os.environ[k+'_NUM_THREADS']='1'
os.environ['CUDA_VISIBLE_DEVICES']=''
ROOT=Path(__file__).resolve().parent
D=ROOT.parent
sys.path[:0]=[str(D/'latent'),str(D)]
from varart import Sampler,select,check_target,get,OUT,digest,CASE
import varbirds as birds,varplume as plume
import numpy as np
BASE=OUT/'varplumes'
PLAN=OUT/'varplumes-source/plan.json'
PROMPTS=[(CASE,s) for s in range(32)]+[
 ('a duck cycling in a valley',1),
 ('an owl cycling in a forest',2),
 ('a seagull riding a bicycle on a beach',3),
 ('an eagle on a bicycle in a meadow',4),
 ('a toucan cycling in a rainbow valley',5),
 ('a cardinal cycling in the snowy mountains',6),
 ('a raven cycling in the desert',7),
 ('a penguin cycling in a forest',8),
 ('a kingfisher jumping in a meadow',9),
 ('a puffin snowboarding in the snowy mountains',10),
 ('a parrot surfing on a beach at sunset',11),
 ('a duck riding a motorcycle in a valley',12),
 ('a penguin sleeping in a workshop',13),
 ('a raven running in a meadow',14),
 ('a pelican driving a car in a desert',15),
 ('a toucan dancing in a forest',16)]
def sha(b):return hashlib.sha256(b).hexdigest()
def write(name,obj):
    (ROOT/name).write_bytes((json.dumps(obj,sort_keys=True,indent=2)+'\n').encode())
def native():
    m=Sampler(BASE,BASE,trace=False)
    g=m.prior['composition']
    plan=get(PLAN)
    check=get(BASE/'extension.json')
    assert check['plan']==digest(PLAN)
    outs=[];records=[];fused=[];actors=[];worlds=[];rt=[];states=[]
    for k,(text,seed) in enumerate(PROMPTS):
        a,w=select(g,*m.parse(text),seed%32)
        n,_,_=m.parse.flex.attachment(text)
        person=plan['people'][a];world=plan['worlds'][w]
        assert person['kind']=='feathers',(text,person)
        assert world['kind'] in ('valleys','seasons'),(text,world)
        assert birds.FACE_IDS[text.split()[1]]==n,(text,n)
        line=m.text(text,seed)
        start=time.perf_counter()
        pix=m.font.shape(line,m.steps)
        rt.append((time.perf_counter()-start)*1000)
        state,sample=list(m.sample(line))[-1]
        assert np.array_equal(pix,sample)
        route=m.select(text,seed%32)
        act=m.parse.flex.recolor(text,m.actors[a],a)
        bg=m.worlds[w]
        f=act.copy();s=act>=m.prior['R']
        f[s]=m.fusion[bg[s],act[s]-m.prior['R']]
        assert np.array_equal(f,route)
        rec=dict(prompt=text,seed=seed,actor=int(a),world=int(w),noun=int(n),action=person['action'],setting=world['setting'],
                 layout=int(person['slot']%3),pose=person['gesture'],inputSHA=sha(line.encode()),frameSHA=sha(pix.tobytes()))
        records.append(rec)
        outs.append(pix);fused.append(route);actors.append(act);worlds.append(bg);states.append(state)
        if k==0 or k>=32:print(k,text,person['action'],a,w,flush=True)
    np.savez_compressed(ROOT/'frames.npz',native=np.uint8(outs),fused=np.uint16(fused),actors=np.uint16(actors),
                        worlds=np.uint16(worlds),states=np.uint16(states))
    files=['Latent.ttf','prior.json','decoder.u8','transition.u16','actors.u16','worlds.u16','route.u16','fusion.u16','factors.npz']
    write('trials.json',dict(records=records,sourcePlan=digest(PLAN),hashes={k:digest(BASE/k) for k in files},
          steps=m.steps,nativeMedianMs=round(float(np.median(rt)),3),nativeP95ms=round(float(np.percentile(rt,95)),3),
          bytes=(BASE/'Latent.ttf').stat().st_size,parityMismatches=0))
    print('Native parity',len(outs),'median ms',np.median(rt))
if __name__=='__main__':native()

