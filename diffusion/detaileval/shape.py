"""Shape both frozen OpenType fonts on a fixed bank of public prompt strings."""
from pathlib import Path
import sys, hashlib, json, statistics, time
import numpy as np
import uharfbuzz as hb

ROOT=Path(__file__).resolve().parent
LAT=ROOT.parent/'latent'
sys.path.insert(0,str(LAT))
from infer import Sampler

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def dump(name,o):
    (ROOT/name).write_bytes((json.dumps(o,sort_keys=True,indent=2)+'\n').encode())
def main():
    # The experiment uses every supported phrase in public order. The seed
    # and the phrase are the only inputs to the shaper. Labels, plans and
    # reference rows are never appended to the text.
    out=[]; images=[]; files={}
    for variant in ('fit','transfer'):
        study=LAT/'design'/variant
        folder=study/'pose'
        m=Sampler(study/'b2k2048',folder,trace=False)
        prompts=m.meta['prompts']
        plans=json.loads((folder/'plans.json').read_bytes())
        assert len(prompts)==12 and m.steps==8
        for file in [folder/'Latent.ttf',folder/'Latent.json',folder/'prior.json',folder/'plans.json',study/'inputs.json',study/'b2k2048/codec.json',study/'b2k2048/decoder.u8']:
            files[str(file.relative_to(LAT).as_posix())]=sha(file)
        for index,prompt in enumerate(prompts):
            for seed in range(32):
                text=m.text(prompt,seed)
                # Extract visible pixels from the actual font's COLR, GSUB
                # and GPOS data, then compare against the numerical model.
                visible=m.font.shape(text,8)
                assert visible.shape==(64,96) and visible.max()<16
                final=list(m.sample(text))[-1][1]
                assert np.array_equal(visible,final)
                plan_id=m.prior['root'][index][seed]
                plan=plans[plan_id]
                assert plan['prompt']==index and plan_id==index*16+seed%16
                out.append(dict(index=index,prompt=prompt,seed=seed,plan=plan_id,
                                attributes=plan['attributes'],reversed=plan['reversed'],
                                font=variant,text_sha256=hashlib.sha256(text.encode()).hexdigest(),
                                visible_sha256=hashlib.sha256(visible.tobytes()).hexdigest()))
                images.append(visible)
            print(variant,index,'shaped 32 seeds, median',round(statistics.median(m.font.times),2),'ms',flush=True)
    assert [r['text_sha256'] for r in out[:384]]==[r['text_sha256'] for r in out[384:]]
    np.stack(images).tofile(ROOT/'shaped.u8')
    (ROOT/'shaped.jsonl').write_bytes((''.join(json.dumps(r,sort_keys=True)+'\n' for r in out)).encode())
    dump('shape.json',dict(files=files,seed_min=0,seed_max=31,shape=[len(out),64,96],
             hashes={name:sha(ROOT/name) for name in ('shaped.u8','shaped.jsonl')},
             harfbuzz=hb.version_string(),uharfbuzz=hb.__version__,numpy=np.__version__,
             authentic_pairs=384,distinct_plans_per_prompt=16,reference_pixel_mismatch=0))
if __name__=='__main__': main()
