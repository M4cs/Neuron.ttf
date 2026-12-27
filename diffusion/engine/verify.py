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
    where=pos[3:-1:8,:2]
    assert np.array_equal(where,np.stack([p%W,-(p//W)],1)*(em//H))
    return ids[1:-1].reshape(-1,8)
def compare(phrase,o=0,s=0,style=None,key=5218,noise=tape,allsteps=False,layout=None,framing=None):
    def find(i):return m['subjects'].index(i) if isinstance(i,str) else i
    o=[find(i) for i in o] if isinstance(o,(tuple,list)) else find(o)
    if isinstance(s,str):s=m['scenes'].index(s)
    if isinstance(style,str): style=[style]
    colors=style or []
    two=isinstance(o,list)
    objects=o if two else [o]
    hues=(colors[:len(objects)]+[None]*len(objects)) if two else [next((k for k in colors if k in voc['colors']),None)]
    b_index=next((len(m['scenes'])+voc['lights'].index(k) for k in colors if k in voc['lights']),s)
    def palette(obj,hue):
        i=len(m['subjects'])+voc['colors'].index(hue) if hue in voc['colors'] else obj
        inks=meta['banks'][b_index].split()+meta['ramps'][i].split()
        return np.array([meta['colors']['#'+hex] for hex in inks])
    vals=np.stack([palette(v,hues[j]) for j,v in enumerate(portrait(objects,layout))])
    if framing is None:framing=voc.get('cameraSeeds',[0]*100)[key%100]
    side=visible(o,layout,framing)[1]
    seq=list(sample(o,s,key,noise=noise,layout=layout,framing=framing))
    z=code(o,s,layout,framing)
    r=initial(key,noise)
    for t,labels in enumerate(seq):
        if t>0:r=draws[t-1][r]
        if isinstance(allsteps,(set,list,tuple)):
            if t not in allsteps:continue
        elif not allsteps and t!=T:continue
        actual=read(phrase+'|'+noise,t if allsteps else None)
        target=np.stack([r+meta['noise'],p%W+meta['x'][0],vals[side,labels],p//W+meta['y'][0],meta['cond'][0]+z,
              labels+meta['center'],labels+meta['states'][0],p+meta['position']],1)
        if not np.array_equal(actual,target):
            fails=np.where((actual!=target).any(1))[0];j=fails[0]
            raise AssertionError((phrase,t,len(fails),j,actual[j],target[j]))
    return seq[-1]
def main(full=False):
    for layout,r in [
            ('driving',('a blue toad driving a car',['toad','convertible'],'highway',['blue'])),
            ('driving',('a pink cat driving a blue car in the desert at night 0195',['cat','convertible'],'desert',['pink','blue','night'],195)),
            ('sitting',('a fox on a horse in the enchanted forest',['fox','action-horse'],'enchantedforest')),
            ('wearing',('a golden retriever wearing a crown in the palace',['golden-retriever','crown'],'palace')),
            ('piloting',('a pink cat flying a plane',['cat','open-biplane'],'sky','pink'))]:
        compare(*r,allsteps=True,layout=layout)
        print('Verified',r[0],flush=True)
    for r in [('cat','cat'),('a blue robot 0024','robot',0,'blue',24),('a fox in a forest 0000','fox','forest',None,0),
              ('A CAR ON THE ROAD AT SUNSET','automobile','road','sunset'),('a castle at twilight',0,'castle','twilight'),
              ('An astronaut in space 4412','astronaut','space',None,4412),('a giant purple owl 9999','owl',0,'purple',9999),
              ('a golden retriever on a beach','golden-retriever','beach'),('a-skull-2189','skull',0,None,2189),('a red fox in a forest at night 2266','fox','forest',['red','night'],2266),('a robot?!','robot'),
              ('a fox and a blue robot in the forest',['fox','robot'],'forest',[None,'blue']),
              ('a red car and a blue car',['automobile','automobile'],0,['red','blue']),
              ('two pink bunnies',['rabbit','rabbit'],0,['pink','pink']),
              ('a rocket and an astronaut in space',['rocket','astronaut'],'space'),
              ('a blue robot and a fox at sunset 9966',['robot','fox'],0,['blue',None,'sunset'],9966),
              ('a cat in blue','cat',0,'blue'),('sunset',0,'mountains','sunset')]:
        compare(*r,allsteps=True)
        print('Verified',r[0],flush=True)
    for q in [*m['alphabet'],tape[::-1]]:compare('a cat','cat',noise=(q*len(tape) if len(q)==1 else q))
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
        assert not missing,missing
        print('All subject and scene labels addressed.',flush=True)
    print('PASS',len(speeds),'draws',len(speeds)*N,'pixel checks, median',round(statistics.median(speeds),2),'ms HarfBuzz',hb.version_string())
    print(hashlib.sha256(binary).hexdigest(),flush=True)
if __name__=='__main__':main('--full' in sys.argv)
