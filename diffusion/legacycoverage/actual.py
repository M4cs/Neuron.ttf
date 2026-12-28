"""Read actual intermediate routing from the unmodified GSUB program."""
from common import *
from functools import lru_cache
import struct,time
def rlig(face):
    raw=bytes(face.reference_table('GSUB').data)
    base=struct.unpack_from('>H',raw,6)[0];count=struct.unpack_from('>H',raw,base)[0]
    assert count==1
    tag,off=struct.unpack_from('>4sH',raw,base+2);n=struct.unpack_from('>H',raw,base+off+2)[0]
    assert tag==b'rlig'
    return struct.unpack_from('>'+str(n)+'H',raw,base+off+4)
def table_tags(face):return {tag:len(face.reference_table(tag).data) for tag in face.table_tags}
def font(path):
    f=hb.Font(hb.Face(path.read_bytes()))
    return f
def text_buffer(text):
    b=hb.Buffer();b.add_str(text);b.guess_segment_properties()
    return b
class Release:
    def __init__(self,tier,full=True):
        self.tier=tier;root=self.source=release(tier)
        self.v=read(root/'vocab.json');self.h=read(root/'Parser.json');self.meta=read(root/'Neuron.json')
        self.parser=font(root/'Parser.ttf')
        self.prefix=rlig(self.parser.face)
        self.fields=['hh','ll']+['hue','objects']*4+['bank','scenes','mode','framing']
        self.inverse={k:{g:i for i,g in enumerate(self.h[k])} for k in set(self.fields)}
        self.noise=(root/'noise.txt').read_text().strip()
        self.w=self.meta['w'];self.hgt=self.meta['h'];self.n=self.w*self.hgt
        assert (self.w,self.hgt)==TIER[tier][1:] and len(self.noise)==2*self.n
        if not full:return
        self.font=font(root/'Neuron.ttf')
        seq=rlig(self.font.face)
        assert seq[:len(self.prefix)]==self.prefix
        self.lookups=seq[len(self.prefix)-1:len(self.prefix)+2]
        self.messages={'end lookup '+str(k)+' feature':i for i,k in enumerate(self.lookups)}
    def numbers(self,ids):
        assert len(ids)==15 and ids[0]==self.h['head'],ids
        return [self.inverse[key][g] for key,g in zip(self.fields,ids[1:])]
    def parse(self,text):
        b=text_buffer(text+'|');hb.shape(self.parser,b)
        return self.numbers([g.codepoint for g in b.glyph_infos])
    def semantic(self,ids):
        v=self.v
        bank,scene,mode,view=ids[10:]
        lbl=lambda arr,k:arr[k-1] if k else None
        return dict(seed=ids[0]*100+ids[1],objects=[lbl(v['objects'],i) for i in ids[3:10:2]],
               colors=[lbl(v['colors'],i) for i in ids[2:10:2]],scene=lbl(v['scenes'],scene) or 'paper',
               light=lbl(v['lights'],bank-len(v['scenes'])) if bank>len(v['scenes']) else None,
               mode=v['layouts'][mode]['name'],layout=mode,framing=lbl(v['cameras'],view)['name'] if view else None)
    def shape(self,text,trace=True,play=None):
        buf=text_buffer(text)
        captured=[None]*3
        if trace:
            def observe(msg):
                if msg.startswith('end lookup '):
                    idx=int(msg.split()[2])
                    if idx in self.lookups:captured[self.lookups.index(idx)]=self.numbers([g.codepoint for g in buf.glyph_infos[:15]])
                return True
            buf.set_message_func(observe)
        self.font.set_variations({} if play is None else {'PLAY':play})
        start=time.perf_counter();hb.shape(self.font,buf)
        ms=(time.perf_counter()-start)*1e3
        if trace:assert all(v is not None for v in captured),captured
        data=np.fromiter((q.codepoint for q in buf.glyph_infos),np.int32)
        assert len(data)==self.n*8+2 and data[0]==self.meta['head'] and data[-1]==2,(len(data),data[:15])
        return buf,data[1:-1].reshape(self.n,8),captured,ms
    def verify_geometry(self,buf):
        pos=buf.glyph_positions
        u=self.font.face.upem//self.hgt
        assert pos[-1].x_advance==u*self.w and not any(p.x_advance or p.y_advance for p in pos[:-1])
        x=np.fromiter((q.x_offset for q in pos[3:-1:8]),np.int32)
        y=np.fromiter((q.y_offset for q in pos[3:-1:8]),np.int32)
        p=np.arange(self.n)
        assert np.array_equal(x,u*(p%self.w)) and np.array_equal(y,-u*(p//self.w))
    def projection(self,compact):
        selected=compact.copy()
        mode=self.v['layouts'][compact[12]]
        for j in mode.get('portraits',[]):
            k=3+2*j
            selected[k]=self.v['portraits'].get(str(selected[k]),selected[k])
        final=selected.copy()
        if not final[-1]:final[-1]=1+self.v['cameraSeeds'][compact[1]]
        return [compact,selected,final]

def load_ref(tier):
    src=release(tier)
    os.environ['NEURON_MODEL']=str(src)
    sys.path.insert(0,str(DIFF/'engine'))
    import reference as r
    assert r.root==src.resolve()
    r.activate=lru_cache(maxsize=256)(r.activate)
    r.initial=lru_cache(maxsize=64)(r.initial)
    return r

def expect(model,r,trace,step=16):
    raw,portrait,final=trace
    key=raw[0]*100+raw[1];objs=raw[3:10:2];colors=raw[2:10:2]
    bank,scene,layout,view=final[10:];view-=1
    meta=model.meta;p=r.p
    fg,side=r.visible(objs,layout,view)
    bg=r.activate(scene+len(meta['subjects']))//4
    if scene==0:bg=8+(bg>=5).astype(int)
    z=fg*10+bg
    rand=r.initial(key)
    x=rand*16//10000
    for t in range(step):
        rand=r.draws[t][rand]
        around=r.stencil(x)[:,1:]
        k=x+(((around&meta['masks'][t])>0)*[16,32,64,128]).sum(1)
        val=rand*meta['bins']//10000
        x=(val[:,None]>=r.table[t,z,k]).sum(1)
    ramps=[]
    for j,o in enumerate(portrait[3:10:2]):
        index=len(meta['subjects'])+colors[j]-1 if colors[j] else o
        ramps.append([meta['colors']['#'+c] for c in (meta['banks'][bank]+' '+meta['ramps'][index]).split()])
    ink=np.array(ramps)[side,x]
    return np.stack([rand+meta['noise'],p%model.w+meta['x'][0],ink,p//model.w+meta['y'][0],
        meta['cond'][0]+z,x+meta['center'],x+meta['states'][0],p+meta['position']],axis=1),side
def verify(m,r,prompt,seed,step=16):
    phrase=index(prompt,seed)
    compact=m.parse(phrase);text=phrase+'|'+m.noise
    buf,data,trace,ms=m.shape(text,play=step if step!=16 else None)
    assert trace==m.projection(compact),(phrase,trace,m.projection(compact))
    m.verify_geometry(buf)
    target,side=expect(m,r,trace,step)
    assert np.array_equal(target,data),(phrase,np.sum(target!=data,axis=0))
    return trace,data,ms,side,digest(text.encode())
if __name__=='__main__':
    tier=sys.argv[1]
    m=Release(tier);r=load_ref(tier)
    print(m.lookups)
    for q in [PROMPTS[0],PROMPTS[8],PROMPTS[-2]]:
        trace,y,ms,side,h=verify(m,r,q['prompt'],33)
        print(tier,q['id'],m.semantic(trace[-1]),round(ms,3),flush=True)
