"""Read finished font pixels using a sealed visual probe. No reference rendering."""
from visual import *
import argparse,re
def ident(s):
    if not re.fullmatch('[a-zA-Z0-9_-]+',s):raise ValueError(s)
    return s
def load_frames(key):
    model=VAR/key
    info=get(model/'run.json')
    file=model/'robot.npz'
    assert info['nativeFrames']==80
    assert fingerprint(file)==info['prompts']['robot']['archive']
    assert fingerprint(LAT/'detail'/info['directory']/'Latent.ttf')==info['sourceHashes']['ttf']
    with np.load(file) as f:
        assert np.array_equal(f['palette'],vc.PALETTE)
        pixels=f['pixels']
    return pixels,info
def run(key):
    out=ROOT/key;out.mkdir(exist_ok=True)
    t=settings();probe=Probe()
    pixels,info=load_frames(key)
    outputs=probe.infer(pixels)
    rows=[]
    for i,frame in enumerate(pixels):
        pred=visual(outputs,i,frame)
        rows.append(dict(seed=i,**decision(pred,t),**pred))
        print(i,pred['robot'],pred['bike'],rows[i]['gripCount'],[round(h['score'],3) for h in pred['peaks']], [round(h['score'],3) for h in pred['wheels']],flush=True)
    save(out/'image-only.json',dict(source=info['sourceHashes']['ttf'],archive=info['prompts']['robot']['archive'],
        probe=fingerprint(FIT/'calibration.json'),predictions=rows))
    np.savez_compressed(out/'segments.npz',ids=outputs['parts'],support=outputs['heat'].astype('f2'))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('run',type=ident)
    run(p.parse_args().run)
