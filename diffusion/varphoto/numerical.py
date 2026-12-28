"""Independent photographic reference. A valid prompt and random tape suffice."""
from data import *
import os,sys,time
from PIL import ImageDraw,ImageFont
sys.path.insert(0,str(ROOT.parent/'latent'))
from infer import Sampler,decode,hb
STORE=Path(os.environ.get('NEURON_STORE','E:/Glyphs/Neuron-Research'))
PH=STORE/'camera'
def meaning(b,phrase):
    lex=b['words'];colors=b['sky']
    terms=[('noun',lex[q]) if q in lex else ('attr',colors[q]) for q in phrase.split() if q in lex or q in colors]
    def tok(w):return ('noun',lex[w]) if w in lex else ('attr',colors[w])
    flags=b.get('phraseCues',{})
    names={(tok(a),tok(d)):[('noun',i)]+([('attr',flags[str(j)])] if str(j) in flags else [])
           for j,(a,d,i) in enumerate(b.get('names',[]))}
    if names:
        clean=[];i=0
        while i<len(terms):
            c=names.get(tuple(terms[i:i+2]))
            clean.extend(c if c else [terms[i]]);i+=2 if c else 1
        terms=clean
    loc=dict(b.get('locations',[]))
    for i in range(len(terms)-1,0,-1):
        role,j=terms[i]
        if role=='noun' and terms[i-1][0]=='noun' and j in loc:terms[i]=('attr',loc[j])
    actors=set(b.get('actorFirst',[]))
    def actor(i):return 0<=i<len(terms) and terms[i][0]=='noun' and terms[i][1] in actors
    def attr(i):return 0<=i<len(terms) and terms[i][0]=='attr'
    for i in range(len(terms)-1,-1,-1):
        role,j=terms[i]
        if role=='noun' and j in loc and (actor(i+1) or (attr(i+1) and actor(i+2)) or (actor(i-2) and attr(i-1))):
            terms[i]=('attr',loc[j])
    if b.get('combinations'):
        pairs={p:c for a,h,c in b['combinations']for p in ((a,h),(h,a))}
        for i in range(len(terms)-2,-1,-1):
            if not attr(i):continue
            after=i+1 if attr(i+1)else i+2
            if attr(after):
                k=pairs.get((terms[i][1],terms[after][1]))
                if k is not None:terms[i]=('attr',k)
    which=next((i for k,i in terms if k=='noun'),None)
    if which is None:raise ValueError(phrase)
    return which,next((i+1 for k,i in terms if k=='attr'),0)
class Iris(Sampler):
    def __init__(self,key,trace=True):
        d=PH/key
        super().__init__(d,d,trace=trace)
        self.d=d
        self.b=self.prior['ring']
        self.directions=np.fromfile(d/'direction.u16','<u2').reshape(64,96)
        self.world=np.fromfile(d/'world.u16','<u2').reshape(-1,64,96)
        self.palette=np.asarray(self.meta['palette'],'u1')
    def text(self,prompt,seed):
        x=int(seed)^0xa5366b4d
        chars=[]
        for i in range(self.n*2+4+self.meta['prefix']):
            x^=(x<<13)&0xffffffff;x^=x>>17;x^=(x<<5)&0xffffffff
            if i>=4:chars.append(self.alphabet[seed&31 if i==4 else x>>27])
        return prompt+'|'+''.join(chars)+'.'
    def inspect(self,phrase,draw):
        b=self.b
        which,sky=meaning(b,phrase)
        style=b['byScene'][which][sky][draw[0]] if b.get('byScene') else self.prior['root'][which][draw[0]]
        states=[0]*b['S']
        for j in range(0,len(states),2):
            states[j]=b['even'][style][j//2][draw[j+1]]
        if 'wings' in b:
            for i,j in enumerate((0,4)):
                states[j]=b['wings'][states[2]][i][draw[j+1]]
        for j in range(1,len(states),2):
            states[j]=b['bridge'][states[j-1]][states[(j+1)%len(states)]%b['V']][draw[j+1]]
        pairs=[left*b['V']+right%b['V'] for left,right in zip(states,states[1:]+states[:1])]
        photo=b['background'][sky][draw[len(states)+1]]
        r=np.choose(self.directions,self.r[pairs])
        if b.get('shadowPlanes')==3:
            outside=r>=self.prior['R']
            y,x=np.where(outside)
            r[y,x]=self.world[(r[y,x].astype('i')-self.prior['R'])*b['M']+photo,y,x]
        else:r=np.where(r==self.prior['R'],self.world[photo],r)
        return r,dict(label=which,style=style,states=states,background=photo)
    def sample(self,line):
        phrase,noise=line[:-1].split('|')
        cut=self.meta['prefix']
        assert line.endswith('.') and len(noise)==self.n*2+cut
        draw=[self.alphabet.index(ch) for ch in noise]
        r,self.choices=self.inspect(phrase,draw[:cut])
        step=(np.array(draw[cut::2])*self.steps//32).reshape(self.h,self.w)
        roll=np.array(draw[cut+1::2]).reshape(self.h,self.w)
        z=np.full((self.h,self.w),self.mask,dtype='int32')
        for t in range(self.steps+1):
            yield z.copy(),decode(z,self.decoder)
            if t==self.steps:break
            n=np.pad(self.groups[z],1)
            context=n[1:-1,:-2]+3*n[1:-1,2:]+9*n[:-2,1:-1]+27*n[2:,1:-1]
            sel=step==t;z[sel]=self.draw[r[sel],context[sel],roll[sel]]
def typography(sz,bold=False):
    return ImageFont.truetype('C:/Windows/Fonts/'+('arialbd' if bold else 'arial')+'.ttf',sz)
def board(model,panels,title,cols=3,zoom=2,check=True):
    n=0;wide=model.meta['width']*zoom;high=model.meta['height']*zoom
    canvas=Image.new('RGB',((wide+14)*cols+14,91+((len(panels)+cols-1)//cols)*(high+46)),'#131c21')
    d=ImageDraw.Draw(canvas)
    d.text((14,10),'Neuron.ttf     /     '+model.d.name+f"     /     {model.meta['width']} × {model.meta['height']}",fill='#fffbf0',font=typography(25,True))
    d.text((14,44),('Native TTF      ·      Prompt and noise      ·      Six sampled regions      ·      16 local steps' if check else 'Numerical prediction only'),fill='#7cddbd',font=typography(17))
    manifest=[]
    for i,(label,seed) in enumerate(panels):
        line=model.text(label,seed)
        expect=list(model.sample(line))[-1][1]
        if check:
            img=model.font.shape(line,model.steps)
            assert np.array_equal(img,expect),(label,seed,(img!=expect).sum())
        else:img=expect
        manifest.append(dict(prompt=label,seed=seed,choices=model.choices,tape=sha(line.encode()),pixels=sha(img)))
        x=(wide+14)*(i%cols)+14;y=(high+46)*(i//cols)+78
        canvas.paste(Image.fromarray(model.palette[img]).resize((wide,high),Image.Resampling.NEAREST),(x,y))
        d.text((x,y+high+6),label+'    /    '+str(seed),fill='#f7f3eb',font=typography(16,True))
    note='TF Flowers CC BY 2.0 · PD12M Commons CC0 · See adjacent credits files.' if (model.d/'COMMONS-CREDITS.txt').exists() else 'Model trained with TF Flowers. CC BY 2.0.  See TF-FLOWERS-CREDITS.txt for the photographers and sources.'
    d.text((14,canvas.height-18),note,fill='#abc6be',font=typography(13))
    canvas.save(model.d/(title+'.png'))
    put(model.d/(title+'.json'),dict(native=check,digest=sha((model.d/'Latent.ttf').read_bytes()),records=manifest))
if __name__=='__main__':
    m=Iris(sys.argv[1])
    labels=m.prior['prompts']
    panels=[(n,j) for n in labels for j in [0,1,2]]
    board(m,panels,'numeric',check=False)
    for prompt in labels:
        print(prompt,flush=True)
        m.test(m.text(prompt,1),steps=[0,1,8,16] if '--quick' in sys.argv else None)
    board(m,panels,'proof')
    print('All matched, median ms',round(np.median(m.font.times),2),flush=True)
