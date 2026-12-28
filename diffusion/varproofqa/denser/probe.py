"""Hold out tapes and check two headers. Reordering quantiles is a numerical intervention."""
from sensitivity import *
TEST=get(HERE/'probe.json')
def extra_tables():
    d=OUT/'varpantry'
    pars={k:v.astype('f8') for k,v in packed(d/'weights.npz').items()}
    counts=HIST['counts'].astype('f8')
    with np.errstate(divide='ignore'):
        base=np.log(counts/counts.sum(-1,keepdims=True))
    h=np.arange(81)[:,None]//(3**np.arange(4))%3
    c=np.eye(3)[h].reshape(81,12)
    g16=np.empty_like(DRAW)
    for a in range(0,len(base),32):
        rows=np.arange(a,a+32).repeat(81)
        x=np.column_stack((pars['r.weight'][rows],np.tile(c,(32,1))))
        for b in [0,2,4]:
            x=x@pars[f'net.{b}.weight'].T+pars[f'net.{b}.bias']
            if b<4:x=x/(1.+np.exp(-x))
        empty=x[::81].repeat(81,0)
        g16[a:a+32]=inverse(base[rows]+x+.6*(x-empty),HIST['support'][rows],.48,8).reshape(32,81,32)
    return g16
def latent_order(z):
    light=PAL[BOOK].astype('i4').sum(1)@np.array([299,587,114])
    ranks=np.argsort(light[z[:,:,::4]],axis=-1,kind='stable')
    codes=np.take_along_axis(z[:,:,::4],ranks,axis=2)
    out=codes.repeat(4,axis=-1)
    assert np.array_equal(np.sort(z,-1),np.sort(out,-1))
    return out
def offset(u):
    out=[]
    for k,x in enumerate(u):
        py=(3*k+2)%8;px=(5*k+3+k//8)%8
        base=np.roll(x,(-py,-px),axis=(0,1))
        patch=repeat_blocks(base,8)
        out.append(np.roll(patch,(py,px),axis=(0,1)))
    return np.stack(out)
def evaluate():
    m=model()
    trained=tables()['guided']
    options={'base':DRAW,'offset8':DRAW,'g160':extra_tables(),'guided':trained,'guidedOffset':trained,'lumaOffset':latent_order(trained)}
    assert list(options)==TEST['variants']
    # Only the unmodified font is shaped. Retuned tables never enter the native path.
    base=OUT/'varpantry';n=Sampler(base,base,trace=False)
    byName={k:[] for k in options}
    probes=[]
    for i,prompt in enumerate(ALL):
        original=raw_cache(i)
        raw=[n.text(prompt,k) for k in TEST['seeds']]
        chars=np.array([[n.alphabet.index(k) for k in v.split('|')[1][1:-1]] for v in raw],dtype='u1').reshape(N,64,96,2)
        timing=chars[...,0]//4;roll=chars[...,1]
        for h in TEST['selectors']:
            q={'r':original['r'][h:h+1],'actor':original['actor'][h:h+1],
               'objectMask':original['objectMask'][h:h+1],'timing':timing,'roll':roll}
            q['full']=list(replay(m,q['r'][0],timing,roll))[-1][None]
            for name,lookup in options.items():
                local=dict(q)
                if 'offset' in name.lower():local['roll']=offset(roll)
                z,result=row(m,local,name,lookup)
                byName[name].append(dict(prompt=prompt,selector=h,**result))
                if name in ('base','offset8') and i in (0,1,2,5):
                    j=7;line=mixed(altered(raw[j],timing[j],local['roll'][j],n.alphabet),h,n.alphabet)
                    rec,_,_=native_record(n,line,8,z[j])
                    probes.append(dict(prompt=prompt,tape=TEST['seeds'][j],selector=h,variant=name,**rec))
        print('Finished both unseen tape trials',i,flush=True)
    result={}
    for name,rows in byName.items():
        info={key:average(t) for key,t in [('all',rows),('handling',rows[:6]),('legacy',rows[6:]),('selector0',rows[::2]),('selector11',rows[1::2])]}
        result[name]=dict(tableSHA=sha(options[name].tobytes()),cases=rows,groups=info)
        d=info['all']
        print(name,*[round(d[k],5) for k in ('pixels','strongCells','meanLargestCluster','extraIsolatedColors','modeEdgeF1')],flush=True)
    publish('probe-results.json',dict(results=result,native=probes))
if __name__=='__main__':evaluate()
