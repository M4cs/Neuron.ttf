"""Separate structural roots, reveal order, and sampling quantiles at a fixed camera."""
from common import np, HERE, BANK, SPLIT, load, save
from study import generate, inputs
from infer import Sampler
from codec import rebuild
from control import controls, METHODS
from probe import reload
from quality import iou,edge_f1

def panel(m):
    lines=[]
    prompts=m.meta["prompts"]
    # Roots 0..9 share the non-mirrored camera and the same sky. First digit selects the root.
    for text in prompts:
        for condition in ("all","root","local","order","roll"):
            digits=[m.text(text,s).split("|")[1][:-1] for s in range(10)]
            for tape in digits:
                d=list(digits[0])
                if condition in ("all","root"):
                    d[0]=tape[0]
                if condition in ("all","local","order"):
                    d[1::2]=tape[1::2]
                if condition in ("all","local","roll"):
                    d[2::2]=tape[2::2]
                lines.append(text+"|"+"".join(d)+".")
    return lines,["all","root","local","order","roll"]

def pairwise(x,p):
    pool=x.reshape(len(x),8,8,12,8).transpose(0,1,3,2,4).reshape(len(x),96,64)
    dominant=np.stack([(pool==k).sum(2) for k in range(16)]).argmax(0)
    a,b=np.triu_indices(len(x),k=1)
    return dict(pixel=float((x[a]!=x[b]).mean()),mode8=float((dominant[a]!=dominant[b]).mean()),
                silhouette=float(1-iou(p[a]>0,p[b]>0).mean()),unique=int(len({v.tobytes() for v in x})))

def run():
    m=Sampler(BANK,SPLIT,False,False)
    lines,conditions=panel(m)
    prompts=m.meta["prompts"]
    f,t,q=inputs(m,lines)
    net=reload()
    decoder=np.fromfile(BANK/"decoder.u8","uint8").reshape(2048,4)
    out={"prompts":prompts,"seeds":list(range(10)),"conditions":conditions,"models":{},"paired":{}}
    for c in controls(list(METHODS)):
        generated=generate(c,f,t,q)
        x=rebuild(generated,decoder)
        # One varied tape per condition checked in native OpenType for each control.
        model=c.sampler()
        for i in range(9,len(lines),10):
            model.font.test(lines[i],x[i],c.steps)
        pred=net.predict(x)[1]
        row=out["models"][c.name]={}
        for j,key in enumerate(conditions):
            cells=[]
            for i in range(len(prompts)):
                k=(i*len(conditions)+j)*10
                cells.append(pairwise(x[k:k+10],pred[k:k+10]))
            row[key]=dict(byPrompt=cells,mean={label:float(np.mean([v[label] for v in cells])) for label in cells[0]})
            if c.independent and key=="order":
                assert row[key]["mean"]["pixel"]==0
        print(c.name,[round(row[key]["mean"]["pixel"]*100,2) for key in conditions],
                     [round(row[key]["mean"]["silhouette"]*100,2) for key in conditions],flush=True)
    from common import CACHE,check
    native=load(HERE/"native.json")
    def free(name):
        dest=CACHE/(name+".u16")
        check(dest,native["models"][name]["outputs"])
        return rebuild(np.fromfile(dest,"<u2").reshape(-1,32,48),decoder)
    for a,b in [("full","mode"),("full","masked"),("full","independent"),("weakFull","weakIndependent"),
                ("cpu32","cpu8"),("cpu32","cpu8at32"),("cpu8at32","cpu8")]:
        left,right=free(a),free(b)
        out["paired"][a+"-"+b]=dict(pixelChange=float((left!=right).mean()),
                edgeF1=float(edge_f1(left,right).mean()),images=len(left))
    save(HERE/"diversity.json",out)
if __name__=="__main__":
    run()
