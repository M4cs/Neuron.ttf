"""Assemble an exact copy of a selected calibrated score and spatial model."""
import sys,shutil,json
import numpy as np
from pathlib import Path
def select(source,suite,plan,dest):
    assert source.resolve()!=dest.resolve()
    load=lambda p:json.loads(p.read_bytes())
    spec=load(source/'spec.json')
    notes=load(source/'training.json')
    sweep=load(suite/'plans.json')
    assert (sweep['base']=='prism')==(spec['w']==72)
    dest.mkdir(exist_ok=True,parents=True)
    def save(key,data):
        (dest/(key+'.json')).write_bytes((json.dumps(data,separators=(',',':'))+'\n').encode())
    for k in ['subjects.json','scenes.json','inks.json','language.json','projection.npz','bias.i16','matrix.i8','learned.bin','noise.txt']:
        shutil.copyfile(source/k,dest/k)
    for key in ['schedule','steps','masks']:spec[key]=sweep[key]
    spec['temperatures']=sweep['temperatures'][plan]
    spec['temperature']=spec['temperatures'][0]
    spec['sampler']=plan
    if plan in sweep.get('adaptive',{}):spec['adaptive']=sweep['adaptive'][plan]
    shutil.copyfile(suite/(plan+'.u8'),dest/'reverse.u8')
    if (suite/'fit.json').exists():
        fit=load(suite/'fit.json')
        assert fit['steps']==spec['steps']
        notes['stepFit']=fit
        notes['trainingObservations']+=fit['draws'];notes['updates']+=fit['updates']
        notes['measured']=fit['final']
        for k in ['objects','scenes']:notes[k]=fit[k]
        score=dict(np.load(suite/'score.npz',allow_pickle=False))
        pr=dict(np.load(source/'projection.npz',allow_pickle=False))
        np.savez_compressed(dest/'weights.npz',**score,**{'projection.'+k:a for k,a in pr.items()})
    else:
        assert spec['steps']==8
        shutil.copyfile(source/'weights.npz',dest/'weights.npz')
    save('spec',spec);save('training',notes)
    print(dest,spec['model'],spec['steps'],'steps',plan,notes['params'],'parameters',flush=True)
if __name__=='__main__':select(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3],Path(sys.argv[4]))
