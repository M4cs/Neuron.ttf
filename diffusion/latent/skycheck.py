"""Independent reference for the two-level mask process with binary traces."""
from detail import *
from check import Font,capture
import hashlib,uharfbuzz as hb,sys

class Cascade:
    def __init__(self,folder,trace=True):
        self.folder=folder
        self.a,self.b=[get(folder/x/'prior.json') for x in ['coarse','fine']]
        self.font=Font(folder/'Sky.ttf')
        self.meta=m=self.font.meta
        self.book=np.fromfile(folder/'decoder.u8','u1').reshape(-1,16)
        self.book=np.vstack([self.book,np.full((1,16),16,'u1')])
        assert np.array_equal(self.book,self.font.book)
        self.layout=np.fromfile(folder/'coarse/layout.u16','<u2').reshape(-1,16,24)
        self.child=np.fromfile(folder/'fine/expand.u16','<u2').reshape(-1,2,2)
        self.expand=np.concatenate((self.child,np.full((1,2,2),self.b['R'],'<u2')))
        self.tables=[np.fromfile(folder/x/'transition.u16','<u2').reshape(-1,81,32) for x in ['coarse','fine']]
        self.parents,self.children=[hb.Font(hb.Face((folder/(x+'.ttf')).read_bytes())) if trace else None for x in ['Parents','Children']]
        self.labels,self.symbols=[np.asarray(m[k]) for k in ['label','symbols']]
    def text(self,idx,seed):
        prompt=self.meta['prompts'][idx] if isinstance(idx,int) else idx
        # xorshift32 for deterministic user input. No model query, no
        # predicted states, and no location markers are used.
        x=(seed^0xa5366b4d)&0xffffffff
        letters=[]
        for i in range(3845):
            x^=(x<<13)&0xffffffff
            x^=x>>17
            x^=(x<<5)&0xffffffff
            if i>=4:letters.append(self.meta['alphabet'][seed&31 if i==4 else x>>27])
        return prompt+'|'+''.join(letters)+'.'
    def parse(self,line):
        phrase,tape=line[:-1].split('|')
        idx=self.meta['prompts'].index(phrase)
        assert len(tape)==3841 and line.endswith('.')
        bits=np.array([self.meta['alphabet'].index(c) for c in tape],np.int32)
        z=bits[1:].reshape(16,120,2)
        parent=z[:,:72:3]
        top=z[:,:72].reshape(16,24,3,2)[:,:,1:].reshape(16,48,2)
        bot=z[:,72:]
        child=np.stack((top,bot),1).reshape(32,48,2)
        return self.layout[8*idx+bits[0]%8],parent,child
    def simulate(self,i,prior,digits):
        m=[self.a,self.b][i]
        cls=np.asarray(m['classes']+[0],np.int32)
        draw=self.tables[i]
        z=np.full(prior.shape,m['K'],'<u2')
        yield z.copy()
        for t in range(8):
            u=np.pad(cls[z],1)
            c=u[1:-1,:-2]+3*u[1:-1,2:]+9*u[:-2,1:-1]+27*u[2:,1:-1]
            q=digits[:,:,0]//4==t
            z[q]=draw[prior[q],c[q],digits[:,:,1][q]]
            yield z.copy()
    def spread(self,z):
        return self.expand[z].transpose(0,2,1,3).reshape(32,48)
    def frames(self,line):
        x,a,b=self.parse(line)
        for t,z in enumerate(self.simulate(0,x,a)):
            prior=self.spread(z)
            p=np.full(prior.shape,self.b['K'],'<u2')
            valid=prior<self.b['R']
            p[valid]=self.tables[1][prior[valid],0,16]
            yield z,p.copy(),image(p,self.book)[0]
        for i,u in enumerate(self.simulate(1,prior,b)):
            if not i:continue
            visible=np.where(u==self.b['K'],p,u)
            yield u,visible,image(visible,self.book)[0]
    def hb(self,font,line,t):
        buf=hb.Buffer();buf.add_str(line);buf.guess_segment_properties()
        font.set_variations({'PLAY':t})
        hb.shape(font,buf)
        return np.array([x.codepoint for x in buf.glyph_infos])
    def test(self,line,steps=range(17)):
        def exact(font,t,expected):
            ids=self.hb(font,line,t)
            truth=np.append(expected.ravel(),self.meta['end'])
            if not np.array_equal(ids,truth):
                n=min(len(ids),len(truth));idx=np.flatnonzero(ids[:n]!=truth[:n])
                print('sizes',len(ids),len(truth),'wrong',len(idx),'indices',idx[:12])
                print('first',ids[:18],truth[:18],'tail',ids[-8:],truth[-8:])
                if len(idx):print('mismatch',ids[idx[:15]],truth[idx[:15]])
                raise AssertionError(('parents' if font is self.parents else 'children',t,line[:32]))
        for t,(z,v,p) in enumerate(self.frames(line)):
            if t not in steps:continue
            if self.parents is not None:
                if t<=8:exact(self.parents,t,self.labels[z])
                else:exact(self.children,t-8,self.symbols[z])
                if t==8:exact(self.children,0,self.symbols[np.full((32,48),self.b['K'],int)])
            self.font.test(line,p,t)
        return p
def run(a):
    d=OUT/a.name
    model=Cascade(d)
    ids=a.keys if a.keys else list(range(len(model.meta['prompts'])))
    panels=[];n=0
    for i in ids:
        for s in a.seeds:
            line=model.text(i,s)
            model.test(line)
            n+=1
            if a.proof:
                for t in a.show:
                    label=model.meta['prompts'][i]+' / '+str(s)+' / '+str(t)
                    panels.append((label,model.font,line,t))
        if n%32==0:print(n,'exact',flush=True)
    record=dict(font=digest(d/'Sky.ttf'),cases=n,keys=ids,seeds=a.seeds,parents=384*9*n,children=1536*9*n,
                pixels=n*17*24576,median=float(np.median(model.font.times)),p95=float(np.percentile(model.font.times,95)),shaper=hb.version_string())
    print(n,'cases;',record['parents'],record['children'],'parent and child tokens;',record['pixels'],'cells exact;',record['median'],'ms',flush=True)
    if a.record:put(d/(a.record+'.json'),record)
    if a.proof:capture(OUT/a.proof,panels,a.columns,a.zoom,False)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('name',nargs='?',default='sky-loop')
    p.add_argument('--seeds',type=int,nargs='+',default=[0])
    p.add_argument('--keys',type=int,nargs='+')
    p.add_argument('--record')
    p.add_argument('--proof')
    p.add_argument('--columns',type=int,default=3)
    p.add_argument('--show',type=int,nargs='+',default=[16])
    p.add_argument('--zoom',type=int,default=2)
    run(p.parse_args())
