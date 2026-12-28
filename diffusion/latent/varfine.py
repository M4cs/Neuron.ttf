"""Dense OpenType conditioning. Only predictions from frozen teachers enter fields.
All 6,144 sites still require a sampled 2x2 latent. No foreground bypass."""
from varfinebank import *
from vardyes import PIGMENTS
import varweave as weave
BASELINE=OUT/'varstudent'
def fine(x,bits=False):
    return x.reshape(-1,64,2,96,2).transpose(0,1,3,2,4).reshape(-1,64,96,4)
def qpatches(x):
    return x.reshape(-1,2,2,2,2).transpose(0,1,3,2,4).reshape(-1,2,2,4)
def restore(x):
    return x.transpose(0,1,3,2,4).reshape(-1,64,96)
def formfields(h,x):
    return np.concatenate([h.actor(q.argmax(-1).numpy().astype('u1')) for q in x.split(24)])
class Fine:
    def __init__(self,name):
        torch.set_num_threads(1)
        torch.backends.cuda.matmul.allow_tf32=False
        torch.backends.cudnn.allow_tf32=False
        self.root=OUT/name
        assert self.root!=BASELINE and name.startswith('varfine') and not (self.root/'freeze.json').exists()
        self.root.mkdir(exist_ok=True)
        self.src=OUT/(name+'-source');self.src.mkdir(exist_ok=True)
        self.p=get(BASELINE/'prior.json')
        self.plan=get(OUT/(BASELINE.name+'-source')/'plan.json')
        self.g=self.p['composition'];self.b=self.g['stencil'];self.head=self.g['subjects']
        self.c=get(SITE/'codec.json')
        self.visible=np.fromfile(SITE/'decoder.u8','u1').reshape(-1,4)[:R]
        self.nn=np.load(SITE/'motifs.npz')['conditions']
        self.layers=np.array([[(a>>j)&1 for j in range(4)] for a in range(1,15)],'u1')
        self.allocate()
    def opaque(self,x):
        return self.nn[packed(x)]
    def alpha(self,x):
        q=x!=16
        mask=(q*np.array([1,2,4,8],'u1')).sum(-1,dtype='u2')
        result=self.opaque(x.clip(0,15))
        ix=(mask>0)&(mask<15)
        if ix.any():
            # Each intermediate mask holds one foreground hue. A small
            # occupancy dictionary is fused with the local world *before* sampling.
            fg=x[ix];valid=fg!=16
            repeats=((fg[:,None,:]==fg[:,:,None])&valid[:,None,:]).sum(2)
            hue=fg[np.arange(len(fg)),repeats.argmax(1)]
            result[ix]=R+1+(mask[ix]-1)*16+hue
        result[mask==0]=R
        return result
    def actor(self,x):
        n,h,w=x.shape
        return self.alpha(x.reshape(n,h//2,2,w//2,2).transpose(0,1,3,2,4).reshape(n,h//2,w//2,4))
    def allocate(self):
        old=self.p['R']
        a=np.load(BASE/'distribution.npz')['centers'].reshape(-1,16,16)
        m=np.load(BASELINE/'factors.npz')['mixedCenters'].reshape(-1,16,17)
        # Translate legacy conditional modes, never their target latents.
        hard=a.argmax(-1).astype('u1')
        self.sub=np.concatenate([self.opaque(qpatches(hard)),np.full((1,2,2),R,'u2'),self.alpha(qpatches(m.argmax(-1).astype('u1')))])
        assert len(a)==old
        f=np.stack([np.where(self.layers[:,None,:],np.arange(16)[None,:,None],x).reshape(-1,4) for x in self.visible])
        self.fusion=self.opaque(f)
        self.b['clear']=R;self.b['scale']=2
        self.g['dyes']=[]
        for name in self.g['loose']['colors']:
            z=np.array(PIGMENTS[name],'u1')
            base=self.opaque(z[self.visible])
            layer=(np.arange(14)[:,None]*16+z+R+1).ravel()
            self.g['dyes'].append(pack(np.r_[base,R,layer]))
    def assign(self,x):
        return restore(self.sub[x])
    def write(self):
        dest=self.root
        m=self.p
        m.update(R=R,K=K,expertBank=R,w=96,h=64,mix=MIX,classes=np.load(SITE/'classes.npz')['classes'].tolist(),
          boundaryRows=R,dense=True,decoder=self.c['projection'],priorParent=digest(BASELINE/'prior.json'))
        for key in ('controls','figure','world'):m.pop(key,None)
        for key in ('decoder.u8','codec.json'):shutil.copyfile(SITE/key,dest/key)
        self.fusion.astype('<u2').tofile(dest/'fusion.u16')
        np.arange(R,dtype='<u2').tofile(dest/'route.u16')
        m['route']=digest(dest/'route.u16')
        np.savez_compressed(dest/'factors.npz',sub=self.sub,masks=self.layers,hues=self.visible)
        m['project']=digest(dest/'factors.npz')
        self.plan.update(grammar=self.g)
        put(self.src/'plan.json',self.plan)
        put(dest/'prior.json',m)
        put(dest/'field-change.json',dict(actors=m['A'],worlds=m['W'],base=BASELINE.name,dense=True))
        put(dest/'extension.json',dict(parent=digest(BASELINE/'Latent.ttf'),split=digest(SITE/'split.json'),plan=digest(self.src/'plan.json')))
    def worlds(self):
        cols=self.plan['worlds']
        bg=self.assign(np.fromfile(BASELINE/'worlds.u16','<u2').reshape(-1,32,48))
        for name in ['seasons','valleys']:
            net=Teacher(name)
            ids=[i for i,w in enumerate(cols) if w.get('kind')==name]
            for ix in range(0,len(ids),20):
                j=ids[ix:ix+20]
                bg[j]=self.background(net.predict([cols[k] for k in j])[:,0])
        assert bg.max()<R
        bg.astype('<u2').tofile(self.root/'worlds.u16')
    def background(self,y):
        return self.opaque(fine(y.argmax(-1).cpu().numpy().astype('u1')))
    def portraits(self):
        more,extra=extra_faces()
        old=weave.fields
        try:
            weave.fields=formfields
            matrix=weave.identity(self,birds(),more)
        finally:weave.fields=old
        b=self.b
        for key in ['count','first','custom']:assert b[key]==matrix[key]
        for key in ['object','portraits','alternates']:b[key]=matrix[key]
        night=extra_faces(1)[0]
        v=formfields(self,torch.stack([x for code in night for x in night[code]]))
        b['night']={str(k):pack(v[i*3:i*3+3]) for i,k in enumerate(night)}
    @staticmethod
    def mask(x,y,variation=0,allowed=None):
        a=np.zeros((64,96),'u2')
        left,top=x-20,y-18
        v=np.arange(1,1441,dtype='u2').reshape(36,40)+3072+variation*1440
        i,j=max(top,0),max(left,0);s,t=min(64,top+36),min(96,left+40)
        a[i:s,j:t]=v[i-top:s-top,j-left:t-left]
        a[~allowed]=0
        return a
    def predicted(self,net,batch,align):
        xy=net.faces(batch)
        bg,fg=net.predict(batch).unbind(1)
        if align:
            for j,(x,y) in enumerate(xy):
                if x%2 or y%2:
                    for q in (bg,fg):q[j]=torch.roll(q[j],(-2*(y%2),-2*(x%2)),(0,1))
        a=bg*fg[...,16:];a[...,:16]+=fg[...,:16]
        allowed=(fg[...,16].reshape(-1,64,2,96,2).mean((2,4))>.91).cpu().numpy()
        return self.actor(a.argmax(-1).cpu().numpy().astype('u1')),allowed,xy
    def bodies(self):
        rows=self.plan['people']
        a=self.assign(np.fromfile(BASELINE/'actors.u16','<u2').reshape(-1,32,48))
        masks={}
        for kind in ['motion','motors','mammals','feathers']:
            ids=[i for i,r in enumerate(rows) if r['kind']==kind]
            t=Teacher('motions' if kind=='motion' else kind)
            print('Pose projection',kind,len(ids),flush=True)
            for ix in range(0,len(ids),16):
                j=ids[ix:ix+16]
                body,ok,xy=self.predicted(t,[rows[k] for k in j],True)
                a[j]=body
                for i,p,(x,y) in zip(j,ok,xy):
                    r=rows[i]
                    assert r['anchors']['face']==[x//2*2,y//2*2]
                    q=r['slot']%3+(3 if kind=='mammals' and r['action']=='sleeping' else 0)
                    masks[str(i)]=pack(self.mask(x//2*2,y//2*2,q,p))
        for i,r in enumerate(rows):
            if r['kind']!='relation':continue
            z=np.frombuffer(base64.b64decode(self.b['masks'][str(i)]),'<u2').reshape(32,48).astype('i4')-1
            g=z//384;v=z%384;y,x=v//24,v%24
            delta=np.array([[0,1],[48,49]])
            matrix=np.where(z[:,:,None,None]<0,0,((g*1536+y*96+x*2+1)[:,:,None,None]+delta))
            masks[str(i)]=pack(matrix.transpose(0,2,1,3))
        assert masks.keys()==self.b['masks'].keys()
        self.b['masks']=masks
        a.astype('<u2').tofile(self.root/'actors.u16')
    def tables(self):
        self.portraits();self.worlds();self.bodies();self.write()
        print('Condition fields frozen',self.root,flush=True)
    def transfer(self,rows):
        reader=lang.Reader(self.g)
        roles={};clouds={}
        for kind in ['feathers','mammals']:
            t=Teacher(kind)
            sets=list({form(r):r for r in rows if r['family']==kind}.values())
            for first in range(0,len(sets),16):
                group=sets[first:first+16]
                b,ok,xy=self.predicted(t,group,False)
                for r,z,p,(x,y) in zip(group,b,ok,xy):roles[form(r)]=z,p,x,y
        for key in ['seasons','valleys']:
            t=Teacher(key)
            batch=list({sky(r):dict(r,layout=r['worldLayout']) for r in rows if r['setting'] in t.d['vocab']['setting']}.values())
            for first in range(0,len(batch),20):
                group=batch[first:first+20]
                for r,q in zip(group,self.background(t.predict(group)[:,0])):clouds[sky(r)]=q
        actors={};draw=[]
        for r in rows:
            u=person(r)
            if u not in actors:
                a,p,x,y=roles[form(r)]
                v=r['layout']+(3 if r['family']=='mammals' and r['action']=='sleeping' else 0)
                self.b['masks']['-1']=pack(self.mask(x,y,v,p))
                i=r['legacyId']
                actors[u]=reader.overlay(a,(i,i,0),-1)
            fg=actors[u];bg=clouds[sky(r)]
            src=np.where(fg<R,fg,bg)
            edge=fg>R
            src[edge]=self.fusion[bg[edge],fg[edge]-R-1]
            draw.append(src)
        self.b['masks'].pop('-1')
        return np.stack(draw)
    def labels(self,split='train'):
        r=controls(corpus(split)[0])
        # Reload the sealed model rather than sharing fitted targets.
        self.p=get(self.root/'prior.json')
        self.g=self.p['composition'];self.b=self.g['stencil']
        q=self.transfer(r)
        assert q.max()<R and q.shape==(len(r),64,96)
        np.savez_compressed(self.root/(split+'-fields.npz'),r=q)
        print('Prepared',len(q),'dense conditioning fields',flush=True)
if __name__=='__main__':
    h=Fine('varfine')
    if '--held' in sys.argv:h.labels('test_transfer')
    else:
        if not (h.root/'extension.json').exists():h.tables()
        h.labels()
