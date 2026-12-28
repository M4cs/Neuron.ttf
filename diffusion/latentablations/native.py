"""Cross-check free outputs in HarfBuzz, including all intermediate codes on a smaller panel."""
from common import np, CACHE, HERE, sha, save, load
from study import Captions, generate
from control import controls, METHODS
from check import decode
import uharfbuzz as hb
import argparse,time
def run(names,build=False):
    data=Captions()
    out={"inputs":data.manifest,"shaper":hb.version_string(),"models":{}}
    if len(names)!=len(METHODS) and (CACHE/"native.json").is_file():
        prev=load(CACHE/"native.json")
        assert prev["inputs"]==data.manifest and prev["shaper"]==hb.version_string()
        out.update(prev)
    names_for_trace=[0,1,2,3,4]
    for c in controls(names):
        if build:
            c.build()
        model=c.sampler()
        assert model.steps==c.steps and np.array_equal(model.draw,c.table[c.fit.remap])
        scores=generate(c,data.field,data.reveal,data.roll)
        assert len(scores)==len(data.lines)
        for i in names_for_trace:
            line=model.text(model.meta["prompts"][i],i)
            model.test(line)
        model.font.hb.set_variations({"PLAY":c.steps})
        elapsed=[]
        for line,codes in zip(data.lines,scores):
            buf=hb.Buffer()
            buf.add_str(line)
            buf.guess_segment_properties()
            t=time.perf_counter_ns()
            hb.shape(model.font.hb,buf)
            elapsed.append((time.perf_counter_ns()-t)*1e-6)
            run=np.fromiter((q.codepoint for q in buf.glyph_infos),np.int32)
            assert len(run)==4609 and run[-1]==model.meta["end"]
            assert np.array_equal(run[2:-1:3],model.symbols[codes.ravel()])
        dest=CACHE/(c.name+".u16")
        scores.astype("<u2").tofile(dest)
        row=out["models"][c.name]=dict(
            font=sha(model.font.path),bytes=model.font.path.stat().st_size,checkpoint=c.fit.digest,
            glyphs=model.meta["glyphs"],lookups=model.meta["lookups"],passes=model.meta["passes"],
            finalFrames=len(scores),finalTokens=scores.size,steps=c.steps,
            traceFrames=len(names_for_trace)*(c.steps+1),traceTokens=len(names_for_trace)*(c.steps+1)*1536,
            traceColors=len(names_for_trace)*(c.steps+1)*6144,
            outputs=sha(dest),medianMs=float(np.median(elapsed)),p95Ms=float(np.percentile(elapsed,95)))
        print(c.name, row["finalTokens"],"tokens verified",row["traceFrames"],"trace frames",
              round(row["medianMs"],2),"ms",flush=True)
        save(CACHE/"native.json",out)
    if set(out["models"])==set(METHODS):
        save(HERE/"native.json",out)
if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--build",action="store_true")
    cli.add_argument("names",nargs="*")
    args=cli.parse_args()
    run(args.names or list(METHODS),args.build)
