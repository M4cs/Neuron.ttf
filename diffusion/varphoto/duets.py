"""Prepare two compatible neighborhoods for each coarse style from the same
TRAIN bank. No held photos or evaluator noise. Never changes an existing fit.
"""
from numerical import *
from scipy.optimize import linear_sum_assignment
import shutil
def low(x):
    return x.astype('f').reshape(len(x),16,4,24,4,3).mean((2,4))
def distance(a,b):
    return np.sqrt(np.square(a[:,None]-b[None]).reshape(len(a),len(b),-1).mean(-1))
def select(source='bs3b',out='duet'):
    d=PH/'lumen'/source;folder=d.parent/out
    assert d!=folder and folder.parent==d.parent
    folder.mkdir(exist_ok=True)
    sel=read(d/'selection.json')
    bank=d.parent/sel['parent']
    assert set(sel['decisions'])=={'cat','dog'}
    guide=read(bank/'run.json')
    for f in ['COMMONS-CREDITS.txt','TF-FLOWERS-CREDITS.txt','LICENSE-Metadata.txt']:shutil.copyfile(d/f,folder/f)
    image=Image.new('RGB',(8*135+4,100+8*205),'#102129')
    draw=ImageDraw.Draw(image)
    draw.text((8,8),'Teacher draws for the two-branch experiment     /     cat, then dog     /     top original, bottom alternative',fill='white',font=typography(18,True))
    partner={};remarks={}
    for idx,k in enumerate(('cat','dog')):
        fn=bank/(k+'.npz')
        assert sha(fn.read_bytes())==sel['bank']['sha'][k]
        inp=np.load(fn);x=inp['x'];seeds=inp['ids'];cfg=inp['cfg'];s=inp['s']
        col=list(guide['words']).index(k)
        margin=s[:,col]-np.delete(s,col,axis=1).max(1)
        match=read(d/(k+'-matches.json'))
        used={r['seed'] for r in sel['decisions'][k]}
        other=[r for r in match if r['seed'] not in used and r['registered']['score']<=sel['maxRegistered'] and r['rgb']['rmse']>=sel['minRMSE']]
        orig=[r['index'] for r in sel['decisions'][k]]
        pos={v:i for i,v in enumerate(seeds)}
        alt=[pos[r['seed']] for r in other]
        assert all(sha(x[i])==r['hash'] for r,i in zip(other,alt))
        a,b=low(x[orig]),low(x[alt])
        globalRGB=distance(a,b)
        def luma(v):
            y=v@np.array([.299,.587,.114],'f')
            return (y-y.mean((1,2),keepdims=True))/np.maximum(4.,y.std((1,2),keepdims=True))
        shape=distance(luma(a)[:,4:12,6:18],luma(b)[:,4:12,6:18])
        sim=inp['z'][orig]@inp['z'][alt].T
        # Pair subjects with fairly similar pose, leaving visible differences
        # in framing, markings and setting.
        rank=np.array([r['query'] for r in other])/len(match)
        cost=(globalRGB-44)**2/625+.95*(shape-.73)**2+.5*rank[None,:]-.55*margin[alt][None,:].clip(-4,2)
        cost+=4*np.abs(sim-.79)+4*(sim>.94)+5*(globalRGB<24)
        ix,ids=linear_sum_assignment(cost)
        assert np.array_equal(ix,np.arange(32))
        use=np.array(alt)[ids]
        assert len(set(orig)|set(use))==64
        partner[k]=[dict(seed=int(seeds[i]),index=int(i),cfg=float(cfg[i])) for i in use]
        remarks[k]=dict(choices=ids.tolist(),RMS=globalRGB[ix,ids].tolist(),center=shape[ix,ids].tolist(),score=margin[use].tolist(),
                high=max(float(other[j]['registered']['score']) for j in ids),accepted=int((margin[use]>0).sum()))
        print(k,'margin>0',remarks[k]['accepted'],'of 32','RMS',np.percentile(globalRGB[ix,ids],[0,50,100]),'max original similarity',remarks[k]['high'])
        for j,(p,q) in enumerate(zip(orig,use)):
            u=7+(j%8)*135;v=40+(idx*4+j//8)*205
            draw.text((u,v),k+'   '+str(j),fill='#b3dcdc',font=typography(14))
            for r,h in enumerate([p,q]):image.paste(Image.fromarray(x[h]).resize((132,88),Image.Resampling.NEAREST),(u,v+20+r*91))
    draw.text((8,image.height-31),'Private offline teacher study    /    TF Flowers CC BY 2.0    ·    PD12M Commons CC0    ·    Adjacent notices',fill='white',font=typography(15))
    image.save(folder/'choices.png')
    meta=dict(sel,alternatives=partner,notes=remarks,parentSelection=source,shaParent=sha((d/'selection.json').read_bytes()))
    if (folder/'selection.json').exists():assert read(folder/'selection.json')==meta
    else:put(folder/'selection.json',meta)
if __name__=='__main__':select(*sys.argv[1:])
