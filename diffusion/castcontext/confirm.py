"""Native confirmation using the separately frozen panel. Generation only consumes captions and public seeds."""
from inputs import np,ROOT,OUT,HIGH,LOW,T,K,load,save,check,sha,readout
from transfer import records,METHOD
from check import Font
from emit import folder,Context
from infer import Sampler
import hashlib

def run():
    check(ROOT/'transfer-panel.json','ba9af4a6792de338225512bc12d562a802014cb0d26830644eba6f41b63d22db')
    rr=records()
    m=Sampler(HIGH,HIGH,trace=False)
    lines=[m.text(r['prompt'],r['seed']) for r in rr]
    entropy=np.array([[m.alphabet.index(c) for c in line[:-1].split('|')[1]] for line in lines],dtype='int16')
    fields=np.stack([m.select(line.split('|')[0],int(roll[0])) for line,roll in zip(lines,entropy)])
    steps=(entropy[:,1::2]*T//32).reshape(fields.shape)
    quantiles=entropy[:,2::2].reshape(fields.shape)
    assert len(lines)==768
    original=np.stack([list(m.sample(line))[-1][0] for line in lines])
    improved=list(Context(METHOD).run(fields,steps,quantiles))[-1]
    models=load(ROOT/'native.json')
    result=dict(panel=sha(ROOT/'transfer-panel.json'),lines=hashlib.sha256(('\n'.join(lines)+'\n').encode()).hexdigest(),rows=len(rr))
    for name,z,stage in [('cast',original,8),(METHOD,improved,9)]:
        result[name]={}
        for s,bank in ((1,LOW),(2,HIGH)):
            font_path=folder(name,s)/'Latent.ttf'
            check(font_path,models[name][str(s)]['font'])
            f=Font(font_path)
            expected=readout(bank)[z].transpose(0,1,3,2,4).reshape(-1,64*s,96*s)
            actual=np.stack([f.test(line,frame,stage) for line,frame in zip(lines,expected)])
            path=OUT/f'confirm-{name}-{s}.u8'
            actual.tofile(path)
            result[name][str(s)]=dict(font=sha(font_path),sha256=sha(path),cells=actual.size,mismatches=0,median_ms=float(np.median(f.times)))
            print(name,s,'verified',actual.size,round(float(np.median(f.times)),3),flush=True)
    save(ROOT/'confirm-native.json',result)
if __name__=='__main__':run()
