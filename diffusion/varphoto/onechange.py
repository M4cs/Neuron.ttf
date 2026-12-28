"""One-symbol causal test. No other byte of the text changes.
Compare native TTFs on all 32 starting choices for the two pet labels.
"""
from independent_pairs import *
def test():
    out=d/'ablation'
    out.mkdir(exist_ok=True)
    for f in ['TF-FLOWERS-CREDITS.txt','COMMONS-CREDITS.txt','LICENSE-Metadata.txt']:shutil.copyfile(d/f,out/f)
    checks=None
    for key in models:
        model=Iris('lumen/'+key,False)
        proof=read(d/(key+'.json'));bits=np.load(d/(key+'.npy'))
        assert sha(bits)==proof['digest'] and sha((model.d/'Latent.ttf').read_bytes())==proof['font']
        records={(r['prompt'],r['seed']):r for r in proof['rows'] if r['native']}
        original=bits[:,:,0]
        new=np.empty_like(original)
        meta=[]
        for j,k in enumerate(labels):
            for seed in range(32):
                line=model.text(k,seed);other=model.text(k,seed+64);i=line.index('|')+4
                newLine=line[:i]+other[i]+line[i+1:]
                assert len(line)==len(newLine) and [h for h,(a,b) in enumerate(zip(line,newLine)) if a!=b]==[i]
                assert sha(line.encode())==records[k,seed]['text'] and sha(original[j,seed])==records[k,seed]['rgb']
                result=model.font.shape(newLine,16)
                assert np.array_equal(result,list(model.sample(newLine))[-1][1])
                new[j,seed]=model.palette[result]
                old=records[k,seed]['choices']
                assert old['style']==model.choices['style']
                n=sum(a!=b for a,b in zip(old['states'],model.choices['states']))
                meta.append(dict(prompt=k,seed=seed,source=line[i],target=newLine[i],index=i,input=sha(line.encode()),edit=sha(newLine.encode()),
                    changes=n,states=model.choices,original=sha(original[j,seed]),modified=sha(new[j,seed])))
            print(key,k,'verified',flush=True)
        pairs=[(k['input'],k['edit']) for k in meta]
        if checks is None:checks=pairs
        else:assert checks==pairs
        ref=dist(original,new)
        q=sha(new)
        level=int(sum(v['changes']==6 for v in meta))
        print(key,ref,'whole-region switches',level)
        np.save(out/(key+'.npy'),new)
        put(out/(key+'.json'),dict(font=proof['font'],digest=q,coarse=ref,allSix=level,cases=meta))
if __name__=='__main__':test()
