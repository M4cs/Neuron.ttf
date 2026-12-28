"""Shape actual OpenType and compare the returned glyphs, positions and inks."""
from pathlib import Path
import json, sys,time, html, argparse, hashlib
import numpy as np
import uharfbuzz as hb
from fontTools.ttLib import TTFont

HOME=Path(__file__).resolve().parent
def get(p):return json.loads(Path(p).read_bytes())
def read_layers(f,m,scale):
    b=m['block'];pal=m['palette'];height=m['height']
    indices={tuple(rgb):i for i,rgb in reversed(list(enumerate(pal)))}
    lookup=np.full((len(m['symbols']),b,b),-1,np.int32)
    glyf=f['glyf']
    colors=f['CPAL'].palettes[0]
    assert len(f['COLR'].ColorLayers)==len(lookup)
    for i,id in enumerate(m['symbols']):
        for layer in f['COLR'].ColorLayers[f.getGlyphName(id)]:
            p=colors[layer.colorID]
            assert p.alpha==255
            color=indices[p.red,p.green,p.blue]
            points,ends,_=glyf[layer.name].getCoordinates(glyf)
            start=0
            for end in ends:
                assert end-start==3
                x,y=zip(*points[start:end+1])
                start=end+1
                assert all(j%scale==0 for j in x+y)
                assert set(zip(x,y))=={(a,b) for a in (min(x),max(x)) for b in (min(y),max(y))}
                l,r=min(x)//scale,max(x)//scale
                t,d=height-max(y)//scale,height-min(y)//scale
                assert 0<=l<r<=b and 0<=t<d<=b
                assert (lookup[i,t:d,l:r]==-1).all()
                lookup[i,t:d,l:r]=color
    assert (lookup>=0).all()
    return lookup.reshape(len(lookup),-1).astype(np.uint16 if m.get('inkBits')==16 else np.uint8)

class Font:
    def __init__(self,path):
        self.meta=m=get(path.with_suffix('.json'))
        self.path=path
        self.hb=hb.Font(hb.Face(path.read_bytes()))
        self.W,self.H,self.B=m['width'],m['height'],m['block']
        self.scale=self.hb.face.upem//self.H
        self.pigment={k:i for i,k in enumerate(m.get('pigments',[]))}
        self.times=[]
        with TTFont(path,lazy=True) as f:
            assert not set(['CBDT','sbix','SVG ','EBDT','prep','fpgm'])&set(f.keys())
            if 'layers' in m:
                self.book=read_layers(f,m,self.scale)
                return
            assert len(f['COLR'].ColorLayers)==len(self.pigment)
            for g,i in self.pigment.items():
                item,=f['COLR'].ColorLayers[f.getGlyphName(g)]
                assert f.getGlyphID(item.name)==m['square']
                tint=f['CPAL'].palettes[0][item.colorID]
                assert [tint.red,tint.green,tint.blue]==m['palette'][i]
    def line(self,row):
        digits=self.meta['digits']
        if self.meta.get('packing')==3:
            return ''.join(self.meta['tag'][k>>12]+digits[(k>>6)&63]+digits[k&63] for k in map(int,row.ravel()))+'|'
        return ''.join(digits[k//64]+digits[k%64] for k in map(int,row.ravel()))+'|'
    def shape(self,line,step=None):
        self.hb.set_variations({} if step is None else {'PLAY':step})
        buf=hb.Buffer();buf.add_str(line);buf.guess_segment_properties()
        start=time.perf_counter()
        hb.shape(self.hb,buf)
        self.times.append((time.perf_counter()-start)*1000)
        ids=np.array([q.codepoint for q in buf.glyph_infos],np.int32)
        if 'xs' in self.meta:
            m=self.meta
            a=self.W//self.B
            n=a*(self.H//self.B)
            if 'layers' in m:
                assert len(ids)==3*n+1 and ids[-1]==m['end']
                k=self.H//self.B
                run=ids[:-1].reshape(k,a,3)
                assert (run[:,:,0]==np.array(m['xs'])[None,:]).all()
                column=1 if m.get('paired') else 2
                assert (run[:,:,3-column]==np.array(m['ys'])[:,None]).all()
                pos=np.array([(p.x_offset,p.y_offset,p.x_advance,p.y_advance) for p in buf.glyph_positions],np.int32)
                assert (pos[-1]==[0,0,self.W*self.scale,0]).all() and not pos[:-1,2:].any()
                xy=pos[column:-1:3,:2].reshape(k,a,2)
                assert (xy[:,:,0]==np.arange(a)[None,:]*self.B*self.scale).all()
                assert (xy[:,:,1]==-np.arange(k)[:,None]*self.B*self.scale).all()
                z=run[:,:,column]-m['symbols'][0]
                assert z.min()>=0 and z.max()<len(self.book)
                return decode(z,self.book)
            assert len(ids)==n*(2+self.B**2)+1 and ids[-1]==m['end'],(len(ids),n)
            run=ids[:-1].reshape(n,-1)
            j=np.arange(n)
            assert (run[:,0]==np.array(m['xs'])[j%a]).all() and (run[:,1]==np.array(m['ys'])[j//a]).all()
            pos=np.array([(q.x_offset,q.y_offset,q.x_advance,q.y_advance) for q in buf.glyph_positions],np.int32)
            assert pos[-1,2]==self.W*self.scale and not pos[:-1,2:].any()
            xy=pos[:-1].reshape(n,2+self.B**2,4)[:,2:,:2]
            dx,dy=np.tile(np.arange(self.B),self.B),np.repeat(np.arange(self.B),self.B)
            assert (xy[:,:,0]==((j%a)[:,None]*self.B+dx)*self.scale).all()
            assert (xy[:,:,1]==-((j//a)[:,None]*self.B+dy)*self.scale).all()
            col=run[:,2:]-m['pigments'][0]
            assert (col>=0).all() and (col<len(self.pigment)).all()
            return col.reshape(self.H//self.B,a,self.B,self.B).transpose(0,2,1,3).reshape(self.H,self.W).astype(np.uint8)
        assert len(ids)==3*self.W*self.H+1,(len(ids),ids[:24],ids[-20:],self.path)
        assert ids[-1]==self.meta['end']
        pos=np.array([(q.x_offset,q.y_offset,q.x_advance,q.y_advance) for q in buf.glyph_positions],np.int32)
        assert pos[-1,2]==self.W*self.scale and not pos[:-1,2:].any()
        run=ids[:-1].reshape(-1,3)
        x=run[:,0]-self.meta['x'][0];y=run[:,2]-self.meta['y'][0]
        batch=pos[1:-1:3]
        assert (batch[:,0]==x*self.scale).all() and (batch[:,1]==-y*self.scale).all()
        assert (x>=0).all() and (x<self.W).all() and (y>=0).all() and (y<self.H).all()
        assert (np.bincount(y*self.W+x,minlength=self.W*self.H)==1).all()
        image=np.empty((self.H,self.W),np.uint8)
        image[y,x]=[self.pigment[j] for j in run[:,1]]
        return image
    def test(self,line,target,step=None):
        result=self.shape(line,step)
        bad=np.argwhere(result!=target)
        assert not len(bad),(len(bad),bad[:6],step,self.path)
        return result
def decode(z,decoder):
    h,w=z.shape
    b=int(decoder.shape[-1]**.5)
    return decoder[z].reshape(h,w,b,b).transpose(0,2,1,3).reshape(h*b,w*b)
def shot(path,panels,columns=3,zoom=4,embed=False):
    # Browser proof pages contain the original strings and real fonts only.
    import base64
    faces={}
    cards=[]
    metadata=[]
    for label,font,line,step in panels:
        source=font.path
        k=faces.setdefault(source,len(faces))
        axis='' if step is None else f"font-variation-settings:'PLAY' {int(step)}"
        cards.append(f'<section><pre style="font-family:q{k};{axis}">{html.escape(line)}</pre><div>{html.escape(label)}</div></section>')
        metadata.append(dict(label=label,font=source.name,step=step,sha256=hashlib.sha256(line.encode()).hexdigest()))
    urls=[]
    for p,i in faces.items():
        face=('data:font/ttf;base64,'+base64.b64encode(p.read_bytes()).decode()) if embed else p.as_uri()
        urls.append(f'@font-face{{font-family:q{i};src:url("{face}") format("truetype")}}')
    w,h=font.W*zoom,font.H*zoom
    pheight=((len(cards)+columns-1)//columns)*(h+34)
    page=f"""<!doctype html><meta charset="utf-8"><title>Neuron / {path.stem}</title>
<style>{''.join(urls)}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{background:#111423;color:#f8e9d1;display:grid;grid-template-columns:repeat({columns},{w}px);width:{w*columns}px}}
section{{width:{w}px;height:{h+34}px;overflow:hidden}}
pre{{display:block;height:{h}px;width:{w}px;overflow:hidden;white-space:pre;font-size:{h}px;line-height:1;letter-spacing:0;font-feature-settings:"rlig" 1,"kern" 1;font-kerning:normal;color:#fe305a}}
div{{font:14px/34px Consolas,monospace;padding-left:12px;white-space:nowrap}}
</style>{''.join(cards)}"""
    path.with_suffix('.html').write_bytes(page.encode())
    path.with_suffix('.manifest.json').write_text(json.dumps(dict(zoom=zoom,width=columns*w,height=pheight,panels=metadata),indent=2),encoding='utf8')
def capture(path,panels,columns=3,zoom=4,embed=False):
    sys.path.insert(0,str(HOME.parents[1]/'qa'))
    from browser import browser
    from PIL import Image
    shot(path,panels,columns,zoom,embed)
    with browser({'java_script_enabled':False}) as (ctx,errors):
        tab=ctx.new_page()
        tab.set_default_timeout(180000)
        info=get(path.with_suffix('.manifest.json'))
        tab.set_viewport_size(dict(width=info['width'],height=info['height']))
        tab.goto(path.with_suffix('.html').as_uri(),wait_until='load')
        tab.screenshot(path=path.with_suffix('.png'))
        assert not errors,errors
    screen=np.asarray(Image.open(path.with_suffix('.png')).convert('RGB'))
    n=0
    for i,(label,font,line,step) in enumerate(panels):
        left=(i%columns)*zoom*font.W+zoom//2
        top=(i//columns)*(zoom*font.H+34)+zoom//2
        actual=screen[top:top+zoom*font.H:zoom,left:left+zoom*font.W:zoom]
        image=font.shape(line,step)
        target=np.array(font.meta['palette'])[image]
        assert np.array_equal(actual,target),(label,int((actual!=target).any(2).sum()),actual[0,0],target[0,0])
        n+=image.size
    print('Chrome, scripts disabled,',n,'exact cells.',flush=True)
def codec_check(a):
    folder=HOME/a.input
    rows=[json.loads(s) for s in (folder/'rows.jsonl').read_text('utf8').splitlines()]
    original=np.memmap(folder/'scenes.u8',dtype='uint8',mode='r',shape=(len(rows),64,96))
    ids=[i for i,r in enumerate(rows) if r['split']!='train']
    if a.samples:ids=ids[::max(1,len(ids)//a.samples)][:a.samples]
    methods=[]
    for name in a.models:
        out=HOME/name
        font=Font(out/'Decode.ttf')
        meta=font.meta
        b=font.B
        z=np.memmap(out/'codes.u16',dtype='<u2',mode='r',shape=(len(rows),64//b,96//b))
        decoder=np.fromfile(out/'decoder.u8',dtype='uint8').reshape(-1,b*b)
        for i in ids:font.test(font.line(z[i]),decode(z[i],decoder))
        print(name,len(ids)*6144,'decoder sites agree',round(float(np.median(font.times)),3),'ms',flush=True)
        methods.append((font,z))
    if not a.browser:return
    direct=Font(HOME/a.models[0]/'Direct.ttf')
    panels=[]
    chosen=a.rows or ids[:3]
    for i in chosen:
        assert rows[i]['split']!='train'
        direct.test(direct.line(original[i]),original[i])
        panels.append((rows[i]['prompt']+' / input',direct,direct.line(original[i]),None))
        for font,z in methods:
            panels.append((f'{96//font.B} × {64//font.B}   /   {font.meta["codes"]:,} codes',font,font.line(z[i]),None))
    capture(HOME/a.name,panels,len(methods)+1,a.zoom,True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input')
    p.add_argument('models',nargs='+')
    p.add_argument('--samples',type=int,default=5)
    p.add_argument('--rows',nargs='+',type=int)
    p.add_argument('--browser',action='store_true')
    p.add_argument('--name',default='reconstruction')
    p.add_argument('--zoom',type=int,default=4)
    codec_check(p.parse_args())
