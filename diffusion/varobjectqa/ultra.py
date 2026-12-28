"""Native Ultra intermediate controls. Adapted from the local legacycoverage/actual.py."""
import os,json
from pathlib import Path
import numpy as np
import uharfbuzz as hb
def release(tier):
    assert tier=='hd'
    root=Path(os.environ.get('LEGACY_DIFFUSION',Path.home()/'glyphs/Neuron.ttf/diffusion'))
    return root/'hd'/'out'
def read(path):return json.loads(path.read_bytes())
TIER={'hd':('Ultra',96,64)}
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
