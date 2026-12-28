"""Check all 32 selectors for the stated prompts and stress the native sampler with image-free tapes."""
from bounds import *
def patterns():
    y,x=np.indices((64,96),dtype='u1')
    clock=np.stack([x*0,(x+y)&1,(x+y+1)&1,x%8,y%8,(x+y)%8,(x-y)%8,(7-x-y)%8])
    timing=clock.repeat(8,axis=0)
    u=np.broadcast_to((np.arange(64,dtype='u1')%8*4)[:,None,None],timing.shape)
    return timing,u
def run_all():
    p=OUT/'varpantry';n=Sampler(p,p,trace=False)
    m=model();reach=prepare(m,DRAW)
    t,u=patterns()
    data=[];native=[]
    for i,prompt in enumerate(ALL):
        q=raw_cache(i)
        cond=np.stack([n.select(prompt,j) for j in range(32)])
        assert np.array_equal(cond[:16],q['r'])
        sites,variable,bounds,rounds=envelope(cond,reach)
        for a in [16,31]:
            line0=n.text(prompt,a)
            z=list(n.sample(line0))[-1][0]
            rec,_,_=native_record(n,line0,8,z)
            native.append(dict(prompt=prompt,selector=a,seed=a,**rec))
        observed=list(replay(m,cond[0],t,u))[-1]
        union=np.concatenate([q['full'][0],observed])
        seen,seenBlocks=witness(union,(sites[0],variable[0],bounds[0],rounds))
        ref=decode(HISTMODE[cond[0]],BOOK)
        v=decode(observed,BOOK)
        score=(v!=ref).mean((1,2))*100
        k=int(score.argmax())
        for slot in sorted({0,63,k}):
            text=line(prompt,0,t[slot],u[slot])
            rec,_,_=native_record(n,text,8,observed[slot])
            native.append(dict(prompt=prompt,selector=0,pattern=slot,**rec))
        vals=100*(1-variable.mean((1,2)))
        data.append(dict(prompt=prompt,minimumLocked=float(vals.min()),meanLocked=float(vals.mean()),lockedByHeader=vals.tolist(),
            uniqueFields=count(cond),witnessedVariableHeader0=float(seen.mean()*100),coarseBlocksWitnessedHeader0=int(np.count_nonzero(seenBlocks>=24*64*3)),
            extremeSlot=k,extremeDeltaVsMode=float(score[k]),deltaByPattern=score.tolist(),
            extremeNewIsolatedColors=int(np.count_nonzero(artifacts(v[k])&~artifacts(ref))),
            header0TapesDistinct=count(v),fusedSHA=sha(cond.tobytes())))
        print(prompt,round(float(vals.mean()),3),round(float(seen.mean()*100),3),'stress',k,round(float(score[k]),4),flush=True)
    groups={}
    for name,rows in [('all',data),('handling',data[:3]),('legacy',data[3:])]:
        groups[name]={key:float(np.mean([v[key] for v in rows])) for key in ['meanLocked','witnessedVariableHeader0','extremeDeltaVsMode','extremeNewIsolatedColors']}
        groups[name]['minimumOverHeaders']=float(min(v['minimumLocked'] for v in rows))
    publish('extremes.json',dict(groups=groups,cases=data,native=native))
    print('All-header bounds',groups['all'],len(native),'additional native calls')
if __name__=='__main__':run_all()
