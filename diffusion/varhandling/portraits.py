"""Offline registration QA only. Read existing portrait networks on CPU. Training never imports this."""
from pathlib import Path
import os,sys,json
for key in ('OMP','MKL','OPENBLAS'): os.environ[key+'_NUM_THREADS']='1'
os.environ['CUDA_VISIBLE_DEVICES']=''
ROOT=Path(__file__).resolve().parent
D=ROOT.parent
sys.path[:0]=[str(D/'latent'),str(D)]
from PIL import Image,ImageDraw
import numpy as np
def make():
    import torch, wondercast as wc,varroles as vr
    from varplanes import Artwork
    from varbodies.field import load as fields
    import varbodies as vb
    torch.set_num_threads(1)
    def read(n,f):
        with np.load(f) as z:n.load_state_dict({k:torch.as_tensor(z[k]) for k in n.state_dict()})
        return n.eval()
    def crop(y,x=48,t=24):
        return torch.roll(y,shifts=(36-2*int(t),40-2*int(x)),dims=(0,1))[:72,:80].argmax(-1).numpy().astype('u1')
    faces={}
    role=read(vr.Anatomy(),vr.DIR/'role.npz')
    d=vr.get(vr.DIR/'role.json')
    rows=[]
    natural={'robot':'silver','wizard':'purple','cat':'golden','fox':'red','toad':'green','red panda':'red','rabbit':'blue'}
    for name,r in wc.ACTORS.items():
        for design in r['train']:
            col=natural[name]
            if col not in r['colors']:col=r['colors'][0]
            rows.append(dict(actor=name,action='pouring',design=design,gesture=0,canvas=None,color=col))
    with torch.inference_mode():
        tags,values=vr.inputs(rows,d)
        for row,pt,f in zip(rows,tags,values):
            pos=torch.arange(6144,dtype=torch.int32)
            logits=role(pos,torch.full_like(pos,3),torch.IntTensor(pt[3]).expand(6144,-1,-1),torch.IntTensor(f[3]).expand(6144,-1))
            y=logits.view(64,96,2,2,17).transpose(1,2).reshape(128,192,17)
            k=row['actor']
            faces.setdefault(k,[]).append(crop(y,*pt[3,0]))
        for name,nouns in [('aviary',['kingfisher','pelican']),('muzzles',['dog'])]:
            folder=vr.DATA/name
            p=vr.get(folder/'fit.json')
            n=read(Artwork(p),folder/'teacher.npz')
            for noun,design in p['structures']:
                if noun not in nouns:continue
                a=[noun,design,0,0]
                tag=[p['structures'].index(a[:2]),p['detail'].index(a[:3])]+[p['vocab'][k].index(v) for k,v in zip(p['keys'],a)]
                x=n(torch.IntTensor(tag).expand(6144,-1),torch.arange(6144,dtype=torch.int32))
                y=x.view(64,96,p['channels'],2,2,17)[:,:,0].transpose(1,2).reshape(128,192,17)
                faces.setdefault('bird' if noun=='kingfisher' else noun,[]).append(crop(y))
        if 'bear' in vb.FACE_IDS:
            _,predict=fields()
            face=vb.place(predict(vb.FACE_IDS['bear']),'bear',48,24)
            faces['bear']=[crop(torch.as_tensor(face))]
    return {k:np.stack(v) for k,v in faces.items()}
def inspect():
    faces=make()
    np.savez_compressed(ROOT/'portrait-cache.npz',**faces)
    colors=np.uint8(json.loads((D/'wondercast/freeze.json').read_bytes())['palette']+[[216,190,160]])
    out=Image.new('RGB',(880,204*3),'#dddddd');pen=ImageDraw.Draw(out)
    for j,(name,items) in enumerate(faces.items()):
        for i,img in enumerate(items):
            y,x=np.where(img!=16)
            xx=j*80;yy=i*204
            pts=(int(x.min()-40),int(y.min()-36),int(x.max()-40),int(y.max()-36))
            print(name,i,pts)
            out.paste(Image.fromarray(colors[img]),(xx,yy))
            pen.text((xx+1,yy+74),name,fill='black')
            pen.line((xx+40,yy+35,xx+40,yy+37),fill='red')
    out.resize((1760,1224),Image.Resampling.NEAREST).crop((0,0,1760,1000)).save(ROOT/'portrait-grid.png')
if __name__=='__main__':inspect()

