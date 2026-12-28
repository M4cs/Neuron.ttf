"""Run a frozen directional model through the same 847 caption, 3,319 target protocol."""
from base import (np,ROOT,OUT,HERE,CACHE,SPLIT,BANK,sha,save,load,check)
from model import Direction
from pairfit import NAMES
from records import truth_codes
from study import Captions,inputs
from diversity import panel,pairwise
from probe import reload,labels,human_mask
from quality import measurements
from check import Font
from codec import rebuild
import uharfbuzz as hb
import argparse,time

def measured(c,data,font):
    codes=c.generate(data.field,data.reveal,data.roll)
    featured=[data.parser.text(p,i) for i,p in enumerate(data.parser.meta["prompts"][:5])]
    c.check(data.parser,featured,font)
    font.hb.set_variations({"PLAY":c.steps})
    elapsed=[]
    symbols=np.array(font.meta["symbols"])
    for line,z in zip(data.lines,codes):
        buf=hb.Buffer()
        buf.add_str(line)
        buf.guess_segment_properties()
        started=time.perf_counter_ns()
        hb.shape(font.hb,buf)
        elapsed.append((time.perf_counter_ns()-started)/1e6)
        ids=np.fromiter((g.codepoint for g in buf.glyph_infos),"int32")
        assert len(ids)==4609 and ids[-1]==font.meta["end"]
        assert np.array_equal(ids[2:-1:3],symbols[z.ravel()])
    output=c.dir/"free.u16"
    codes.astype("<u2").tofile(output)
    summary=dict(font=sha(font.path),trace=sha(c.dir/"LatentTrace.ttf"),shaper=hb.version_string(),
       bytes=font.path.stat().st_size,glyphs=font.meta["glyphs"],lookups=font.meta["lookups"],passes=font.meta["passes"],
       finalFrames=len(codes),finalTokens=codes.size,traceFrames=len(featured)*(c.steps+1),
       medianMs=float(np.median(elapsed)),p95Ms=float(np.percentile(elapsed,95)),
       transition=sha(c.dir/"transition.u16"),choices=c.table.size,outputs=sha(output))
    return rebuild(codes,c.decoder),summary

def condition(c,data,z,free=None):
    def section(start):
        sl=slice(start,start+64)
        ids=data.index[sl]
        r=c.remap[data.field[ids]]
        y=z[sl]
        neighbors=y if free is None else free[ids]
        b=np.pad(neighbors,[(0,0),(1,1),(1,1)],constant_values=2048)
        t=np.pad(data.reveal[ids]*c.steps//32,[(0,0),(1,1),(1,1)],constant_values=c.steps)
        here=t[:,1:-1,1:-1]
        pos=[(slice(None),slice(1,-1),slice(None,-2)),(slice(None),slice(1,-1),slice(2,None)),
             (slice(None),slice(None,-2),slice(1,-1)),(slice(None),slice(2,None),slice(1,-1))]
        tags=[c.tags[j,b[u]]*(t[u]<here) for j,u in enumerate(pos)]
        ctx=c.paircode(*tags)
        address=c.rank[r,y]
        valid=address>=0
        p=c.p[r,ctx,address]*valid
        assert np.array_equal(p>0,valid)
        q=(c.table[r,ctx]==y[...,None]).mean(-1)
        return np.column_stack([v.mean((1,2)) for v in (valid,p>0,-np.log(.99*p+.01/2048),
            -np.log(np.where(valid,p,1)),q>0,-np.log(.99*q+.01/2048),c.table[r,ctx,15]==y)])
    raw=np.concatenate([section(i) for i in range(0,len(z),64)])
    out={}
    for key,subset in data.subsets():
        retained,_,loss,safe,draws,q,mid=raw[subset].mean(0)
        out[key]=dict(retained=float(retained),floatNllRetained=float(safe/retained),
           floatNllWithFloor=float(loss),drawCoverage=float(draws),drawNllWithFloor=float(q),medianDrawHit=float(mid))
    return out,raw
def varied(c,data,font,probe):
    lines,conditions=panel(data.parser)
    samples=c.generate(*inputs(data.parser,lines))
    images=rebuild(samples,c.decoder)
    for i in range(9,len(lines),10):
        font.test(lines[i],images[i],c.steps)
    masks=probe.predict(images)[1]
    out={}
    for j,key in enumerate(conditions):
        cells=[]
        for i in range(len(data.parser.meta["prompts"])):
            k=(i*len(conditions)+j)*10
            cells.append(pairwise(images[k:k+10],masks[k:k+10]))
        out[key]={label:float(np.mean([v[label] for v in cells])) for label in cells[0]}
    return out

def run(names):
    data=Captions()
    assert data.manifest==load(HERE/"native.json")["inputs"]
    for f,expected in load(SPLIT/"lock.json").items():
        check(SPLIT/f,expected)
    check(HERE/"probe.npz",load(HERE/"quality.json")["probe"])
    probe=reload()
    palette=np.array(load(BANK/"codec.json")["palette"],dtype="uint8")
    target=None
    for name in names:
        assert name in NAMES
        c=Direction(name)
        c.compile()
        font=Font(c.dir/"Latent.ttf")
        x,native=measured(c,data,font)
        result=dict(name=name,inputs=data.manifest,checkpoint=c.measure,native=native)
        # All free strings are fixed and verified before looking at any reference.
        if target is None:
            target=truth_codes(data.original,data.images,data.test)
        result["conditional"],raw=condition(c,data,target)
        detected,segmented=probe.predict(x)
        cls,mask=detected[data.index],segmented[data.index]
        quality=measurements(x[data.index],data.images[data.test],cls,mask,labels(data.rows),
                             human_mask(data.masks[data.test]),palette)
        np.savez_compressed(c.dir/"rows.npz",conditional=raw,**quality)
        result["free"]={key:{k:float(v[ix].mean()) for k,v in quality.items()} for key,ix in data.subsets()}
        result["diversity"]=varied(c,data,font,probe)
        a,b=result["conditional"]["all"],result["free"]["all"]
        print(name,"retained and quantized loss",round(a["floatNllRetained"],5),round(a["drawNllWithFloor"],5),
              "free all, seams, edge, isolated, mae, ssim, shape ms",
              [round(b[k],5) for k in ["allTop1","gridExcess","edgeF1","isolated","mae","ssim8"]],
              round(native["medianMs"],2),flush=True)
        save(ROOT/(name+"-metrics.json"),result)
        del c,font
if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("names",nargs="*")
    run(cli.parse_args().names or NAMES)
