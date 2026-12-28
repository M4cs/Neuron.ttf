"""Check all caption classes, every reverse stage on a panel and all held-out caption outputs."""
from core import np,ROOT,OUT,MODES,save,load,check,sha,HERE
from program import Controller,hb
from study import Captions
import hashlib,time

def verify():
    m=Controller(True)
    data=Captions()
    assert data.manifest==load(HERE/"native.json")["inputs"]
    rng=np.random.default_rng(863562)
    seeds=rng.integers(0,2**31,size=len(data.prompts))
    out=dict(inputs=data.manifest,font=sha(OUT/"Plan.ttf"),trace=sha(OUT/"PlanTrace.ttf"),
      selector=sha(OUT/"Selector.ttf"),shaper=hb.version_string(),bytes=(OUT/"Plan.ttf").stat().st_size,
      glyphs=m.meta["glyphs"],lookups=m.meta["lookups"],passes=m.meta["passes"],modes={})
    for mode,(locked,eyes) in MODES.items():
        count=0
        for sub in m.bank.subjects:
            for env in m.bank.settings:
                caption=sub["phrase"]+" "+env["phrase"]
                for seed in (0,5,12,27):
                    a,x,b,h=m.select_test(caption,mode,m.digits(seed))
                    r=m.bank.actor[a]
                    assert r["actor"]==sub["actor"] and r["action"]==sub["action"]
                    assert sub["color"] is None or r["color"]==sub["color"]
                    assert (m.bank.world[b]["action"],m.bank.world[b]["setting"],m.bank.world[b]["light"])==(
                        sub["action"],env["setting"],env["light"])
                    assert not locked or (x==3 and b%4==0 and not m.bank.right[a])
                    assert bool(h)==eyes
                    count+=1
        examples=[m.text(prompt,seed,mode) for seed,prompt in enumerate(m.meta["prompts"])]
        m.prove(examples)
        lines=[m.text(prompt,int(seed),mode) for prompt,seed in zip(data.prompts,seeds)]
        assert all(a.split("|")[1][7:]==b.split("|")[1][1:] for a,b in zip(lines,data.lines))
        plans,codes,images=m.sample(lines)
        elapsed=[]
        symbols=np.array(m.meta["symbols"])
        m.font.hb.set_variations({"PLAY":8})
        for line,tokens in zip(lines,codes):
            buf=hb.Buffer()
            buf.add_str(line)
            buf.guess_segment_properties()
            t0=time.perf_counter_ns()
            hb.shape(m.font.hb,buf)
            elapsed.append((time.perf_counter_ns()-t0)/1e6)
            ids=np.fromiter((x.codepoint for x in buf.glyph_infos),"int32")
            assert len(ids)==4609 and np.array_equal(ids[2:-1:3],symbols[tokens.ravel()])
        path=OUT/(mode+".npz")
        np.savez_compressed(path,plans=plans,codes=codes,images=images)
        row=out["modes"][mode]=dict(selector=count,stages=len(examples)*9,traceCodes=len(examples)*9*1536,
            stageColors=len(examples)*9*6144,finals=len(codes),finalCodes=codes.size,output=sha(path),
            strings=hashlib.sha256("\n".join(lines).encode()).hexdigest(),medianMs=float(np.median(elapsed)),
            p95Ms=float(np.percentile(elapsed,95)))
        print(mode,count,round(row["medianMs"],2),"ms",flush=True)
    save(ROOT/"verification.json",out)
if __name__=="__main__":
    verify()
