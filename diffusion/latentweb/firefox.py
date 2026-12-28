"""Firefox seam tests through a disposable local BiDi browser session."""
from audit import config, arguments, here
from verify import inspect
from tape import line
import sys,time
import numpy as np
sys.path.insert(0,str(here.parents[1]/'qa'))
import firecheck

def run(args):
    root,font,m=config(args)
    firecheck.out=here/'check'/root.name
    firecheck.out.mkdir(exist_ok=True,parents=True)
    with firecheck.local(root/'site') as base, firecheck.session() as f:
        print('Firefox',f.info['capabilities']['browserVersion'],flush=True)
        for page in ['','proof.html']:
            f.view(1440,920)
            f.load(base+page)
            f.ready()
            if not page:
                for _ in range(40):
                    if f.js('document.getElementById("loader").hidden'):break
                    time.sleep(.15)
                assert f.js('document.getElementById("loader").hidden')
            f.capture().save(firecheck.out/('firefox-'+('proof' if page else 'editor')+'.png'))
            if font.B==2:f.styles('.viewer{border-radius:0!important}')
            for width,height,scale in [(1440,920,1),(1440,920,2),(1280,824,1.25),(390,844,1),(390,844,2)]:
                f.view(width,height,scale)
                f.ready()
                for n in [4,8]:
                    selector='s'+str(n)
                    if page:f.js('document.getElementById("'+selector+'").click()')
                    else:f.js("document.querySelector('[data-step=\""+str(n)+"\"]').click()")
                    f.ready()
                    pos=f.region('.stage')
                    shot=f.capture()
                    dpr=shot.width/f.js('window.innerWidth')
                    text=f.js('document.getElementById("art").textContent')
                    assert text==line(m['first'],m['seed'],m['structural'])
                    target=np.array(font.meta['palette'],np.int16)[font.shape(text,n)]
                    flat=inspect(shot,pos,dpr,target,f'{page or "index"}-{width}@{scale}',require_exact=False)
                print(page or 'editor',width,'dpr',dpr,'flat samples',flat,flush=True)
        f.view(390,844,2)
        f.load((root/'Neuron-Latent-lab.html').as_uri())
        f.ready()
        assert f.js('document.getElementById("loader").hidden')
        if font.B==2:f.styles('.viewer{border-radius:0!important}')
        f.js('''(()=>{
          document.querySelectorAll('.example')[1].click()
          document.querySelector('#seed').value='5218'
          document.querySelector('#generate').click()
          document.querySelector('[data-step="5"]').click()
        })()''')
        f.ready()
        phrase=f.js('document.querySelectorAll(".example")[1].dataset.prompt')
        text=line(phrase,5218,m['structural'])
        assert f.js('document.getElementById("art").textContent')==text
        target=np.array(font.meta['palette'],np.int16)[font.shape(text,5)]
        shot=f.capture()
        inspect(shot,f.region('.stage'),2,target,'offline Firefox 390 @2x')
        shot.save(firecheck.out/'firefox-offline-390.png')
        print('Offline Firefox editor on 390 @2x exact.',flush=True)
if __name__=='__main__':run(arguments())
