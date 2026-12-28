"""Lower finite pair networks and run an independent numerical reverse loop."""
from base import (np,ROOT,OUT,HERE,POSE,BANK,SPLIT,inputs,training_labels,sha,load,load_npz,save,check,rankmap)
from pairfit import codebook,PairNet,NAMES
from denoise import lower
from check import Font,decode
from study import inputs as parse
import torch, subprocess, argparse
import uharfbuzz as hb

class Direction:
    @torch.no_grad()
    def __init__(self,name):
        self.name=name
        self.dir=OUT/name
        info=load(ROOT/(name+".json"))
        self.steps=T=info["steps"]
        assert T==8
        self.measure=info["weights"]
        check(ROOT/(name+".npz"),info["weights"])
        check(ROOT/"codes.npz",info["dictionary"])
        check(POSE/"training.npz",info["training"])
        self.weak=info["field"]=="weak"
        d=inputs(self.weak)
        self.remap=d["remap"]
        self.rank=rankmap(d["support"],d["counts"])
        self.tags,self.group,self.radix,self.k=codebook(info["method"])
        self.decoder=np.fromfile(BANK/"decoder.u8","uint8").reshape(2048,4)
        self.decoder=np.vstack([self.decoder,np.full((1,4),16,"uint8")])
        counts=d["counts"]
        k=self.k
        net=PairNet(counts,k).double().eval()
        hist=torch.tensor(counts,dtype=torch.float64)
        net.prior=(hist/hist.sum(1,keepdim=True)).log()
        weights=load_npz(ROOT/(name+".npz"))
        for key,param in net.named_parameters():
            param.copy_(torch.from_numpy(weights[key]))
        self.p=np.empty((len(counts),k*k,32),dtype="float64")
        self.table=np.empty(self.p.shape,dtype="<u2")
        slots=torch.arange(k*k)
        pair=torch.stack([slots%k,slots//k],1)
        support=torch.from_numpy(d["support"].astype("int64"))
        for chunk in torch.arange(len(counts)).split(32):
            r=chunk.repeat_interleave(k*k)
            score=net(r,pair.repeat(len(chunk),1))
            self.p[chunk.numpy()]=score.softmax(1).numpy().reshape(-1,k*k,32)
            quant=lower((score/.45).softmax(1),support[r])
            self.table[chunk.numpy()]=quant.reshape(-1,k*k,32)
    def compile(self):
        self.dir.mkdir(parents=True,exist_ok=True)
        trials=self.dir/"transition.u16"
        self.table.tofile(trials)
        save(self.dir/"pairs.json",dict(model=self.name,tags=self.tags.tolist(),groups=self.group.tolist(),
            remap=self.remap.tolist(),experts=len(self.table),D=self.k,radix=self.radix,
            bins=32,steps=self.steps,temperature=.45,transition=sha(trials)))
        subprocess.run(["node","--max-old-space-size=4500","context.mjs",str(BANK),str(SPLIT),str(self.dir)],
                       cwd=ROOT,check=True)
    def paircode(self,a,b,c,d):
        # Cast to uint16 before multiplication so all legal pair sizes are safe.
        h=self.group[0,a+self.radix*b].astype("uint16")
        v=self.group[1,c+self.radix*d].astype("uint16")
        return h+self.k*v
    def run(self,f,t,q,trace=False):
        r=self.remap[f]
        step=t*self.steps//32
        z=np.full(r.shape,2048,dtype="uint16")
        if trace:
            yield z.copy()
        for time in range(self.steps):
            i,j,k=np.where(step==time)
            b=np.pad(z,[(0,0),(1,1),(1,1)],constant_values=2048)
            code=self.paircode(self.tags[0,b[i,j+1,k]],self.tags[1,b[i,j+1,k+2]],
                               self.tags[2,b[i,j,k+1]],self.tags[3,b[i,j+2,k+1]])
            z[i,j,k]=self.table[r[i,j,k],code,q[i,j,k]]
            if trace:
                yield z.copy()
        if not trace:
            yield z
    def generate(self,f,t,q):
        return next(self.run(f,t,q))
    def check(self,parser,lines,font):
        data=parse(parser,lines)
        trace=hb.Font(hb.Face((self.dir/"LatentTrace.ttf").read_bytes()))
        symbols=np.array(font.meta["symbols"])
        for stage,states in enumerate(self.run(*data,trace=True)):
            trace.set_variations({"PLAY":stage})
            for line,z in zip(lines,states):
                buf=hb.Buffer()
                buf.add_str(line)
                buf.guess_segment_properties()
                hb.shape(trace,buf)
                ids=np.fromiter((v.codepoint for v in buf.glyph_infos),"int32")
                assert len(ids)==1537 and ids[-1]==font.meta["end"],(stage,ids.shape)
                fail=np.where(ids[:-1]!=symbols[z.ravel()])[0]
                assert not len(fail),(self.name,stage,line[:55],len(fail),fail[:5])
                font.test(line,decode(z,self.decoder),stage)
if __name__=="__main__":
    from infer import Sampler
    cli=argparse.ArgumentParser()
    cli.add_argument("name",choices=NAMES)
    args=cli.parse_args()
    c=Direction(args.name)
    c.compile()
    parser=Sampler(BANK,SPLIT,False,False)
    font=Font(c.dir/"Latent.ttf")
    c.check(parser,[parser.text("a purple winged fox",7)],font)
    print("All stages exact",flush=True)
