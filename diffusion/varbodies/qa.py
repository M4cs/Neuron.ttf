"""Replay trained field, check all Wondercast training anchor placements and render QA."""
from field import HERE,D,load,CHECKSUM
from pathlib import Path
import json,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
from hashlib import sha256
sys.path.insert(0,str(D))
import varbodies as vb
def parity(lex,field):
    import torch
    sys.path.insert(0,str(D/'latent'))
    import varsemantic as vs
    torch.set_num_threads(1)
    labels,net=vs.load('cpu')
    assert lex==labels
    maxdiff=0.
    with torch.no_grad():
        for i in vb.FACE_IDS.values():
            z=net(torch.full((1536,),i,dtype=torch.long),torch.arange(1536))
            p=z.view(32,48,2,2,17).transpose(1,2).reshape(64,96,17).softmax(-1).numpy()
            x=field(i)
            assert (x.argmax(-1)==p.argmax(-1)).all()
            maxdiff=max(maxdiff,float(np.abs(x-p).max()))
    print('Trained CPU parity, max probability error',maxdiff)
    return dict(maxAbs=maxdiff,modeMismatches=0,cells=len(vb.FACES)*6144)
def test(replay=False):
    lex,field=load()
    for name,h in vb.PLAN['notices'].items():
        assert sha256((HERE/'notices'/name).read_bytes()).hexdigest()==h
    source=D/'wondercast/out2x/rows.jsonl'
    sample=[json.loads(x) for x in source.read_bytes().splitlines()]
    rows=[r for r in sample if r['split']=='train']
    points=sorted({(*r['anchors']['face'],r['facing']) for r in rows})
    metrics=dict(checkpoint=CHECKSUM,wondercastRowsSHA256=sha256(source.read_bytes()).hexdigest(),
                 uniquePositions=len(points),sourceRows=len(rows),faces={})
    if replay:metrics['torch']=parity(lex,field)
    pal=np.vstack([vb.PALETTE,[191,203,211]]).astype('u1')
    art=Image.new('RGB',(1216,8*136+72),'#f7f4ed')
    d=ImageDraw.Draw(art)
    d.text((18,10),'32 animal portraits from the trained noun field   /   96 x 64 and 192 x 128',font=ImageFont.load_default(size=24),fill='#191520')
    d.text((20,41),'Matched size   /   eye line and neck joint on the 96-unit stage   /   field modes before body placement',font=ImageFont.load_default(size=16),fill='#585462')
    blank=np.zeros((64,96,17),'f4');blank[...,16]=1
    modes={1:[],2:[]}
    for i,(noun,idx) in enumerate(vb.FACE_IDS.items()):
        prob=field(idx)
        x,y=53,22
        assert vb.profile(idx)['name']==lex[idx]['name']

        u=(i%4)*304+12;v=72+(i//4)*136
        d.text((u,v+106),noun,font=ImageFont.load_default(size=16),fill='#191520')
        f=metrics['faces'][noun]={}
        for scale in (1,2):
            assert (vb.place(blank,noun,x,y,scale=scale)[...,16]==1).all()
            base=vb.place(prob,noun,x,y,scale=scale)
            rev=vb.place(prob,noun,95-x,y,facing='right',scale=scale)
            assert np.allclose(base,rev[:,::-1],atol=1e-5)
            assert np.allclose(base.sum(-1),1)
            img=base.argmax(-1).astype('u1')
            modes[scale].append(img)
            crop=img[(y-16)*scale:(y+12)*scale,(x-17)*scale:(x+17)*scale]
            rendered=Image.fromarray(pal[crop]).resize((119,98),Image.Resampling.NEAREST)
            off=u+(scale-1)*140
            art.paste(rendered,(off+6,v))
            for lo,hi in [(off,off+5),(off+125,off+130)]:
                d.line((lo,v+57,hi,v+57),fill='#247b8c',width=2)
                d.line((lo,v+89,hi,v+89),fill='#dd522d',width=2)
            a=vb.anchors(noun,x,y)
            ys,xs=np.where(img!=16)
            out=f[str(scale)]=dict(width=int(np.ptp(xs)+1),height=int(np.ptp(ys)+1),
                leftEye=a['leftEye'],rightEye=a['rightEye'],intact=0,eyes=0,neck=0,noBorder=0)
            for xx,yy,side in points:
                p=vb.place(prob,noun,xx,yy,facing=side,scale=scale)
                t=vb.anchors(noun,xx,yy,facing=side)
                def patch(name,rad):
                    ux,uy=[round((s+.5)*scale-.5) for s in t[name]]
                    return p[uy-rad:uy+rad+1,ux-rad:ux+rad+1]
                # Both eyes need visible dark detail at the projected landmark.
                eyes=all(np.any(patch(k,scale).argmax(axis=-1)<2) for k in ['leftEye','rightEye'])
                neck=patch('neck',0)[...,16].max()<.5
                border=all(z.min()>.95 for z in (p[0,:,16],p[-1,:,16],p[:,0,16],p[:,-1,16]))
                out['eyes']+=int(eyes);out['neck']+=int(neck);out['noBorder']+=int(border)
                out['intact']+=int(neck and eyes and border)
            assert out['intact']==len(points),(noun,scale,out)
    metrics['diversity']={}
    for scale,panels in modes.items():
        stats=metrics['diversity'][str(scale)]={}
        for label,data in [('mode',panels),('mask',[im<16 for im in panels])]:
            groups={}
            for noun,z in zip(vb.FACES,data):groups.setdefault(z.tobytes(),[]).append(noun)
            distance,n,m=min((int(np.count_nonzero(a!=b)),vb.FACES[i],vb.FACES[j])
                             for i,a in enumerate(data) for j,b in enumerate(data) if i<j)
            stats[label]=dict(unique=len(groups),closest=[n,m],differentCells=distance,
                              collisions=[v for v in groups.values() if len(v)>1])
        assert stats['mode']['unique']==len(vb.FACES)
    art.save(HERE/'qa.png')
    (HERE/'qa.json').write_bytes((json.dumps(metrics,indent=1)+'\n').encode())
    print('Intact',sum(o['intact'] for f in metrics['faces'].values() for o in f.values()),'/',len(vb.FACE_IDS)*2*len(points))
if __name__=='__main__':test('--torch' in sys.argv)

