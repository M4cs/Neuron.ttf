"""Time real OpenType shaping, with optional paired comparison.

The case order alternates. Timings cover only hb.shape on warmed fonts.
The comparison checks the pixel glyph's actual RGB and x/y position as
well as the intermediate activation, noise and state at every location.
"""
from pathlib import Path
import json, sys, statistics as stats, time, argparse
import uharfbuzz as hb
import numpy as np
import hashlib
HOME=Path(__file__).resolve().parents[1]
cases=['a blue toad driving a car','a pink cat driving a blue car in the desert at night 0195',
       'a blue toad wearing a gold crown driving a red car','a yellow duck on a skateboard in the rain',
       'a cat wearing sunglasses on a surfboard','a castle at twilight','a raccoon playing guitar in a neon district',
       'a red panda riding a dragon','two robots wearing crowns in a palace']
class Bench:
    def __init__(self,model):
        path=HOME/model/'out'
        if not path.is_dir():path=Path(model)
        self.meta=json.loads((path/'Neuron.json').read_bytes())
        self.data=(path/'Neuron.ttf').read_bytes()
        self.sha=hashlib.sha256(self.data).hexdigest()
        self.font=hb.Font(hb.Face(self.data))
        self.noise=(path/'noise.txt').read_text().strip()
        self.rgb=np.zeros(65536,np.int64)
        for ink,gid in self.meta['colors'].items():self.rgb[gid]=int(ink[1:],16)
    def run(self,prompt,step):
        m=self.meta
        self.font.set_variations({'PLAY':step})
        b=hb.Buffer();b.add_str(prompt+'|'+self.noise);b.guess_segment_properties()
        t=time.perf_counter_ns()
        hb.shape(self.font,b)
        elapsed=(time.perf_counter_ns()-t)/1e6
        glyphs=np.fromiter((info.codepoint for info in b.glyph_infos),dtype=np.int64)
        placement=np.array([(p.x_offset,p.y_offset,p.x_advance) for p in b.glyph_positions],np.int64)
        assert len(glyphs)==8*m['w']*m['h']+2
        cells=glyphs[1:-1].reshape(-1,8)
        cells[:,2]=self.rgb[cells[:,2]]
        cells-=[m['noise'],m['x'][0],0,m['y'][0],m['cond'][0],m['center'],m['states'][0],m['position']]
        return round(elapsed,3),hashlib.sha256(cells.tobytes()+placement.tobytes()).digest()
def main(args):
    tests=[Bench(k) for k in args.models]
    steps=[0,8,16] if args.timeline else [16]
    results={}
    for test in tests:test.run(cases[0],16)
    for step in steps:
        series=[[] for _ in tests]
        for i,text in enumerate(cases):
            values=[]
            for j in (range(len(tests)) if i%2==0 else reversed(range(len(tests)))):
                ms,digest=tests[j].run(text,step)
                values.append(digest);series[j].append(ms)
            assert len(set(values))==1,(text,step)
        for key,test,ms in zip(args.models,tests,series):
            row=dict(sha256=test.sha,ms=ms,median=stats.median(ms))
            results.setdefault(key,{})[step]=row
            print(key,step,row['median'],'ms',ms,flush=True)
    if args.output:
        report=dict(harfbuzz=hb.version_string(),cases=cases,models=results)
        args.output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8',newline='\n')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('models',nargs='+')
    p.add_argument('--timeline',action='store_true')
    p.add_argument('--output',type=Path)
    main(p.parse_args())
