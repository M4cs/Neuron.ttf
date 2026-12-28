"""Verify browser readback on real prompts with the raw compiled model."""
from pathlib import Path
from infer import Sampler,HOME,capture
import argparse,hashlib
def display(a):
    d=HOME/'design'/a.fit
    folder=d/a.method
    model=Sampler(d/'b2k2048',folder,False,False)
    prompts=model.meta['prompts']
    seed=model.text(prompts[0],5218).split('|')[1][:-1]
    assert hashlib.sha256(seed.encode()).hexdigest()=='6654e1da8c827f3aa1023cb47d88b2041107123ebc0c6f2b9957e4a12fa74642'
    print('matching random tape',seed[:16])
    for panel in a.panels:
        images=[]
        if panel=='ten':
            for i in [0,1]:
                for n in range(10):images.append((i,n,8,('robot fishing' if i==0 else 'purple winged fox')+'  /  '+str(n)))
            cols=5
        if panel=='scenes':
            for i,text in enumerate(prompts):
                seed=(i*7)%16
                images.append((i,seed,8,['Fishing robot · cherry pond','Purple winged fox','Reading robot · pine lake','Guitar fox · harbor','Flying toad · canal','Blue toad · pine lake','Reading fox · blossoms','Flying robot · harbor','Guitar toad · blossoms','Fishing fox · canal','Robot · midnight guitar','Reading toad · harbor'][i]))
            cols=3
        if panel=='steps':
            for i in [0,1,2,3,4]:
                for t in [1,4,7,8]:
                    images.append((i,0,t,['robot fishing','purple winged fox','robot reading','fox playing guitar','toad in flight'][i]+'   /   '+str(t)+' of 8'))
            cols=4
        if panel=='test':
            for i in range(5):
                for seed in range(4):
                    images.append((i,seed,8,['robot fishing','purple winged fox','robot reading','fox playing guitar','toad in flight'][i]+'  /  '+str(seed)))
            cols=4
        panels=[]
        for i,seed,t,label in images:
            line=model.text(prompts[i],seed)
            ref=list(model.sample(line))[t][1]
            model.font.test(line,ref,t)
            panels.append((label,model.font,line,t))
        capture(folder/panel,panels,cols,a.zoom,True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('fit');p.add_argument('method')
    p.add_argument('panels',nargs='+')
    p.add_argument('--zoom',type=int,default=4)
    display(p.parse_args())
