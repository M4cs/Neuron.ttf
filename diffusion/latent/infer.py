"""Independent latent reverse loop, exact binary trace, and pixel checks."""
from pathlib import Path
import argparse, hashlib, json, sys, statistics
import numpy as np
import uharfbuzz as hb
from check import Font,get,decode,capture,HOME

class Sampler:
    def __init__(self,bank,folder,independent=False,trace=True,source=None):
        method='Independent' if independent else 'Latent'
        self.font=Font(folder/(method+'.ttf'))
        self.trace=hb.Font(hb.Face((folder/(method+'Trace.ttf')).read_bytes())) if trace else None
        self.meta=m=self.font.meta
        folder=source or folder
        p=get(folder/'prior.json')
        self.prior=p
        self.symbols=np.array(m['symbols'])
        self.groups=np.array([*p['classes'],0])
        self.w,self.h,self.steps,self.n,self.mask=m['w'],m['h'],m['T'],m['N'],m['K']
        self.spatial=None
        self.route=None
        if m.get('vocabulary'):
            self.symbols=np.array(m['inputs'])
            self.decoder=np.fromfile(bank/'decoder.u8',dtype='uint8').reshape(-1,16)
            bookCount=len(self.decoder)
            self.decoder=np.vstack([self.decoder,np.full((1,16),len(m['palette'])-1,np.uint8)])
            self.nouns=m['vocabulary']['names']
            idx=np.fromfile(bank/'map.u16','<u2').reshape(-1,self.mask)
            self.route=np.pad(idx,((0,0),(0,1)),constant_values=bookCount)
        elif m.get('context'):
            from hdtree import Decoder
            self.spatial=Decoder(bank)
            self.decoder=self.spatial.book
            self.symbols=np.append(self.symbols[:self.mask],self.symbols[-1])
        else:
            expanded=m.get('inkBits')==16
            self.decoder=np.fromfile(bank/('decoder.u16' if expanded else 'decoder.u8'),dtype='<u2' if expanded else 'u1').reshape(self.mask,-1)
            self.decoder=np.vstack([self.decoder,np.full((1,self.decoder.shape[1]),len(m['palette'])-1,self.decoder.dtype)])
        if 'layers' in m:assert np.array_equal(self.font.book,self.decoder)
        if 'composition' in p:
            from grammar import Parse
            self.parse=Parse(p['composition'])
            self.actors=np.fromfile(folder/'actors.u16',dtype='<u2').reshape(p['A'],self.h,self.w)
            self.worlds=np.fromfile(folder/'worlds.u16',dtype='<u2').reshape(p['W'],self.h,self.w)
            if 'boundaryRows' in p:
                raw=np.fromfile(folder/'fusion.u16','<u2').reshape(p['boundaryRows'],p['mix'])
                route=np.fromfile(folder/'route.u16','<u2')
                assert len(route)==p['R'] and route.max()<len(raw)
                self.fusion=np.empty((p['R'],p['mix']+1),dtype='<u2')
                self.fusion[:,0]=np.arange(p['R'])
                self.fusion[:,1:]=raw[route]
            else:
                self.fusion=np.fromfile(folder/'fusion.u16',dtype='<u2').reshape(p['R'],p['mix']+1)
        else:
            self.r=np.fromfile(folder/'clusters.u16',dtype='<u2').reshape(-1,self.h,self.w)
        self.independent=independent
        filename='independent.u16' if independent else 'transition.u16'
        self.draw=np.fromfile(folder/filename,dtype='<u2').reshape(m['R'],-1,m['Q'])
        self.alphabet=m['alphabet']
    def text(self,prompt,seed):
        if self.meta.get('structural'):
            x=int(seed)^0xa5366b4d
            chars=[]
            for i in range(self.n*2+5):
                x^=(x<<13)&0xffffffff
                x^=x>>17
                x^=(x<<5)&0xffffffff
                if i>=4:chars.append(self.alphabet[seed&31 if i==4 else x>>27])
            return prompt+'|'+''.join(chars)+'.'
        assignment=hashlib.shake_256(('Neuron / token schedule / '+str(seed)).encode()).digest(self.n*2+1)
        return prompt+'|'+''.join(self.alphabet[b%32] for b in assignment)+'.'
    def select(self,phrase,value):
        if self.prior.get('composition'):
            subj,place=self.parse(phrase)
            grammar=self.prior['composition']
            if grammar.get('routing'):
                from overgrammar import select
                i,j=select(grammar,subj,place,value)
                a=self.actors[i];b=self.worlds[j]
                if "dyes" in grammar:a=self.parse.flex.recolor(phrase,a,i)
            else:
                a=self.actors[16*subj+value%16]
                b=self.worlds[4*place+int(value%16>=10)+2*(value//16)]
            n=self.prior['R']
            r=a.copy()
            choose=a>=n
            r[choose]=self.fusion[b[choose],a[choose]-n]
            return r
        variants=self.prior['prompts']
        if phrase not in variants:phrase='a '+phrase.removeprefix('the ')
        phrase=self.meta.get('aliases',{}).get(phrase,phrase)
        gid=self.prior['root'][variants.index(phrase)][value]
        return self.r[gid]
    def sample(self,line):
        phrase,noise=line[:-1].split('|')
        assert line.endswith('.') and len(noise)==self.n*2+1
        draw=np.array([self.alphabet.index(ch) for ch in noise])
        r=self.select(phrase,draw[0])
        step=(draw[1::2]*self.steps//32).reshape(self.h,self.w)
        roll=draw[2::2].reshape(self.h,self.w)
        z=np.full((self.h,self.w),self.mask,dtype='int32')
        if self.route is not None:
            j=self.nouns.index(self.prior['composition']['subjects'][self.parse(phrase)[0]]['actor']) if self.nouns else 0
            row=self.route[j]
        for t in range(self.steps+1):
            codes=z if self.route is None else row[z]
            yield z.copy(),(self.spatial.decode(z)[0] if self.spatial else decode(codes,self.decoder))
            if t==self.steps:break
            # Symbolic states 0 (unobserved), 1 (dark) and 2 (light).
            b=np.pad(self.groups[z],1)
            context=b[1:-1,:-2]+3*b[1:-1,2:]+9*b[:-2,1:-1]+27*b[2:,1:-1]
            if self.independent:context[:]=0
            selected=step==t
            z[selected]=self.draw[r[selected],context[selected],roll[selected]]
    def test(self,line,steps=None):
        for i,(tokens,expect) in enumerate(self.sample(line)):
            if steps and i not in steps:continue
            if self.trace:
                buf=hb.Buffer();buf.add_str(line);buf.guess_segment_properties()
                self.trace.set_variations({'PLAY':i})
                hb.shape(self.trace,buf)
                ids=np.array([x.codepoint for x in buf.glyph_infos])
                assert ids.size==self.n+1 and ids[-1]==self.meta['end'],(i,ids.shape,ids[:12],ids[-12:])
                truth=self.symbols[tokens.ravel()]
                bad=np.where(ids[:-1]!=truth)[0]
                assert not len(bad),(i,len(bad),bad[:5],truth[bad[:5]],ids[bad[:5]],line[:40])
            self.font.test(line,expect,i)
        return tokens,expect

def run(a):
    bank=HOME/a.bank;folder=HOME/a.dir
    full=Sampler(bank,folder);prior=Sampler(bank,folder,True)
    prompts=full.meta['prompts']
    tests=[(prompts[i],seed) for i in range(len(prompts)) for seed in range(a.seeds)]
    if a.limit:tests=tests[:a.limit]
    for test in [full,prior]:
        for text,seed in tests:
            test.test(test.text(text,seed))
        n=len(tests)*(test.steps+1)
        print(test.font.path.name,len(tests),'strings',n*test.n,'internal states',n*test.font.W*test.font.H,'visible sites match',round(statistics.median(test.font.times),3),'ms median across steps',flush=True)
    if not a.browser:return
    panels=[]
    for i,seed in ((0,5218),(3,6435),(5,3705),(9,1278),(10,9872)):
        for model in [full]:
            text=prompts[i]
            line=model.text(text,seed)
            for t in [1,4,7,8]:
                label=text if t==1 else ('reverse step '+str(t) if t<8 else 'step 8   /   seed '+str(seed))
                panels.append((label,model.font,line,t))
    capture(folder/'first',panels,4,4,True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('bank');p.add_argument('dir')
    p.add_argument('--seeds',type=int,default=1)
    p.add_argument('--limit',type=int)
    p.add_argument('--browser',action='store_true')
    run(p.parse_args())
