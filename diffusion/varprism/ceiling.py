"""Single-token RGB oracle diagnostic on reserved TRAIN groups, no weights exported."""
from prism import *
from fit import scores,layers

def main():
    dst=TRAIN/'large'
    lock=read(dst/'locked.json')
    p=dst/'ceiling.json'
    if p.exists():raise FileExistsError(p)
    path=TRAIN/'large-stat.npz'
    assert digest(path)==lock['stats']
    _,_,pal=loadcode()
    with np.load(path)as d:c,t,q=[d[k][1].sum(0)for k in ['n','total','sq']]
    field=t/np.maximum(c,1)[:,None,None]
    table=cKDTree(pal).query(field.reshape(-1,3),workers=1)[1].reshape(K,16)
    result=dict(scope='Diagnostic conditional mean on TRAIN calibration answers. Single guess per token. No fit or export.',stats=lock['stats'],sites=int(c.sum()),distinct=int(np.count_nonzero(c)),
                rgb=scores(field,(c,t,q)),palette=scores(pal[table],(c,t,q)),layers=layers(table))
    print(result)
    put(p,result)
if __name__=='__main__':main()
