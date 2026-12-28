"""Independent ridge readers of setting and lighting, from palette counts
on a common 12x8 spatial grid. The outer view excludes the center."""
import os
os.environ['OPENBLAS_NUM_THREADS']='2'
os.environ['MKL_NUM_THREADS']='2'
from data import *

def features(pix,s):
    # Count categorical colors in each 8*s x 8*s world cell without
    # interpolating a single pixel or consulting foreground masks.
    size=8*s
    output=np.empty((len(pix),8*12,16),np.float32)
    for j in range(0,len(pix),64):
        part=pix[j:j+64].reshape(-1,8,size,12,size).transpose(0,1,3,2,4).reshape(-1,size*size)
        keys=part+16*np.arange(len(part),dtype='int32')[:,None]
        hist=np.bincount(keys.reshape(-1),minlength=len(part)*16).reshape(-1,96,16)
        output[j:j+64]=hist/(size*size)
    return output
def subsets(m):
    return {k:np.where(np.array([r['split'] for r in m])==k)[0] for k in sorted({r['split'] for r in m})}
def run(scale,train=False):
    path=ROOT/f'world-{scale}.npz'
    labels=['setting','light']
    r,ix=select()
    outer=np.array([x<2 or x>9 or y==0 for y in range(8) for x in range(12)])
    frame={'full':np.ones(96,bool),'outer':outer}
    categories={'setting':PLAN['settings'],'light':PLAN['lights']}
    def labels_for(rec):
        return np.array([[categories[k].index(item[k]) for k in labels] for item in rec])
    if train:
        features_all=features(inputs(scale),scale)
        target=labels_for(r)
        y=np.eye(4,dtype=np.float32)[target[ix]].reshape(len(ix),-1)
        available={}; results={}
        for name,selector in frame.items():
            raw=features_all[:,selector,:].reshape(len(r),-1)
            mean=raw[ix].mean(axis=0)
            x=raw[ix]-mean
            gram=x.T@x
            # Fixed regularization. No tuning on the holdouts.
            gram.flat[::len(gram)+1]+=8
            w=np.linalg.solve(gram,x.T@y)
            available[name+'_mean']=mean
            available[name+'_weights']=w
            pred=((raw-mean)@w).reshape(-1,2,4).argmax(2)
            results[name]={k:dict(n=len(ids),**{key:float(np.mean(pred[ids,i]==target[ids,i])) for i,key in enumerate(labels)})
                for k,ids in subsets(r).items()}
        np.savez(path,**available)
        store(ROOT/f'world-calibration-{scale}.json',results)
        print('Scene calibration',scale,results,flush=True)
    if not (ROOT/'shaped.json').exists():return
    made=rows(ROOT/'shaped.jsonl'); target=labels_for(made)
    raw=np.memmap(ROOT/f'shaped-{scale}.u8',mode='r',dtype=np.uint8,shape=(len(made),64*scale,96*scale))
    xx=features(raw,scale)
    groups=subsets(made)
    groups.update({str(i):np.array([j for j,t in enumerate(made) if t['case']==i]) for i in range(12)})
    results={}
    with np.load(path) as bank:
        for name,selector in frame.items():
            x=xx[:,selector,:].reshape(len(made),-1)
            values=(x-bank[name+'_mean'])@bank[name+'_weights']
            pred=values.reshape(-1,2,4).argmax(2)
            results[name]={}
            for k,ids in groups.items():
                report=dict(n=len(ids))
                for i,key in enumerate(labels):
                    report[key]=float(np.mean(pred[ids,i]==target[ids,i]))
                    report[key+'_votes']={item:int(np.sum(pred[ids,i]==j)) for j,item in enumerate(categories[key])}
                results[name][k]=report
        store(ROOT/f'world-results-{scale}.json',results)
        print('Shaped',scale,{name:{k:(v['setting'],v['light']) for k,v in q.items()} for name,q in results.items()},flush=True)
if __name__=='__main__':
    import sys
    for s in (1,2):run(s,'--train' in sys.argv)
