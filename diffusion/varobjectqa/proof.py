"""Render labelled diagnostic sheets of raw COLR cells supplied by render.py."""
from cases import suite
import subprocess,sys,base64,json,hashlib
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent

def emit(dest):
    out=(HERE/dest).resolve()
    assert out.parent==HERE
    report=json.loads((out/'checks.json').read_bytes())
    lines=[json.loads(q) for q in (out/'records.jsonl').read_bytes().splitlines()]
    pairs={(r['text'],r['seed']):r for r in lines}
    with np.load(out/'pixels.npz') as z:
        frames={k:z[k] for k in ('ultra','candidate')}
    def make(name,texts,seed):
        content=[]
        for t,v in texts:
            r=pairs[t,v];data=[]
            for color,px in frames.items():
                frame=px[r['id']].tobytes()
                if r[color]['route'] is not None:
                    assert hashlib.sha256(frame).hexdigest()==r[color]['rgb']
                data.append(base64.b64encode(frame).decode())
            content.append(dict(text=t if seed else str(v).zfill(4)+' / '+t,frames=data))
        obj=dict(label=report['candidate'],file=name,caption='seed 0107' if seed else '3 seeds',rows=content)
        subprocess.run(['node',str(HERE/'proof.mjs')],input=json.dumps(obj).encode(),check=True,cwd=out)
    make('wizard',[(t,107) for t in suite['focus']],True)
    if report['focus']:return
    make('examples',[(t,107) for t in suite['examples']],True)
    make('variants',[(t,s) for t in suite['variants'] for s in suite['seeds']],False)
    make('counts',[(t,107) for t in ['a wizard eating a blackberry','a wizard eating blackberries','a wizard eating two blackberries','a wizard eats a blackberry','a rabbit holding an apple','a rabbit holding apples','a rabbit holding two apples','a wizard holding two apples']],True)
    make('tone',[(t,107) for t in ['a wizard eating a blackberry','a wizard eating a blue blackberry','a blue wizard eating a blackberry','a blue wizard eating a blackberry in a forest','a toad holding a red crystal','a red toad holding a crystal','a cat riding a yellow bicycle','a yellow cat riding a bicycle']],True)
if __name__=='__main__':emit(sys.argv[1] if len(sys.argv)>1 else 'trial-varstudent')
