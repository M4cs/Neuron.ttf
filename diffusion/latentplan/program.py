"""Independent numerical reference for the conditional planner and eight native reverse passes."""
from core import np,ROOT,OUT,BANK,SPLIT,MODES,load_npz,load,sha,check,Bank
from check import Font,decode
from infer import Sampler
from codec import rebuild
import hashlib
import uharfbuzz as hb

class Controller:
    def __init__(self,fonts=False):
        self.bank=b=Bank()
        spec=load(ROOT/"planner.json")
        check(ROOT/"decisions.npz",spec["decisions"])
        check(ROOT/"heads.npz",spec["heads"])
        self.d=load_npz(ROOT/"decisions.npz")
        self.book=load_npz(ROOT/"heads.npz")
        self.variants=self.book["head"]
        self.meta=load(OUT/"Plan.json")
        self.alphabet=self.meta["alphabet"]
        self.n=1536
        self.rng=Sampler.text
        self.groups=np.r_[np.array(b.dict["classes"],dtype="uint8"),np.uint8(0)]
        self.draw=np.fromfile(SPLIT/"transition.u16",dtype="<u2").reshape(-1,81,32)
        self.decoder=np.vstack([np.fromfile(BANK/"decoder.u8","uint8").reshape(2048,4),np.full((1,4),16,"uint8")])
        if fonts:
            self.font=Font(OUT/"Plan.ttf")
            assert np.array_equal(self.font.book,self.decoder)
            self.selector=hb.Font(hb.Face((OUT/"Selector.ttf").read_bytes()))
            self.trace=hb.Font(hb.Face((OUT/"PlanTrace.ttf").read_bytes()))
    def digits(self,seed):
        data=hashlib.shake_256(("Neuron plan v1 / "+str(seed)).encode()).digest(6)
        return "".join(self.alphabet[b&31] for b in data)
    def text(self,prompt,seed,mode="A",local=None):
        tape=self.rng(self,prompt,seed if local is None else local).split("|")[1][1:]
        return prompt+"|"+mode+self.digits(seed)+tape
    def decide(self,caption,mode,digits):
        h,env=self.bank.parse(caption)
        fix,head=MODES[mode]
        p,q,r,t,u,v=[self.alphabet.index(ch) for ch in digits]
        d=self.d
        design=d["design"][h,p]
        slot=d["slot"][design,q+32*fix]
        a=d["tint"][slot,r]
        x=d["shift"][slot,t+32*fix]
        b=d["camera"][env,224 if fix else 32*x+u]
        k=d["head"][a,v+32*(not head)]
        return int(a),int(x),int(b),int(k)
    def read(self,line):
        caption,noise=line[:-1].split("|")
        assert line.endswith(".") and len(noise)==3079
        selection=self.decide(caption,noise[0],noise[1:7])
        arr=np.fromiter((self.alphabet.index(ch) for ch in noise[7:]),"int16").reshape(32,48,2)
        return selection,arr[...,0]//4,arr[...,1]
    def actorfield(self,a,x,k):
        original=self.bank.actors[a]
        if k:
            slot,left,top=self.d["maps"][k]
            assert np.array_equal([left,top],self.book["origin"][a])
            alt=self.variants[a,slot]
            original=original.copy()
            original[top:top+alt.shape[0],left:left+alt.shape[1]]=alt
        dx=x-3
        if dx:
            shifted=np.full_like(original,self.bank.dict["R"])
            first=max(0,dx)
            last=min(48,48+dx)
            shifted[:,first:last]=original[:,first-dx:last-dx]
            original=shifted
        return original
    def fuse(self,a,b):
        n=self.bank.dict["R"]
        r=a.copy()
        use=r>=n
        r[use]=self.bank.fusion[b[use],r[use]-n]
        return r
    def field(self,plan):
        a,x,b,k=plan
        return self.fuse(self.actorfield(a,x,k),self.bank.worlds[b])
    def trajectory(self,plans,times,roll):
        r=np.stack([self.field(v) for v in plans])
        z=np.full_like(r,2048)
        yield z.copy()
        for t in range(8):
            b=np.pad(self.groups[z],[(0,0),(1,1),(1,1)])
            ctx=b[:,1:-1,:-2]+3*b[:,1:-1,2:]+9*b[:,:-2,1:-1]+27*b[:,2:,1:-1]
            pos=times==t
            z[pos]=self.draw[r[pos],ctx[pos],roll[pos]]
            yield z.copy()
    def sample(self,lines):
        results=[self.read(line) for line in lines]
        plans,t,q=map(np.stack,zip(*results))
        for z in self.trajectory(plans,t,q):
            pass
        return plans,z,rebuild(z,self.decoder)
    def select_test(self,prompt,mode,digits):
        expected=self.decide(prompt,mode,digits)
        line=prompt+"|"+mode+digits+"."
        buf=hb.Buffer()
        buf.add_str(line)
        buf.guess_segment_properties()
        hb.shape(self.selector,buf)
        out=[x.codepoint for x in buf.glyph_infos]
        goal=[v+entry[0] for v,entry in zip(expected,self.meta["headers"])]+[self.meta["end"]]
        assert out==goal,(line,out,goal)
        return expected
    def prove(self,lines):
        plans,t,q=map(np.stack,zip(*(self.read(line) for line in lines)))
        symbols=np.array(self.meta["symbols"])
        for i,z in enumerate(self.trajectory(plans,t,q)):
            self.trace.set_variations({"PLAY":i})
            for line,tokens in zip(lines,z):
                buf=hb.Buffer()
                buf.add_str(line)
                buf.guess_segment_properties()
                hb.shape(self.trace,buf)
                ids=np.fromiter((x.codepoint for x in buf.glyph_infos),"int32")
                assert len(ids)==1537 and ids[-1]==self.meta["end"],(line[:70],i,len(ids),ids[:12])
                fail=np.where(ids[:-1]!=symbols[tokens.ravel()])[0]
                assert not len(fail),(i,line[:65],len(fail),fail[:16])
                self.font.test(line,decode(tokens,self.decoder),i)
        return z

if __name__=="__main__":
    model=Controller(True)
    caption="a purple winged fox"
    lines=[]
    for mode in MODES:
        for seed in [1,2,7]:
            print(mode,seed,model.select_test(caption,mode,model.digits(seed)),flush=True)
            lines.append(model.text(caption,seed,mode))
    model.prove(lines)
    print(len(lines)*9,"full stages exact")
