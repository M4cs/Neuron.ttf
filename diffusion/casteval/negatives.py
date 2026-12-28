"""Sensitivity of landmark checks to known training-only perturbations."""
from predict import load_model,Probe,position_stats,device,t
from fault import control_data
from score import measured_geometry,META
from data import *
def run(s):
    dev=device(728)
    ids,hold,pix=control_data(s)
    chosen=ids[hold]
    refs,fit=select()
    assert set(chosen.tolist()).issubset(fit.tolist())
    # These calibration IDs were withheld from the dedicated fault reader.
    # They were familiar clean examples for the landmark readers.
    x=pix[hold].reshape(-1,64*s,96*s)
    truth={key:np.array([refs[i][key] for i in chosen]).repeat(3) for key in ['action','facing']}
    votes=[]
    for seed in META['probe_seeds']:
        reader=load_model(Probe,s,seed,dev)
        with t.inference_mode():
            results=[]
            for batch in t.from_numpy(x).split(32):
                outputs=reader.predict(batch.to(dev))
                results.append([q.cpu().numpy() for q in outputs[:3]])
        seg,points,confidence=map(np.concatenate,zip(*results))
        cov,gaps=position_stats(seg,points,s)
        detail=measured_geometry(dict(kp=points,confidence=confidence,coverage=cov,gaps=gaps,singleton=np.zeros(len(x))),truth)
        votes.append(detail['contact'].reshape(-1,3))
    out={}
    for action in ['driving','playing keys']:
        which=truth['action'][::3]==action
        passrates=(np.mean(votes,axis=0)>.5)[which].mean(axis=0)
        out[action]=dict(n=int(which.sum()),clean_pass=float(passrates[0]),offset_pass=float(passrates[1]),front_pass=float(passrates[2]))
    print('Geometric votes',s,out)
    return out
if __name__=='__main__':store(ROOT/'negatives.json',{s:run(s) for s in (1,2)})
