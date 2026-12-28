"""Check every quantile row independently and audit which spatial evidence reaches the font."""
from core import np,ROOT,OUT,Bank,load_npz,load,check,sha,save
import base64,hashlib
def check_all():
    b=Bank()
    spec=load(ROOT/"planner.json")
    for key,file in [("heads","heads.npz"),("decisions","decisions.npz"),("planner","planner.npz")]:
        check(ROOT/file,spec[key])
    p=load_npz(ROOT/"planner.npz")
    d=load_npz(ROOT/"decisions.npz")
    h=load_npz(ROOT/"heads.npz")
    q=(np.arange(32)+.5)/32
    def quantize(prob):
        a=prob.reshape(-1,prob.shape[-1])
        assert np.allclose(a.sum(1),1.) and a.min()>=0
        return np.stack([np.searchsorted(v.cumsum(),q,side="left") for v in a]).reshape(*prob.shape[:-1],32)
    count=0
    for key,prob in p.items():
        r=quantize(prob)
        count+=r.size
        if key=="design":
            assert np.array_equal(d[key],r+np.arange(108)[:,None]*4)
        elif key=="slot":
            slots=d[key].reshape(432,2,32).transpose(1,0,2)
            assert np.array_equal(slots%16,r)
            assert np.array_equal(slots//16,np.broadcast_to(np.arange(432)[None,:,None]//4,slots.shape))
            assert np.all(r[1]<10)
        elif key=="tint":
            assert np.array_equal(d[key]//16%9,r+1)
            assert (d[key]%16==np.arange(1728)[:,None]%16).all()
            assert (d[key]//144==np.arange(1728)[:,None]//144).all()
        elif key=="shift":
            assert np.array_equal(d[key][:,:32],r) and (d[key][:,32:]==3).all()
        elif key=="camera":
            assert np.array_equal(d[key][:,:224]%4,r.reshape(64,-1))
            assert (d[key]//4==np.arange(64)[:,None]).all()
            assert (d[key][:,224]%4==0).all()
        elif key=="head":
            active=d[key][:,:32]
            assert np.array_equal(d["maps"][active,0],r)
            assert np.all(d["maps"][active,1:]==h["origin"][:,None])
            assert (d[key][:,32:]==0).all()
    active=np.flatnonzero(np.arange(1728)//16%9!=0)
    identical=0
    for i in active:
        x,y=h["origin"][i]
        which=np.flatnonzero(np.all(h["delta"][i]==h["old"][i],axis=1))
        if len(which):
            assert np.array_equal(h["head"][i,which[0]],b.actors[i,y:y+24,x:x+24])
            identical+=1
    f=OUT/"portable/Neuron-Pose-Lab.html"
    page=f.read_text("utf8")
    embedded=base64.b64decode(page.split("data:font/woff2;base64,")[1].split('"')[0],validate=True)
    assert hashlib.sha256(embedded).hexdigest()==load(ROOT/"compression.json")["woff2"]
    check(f,load(ROOT/"studio.json")["page"])
    assert not any(v in page for v in ("<script","<img","<canvas","<iframe","http:","https:","file:"))
    result=dict(entries=count,exactPriorMatches=identical,embeddedBytes=len(embedded),standalone=sha(f))
    save(ROOT/"audit.json",result)
    print(result)
if __name__=="__main__":
    check_all()
