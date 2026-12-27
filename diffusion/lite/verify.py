"""Check every in-font activation, random draw, state, color glyph and
placement against an independently implemented numerical reference."""
from reference import *
import sys,statistics,time,hashlib,uharfbuzz as hb
meta=json.loads((root/'Neuron.json').read_bytes())
voc=json.loads((root/'vocab.json').read_bytes())
binary=(root/'Neuron.ttf').read_bytes()
font=hb.Font(hb.Face(binary))
em=font.face.upem
speeds=[]
def read(text,step=None):
    buf=hb.Buffer()
    font.set_variations({} if step is None else {'PLAY':step})
    buf.add_str(text);buf.guess_segment_properties()
    at=time.perf_counter()
    hb.shape(font,buf)
    speeds.append((time.perf_counter()-at)*1000.)
    ids=np.fromiter((g.codepoint for g in buf.glyph_infos),dtype='int32')
    assert len(ids)==8*N+2 and ids[0]==meta['head'] and ids[-1]==2,(text[:70],len(ids),ids[:20],ids[-10:])
    pos=np.array([(q.x_offset,q.y_offset,q.x_advance) for q in buf.glyph_positions],np.int32)
    assert pos[:,2].sum()==W*(em//H) and not pos[:-1,2].any()
    where=pos[7:-1:8,:2]
    assert np.array_equal(where,np.stack([p%W,-(p//W)],1)*(em//H))
    return ids[1:-1].reshape(-1,8)
def compare(phrase,o=0,s=0,style=None,key=5218,noise=tape,allsteps=False):
    if isinstance(o,str):o=m['subjects'].index(o)
    if isinstance(s,str):s=m['scenes'].index(s)
    palette=meta['defaults'][s] if style is None else list(meta['palettes']).index(style)
    seq=list(sample(o,s,key,noise=noise))
    z=code(o,s)
    r=initial(key,noise)
    for t,labels in enumerate(seq):
        if t>0:r=draws[t-1][r]
        if not allsteps and t!=T:continue
        actual=read(phrase+'|'+noise,t if allsteps else None)
        target=np.stack([r+meta['noise'],np.full(N,meta['colors'][palette]),meta['cond'][0]+z,
              labels+meta['center'],labels+meta['states'][0],p%W+meta['x'][0],
              np.array(meta['pixels'][palette])[labels],p//W+meta['y'][0]],1)
        if not np.array_equal(actual,target):
            fails=np.where((actual!=target).any(1))[0];j=fails[0]
            raise AssertionError((phrase,t,len(fails),j,actual[j],target[j]))
    return seq[-1]
def main(full=False):
    for r in [('cat','cat'),('a blue robot 0024','robot',0,'blue',24),('a fox in a forest 0000','fox','forest',None,0),
              ('A CAR ON THE ROAD AT SUNSET','automobile','road','sunset'),('a castle at twilight',0,'castle','twilight'),
              ('An astronaut in space 4412','astronaut','space',None,4412),('a giant purple owl 9999','owl',0,'purple',9999),
              ('a golden retriever on a beach','dog','beach'),('a-skull-2189','skull',0,None,2189)]:
        compare(*r,allsteps=True)
    for q in ['~','+','*','#',tape[::-1]]:compare('a cat','cat',noise=(q*N if len(q)==1 else q))
    if full:
        # Prefer a short unambiguous noun even if a longer alias is more common.
        picks={}
        for term,(word,rank) in sorted(voc['words'].items(),key=lambda e:(e[1][1],len(e[0]),e[0])):
            picks.setdefault(word,term)
        missing=[]
        for group,terms in [('o',voc['objects']),('s',voc['scenes'])]:
            for i,name in enumerate(terms):
                tag=group+str(i)
                if tag not in picks:missing.append(name);continue
                num=(457*i+136)%10000
                text=picks[tag]+' %04d'%num
                compare(text,i+1 if group=='o' else 0,i+1 if group=='s' else 0,key=num)
                if i%100==0:print('Verified',group,i,flush=True)
        assert len(missing)==23,missing
        print('Verified all individually addressable labels for this historical edition.',flush=True)
    print('PASS',len(speeds),'draws',len(speeds)*N,'pixel checks, median',round(statistics.median(speeds),2),'ms HarfBuzz',hb.version_string())
    print(hashlib.sha256(binary).hexdigest(),flush=True)
if __name__=='__main__':main('--full' in sys.argv)
