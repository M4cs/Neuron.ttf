"""Use only train controls. Diagnostic selector resubstitution, not an independent test set."""
from parts import *
def metrics(obs,pred,roles):
    def score(mask):return np.mean(obs[mask]==pred[mask])
    a=obs<16;b=pred<16
    return np.array([score(a),np.mean(a&b)/np.mean(a|b),score(roles==1),score(roles==2)])
def dry():
    m=Model()
    b=m.b
    result=[]
    for actor,action in b.pairs:
        f=Field(b,[(actor,action)])
        f.tree=m.tree
        indices=[i for i,q in enumerate(b.q) if q.actor==actor and q.action==action]
        local=[]
        for i in indices[0::10]:
            q=b.q[i]
            p,orig,votes=Model.probabilities(f,q,True)
            pred=p.argmax(axis=2).astype('u1')
            ok=metrics(b.idx[i],pred,b.roles[b.parts[i]])
            base=metrics(b.idx[i],orig,b.roles[b.parts[i]])
            use=np.mean((p.max(axis=2)>.97)[b.idx[i]<16])
            local.append(np.r_[ok,base[0],use])
        result+=local
        print(actor,action,np.round(np.mean(local,axis=0),4))
    print('average',np.round(np.mean(result,axis=0),4))
if __name__=='__main__':dry()
