"""Teacher-forced child recovery only. Every model receives the same held image encoded at 24×16. Never a free generation score."""
from reconsider import *
from calibration import PINS_HELD
METHODS_R=['nativePreview','mode','independent','blank','netMode','net','binary','edgeMode','edge',
           'netCold','edgeCold','netWarm','edgeWarm','binary@25','edge@25','binary20','edge20','encodedChild']
def observe(x,ref):
    # Compute F1 per frame, with the same palette and exact edge coordinates.
    stats=dict(pixel=(x==ref).mean((1,2)))
    for axis in [1,2]:
        a=x if axis==2 else x.transpose(0,2,1)
        b=ref if axis==2 else ref.transpose(0,2,1)
        pred=a[:,:,1:]!=a[:,:,:-1]
        gold=b[:,:,1:]!=b[:,:,:-1]
        tp=pred&gold
        ok=tp&(a[:,:,1:]==b[:,:,1:])&(a[:,:,:-1]==b[:,:,:-1])
        indices=np.arange(1,a.shape[2])
        for key,q in [('all',indices>0),('macro',indices%8==0),('fine',indices%8==4),('interior',indices%4!=0)]:
            for name,v in [('pred',pred),('gold',gold),('true',tp),('ink',ok)]:
                k=key+name
                stats[k]=stats.get(k,0)+v[:,:,q].sum((1,2))
    out=dict(pixel=stats['pixel'])
    for key in ['all','macro','fine','interior']:
        pred,gold,true,ink=[stats[key+name] for name in ['pred','gold','true','ink']]
        out[key+'F1']=2*true/np.maximum(1,pred+gold)
        out[key+'InkF1']=2*ink/np.maximum(1,pred+gold)
        out[key+'Precision']=true/np.maximum(1,pred)
        out[key+'Recall']=true/np.maximum(1,gold)
    return out
def run_reconstruction():
    for name,digest in PINS_HELD.items():verify((BANK if name=='calibration-coarse.u16' else DATA)/name,digest)
    verify(DATA/'calibration.u8','8f8dced4c2c7b4e04c250690bc94ef3d522068bf40ba50503bfc81c54ad23688')
    labels=[json.loads(s) for s in (DATA/'calibration.jsonl').read_bytes().splitlines()]
    names=read(SOURCE/'coarse/layout.json')['names']
    ids=np.array([names.index([r[k] for k in ('action','setting','light')]) for r in labels])
    truth=np.fromfile(DATA/'calibration.u8','uint8').reshape(-1,128,192)
    parent=np.fromfile(BANK/'calibration-coarse.u16','<u2').reshape(-1,16,24)
    child=np.fromfile(DATA/'calibration-fine.u16','<u2').reshape(-1,32,48)
    field=expand(parent)
    tape=np.random.default_rng(17316).integers(0,32,(*field.shape,2),dtype='uint16')
    previews=readtable(1,'net')[field,0,8]
    data={}
    for name in METHODS_R:
        if name=='nativePreview':z=previews
        elif name=='encodedChild':z=child
        else:z=sample(1,name,field,tape)
        rows=observe(image(z),truth)
        rows.update(token=(z==child).mean((1,2)),tokenDelta=(z!=previews).mean((1,2)))
        data[name]=rows
        print(name,*(round(float(rows[k].mean()),6) for k in ['pixel','allF1','allInkF1','macroF1','fineF1','interiorF1','token']),flush=True)
    np.savez_compressed(OUT/'recovery.npz',**{name+'__'+k:v for name,row in data.items() for k,v in row.items()})
    def summary(k,n):
        # Cluster by every represented public action, setting and lighting triple.
        active=np.unique(ids)
        boots=np.random.default_rng(734527).multinomial(len(active),np.full(len(active),1/len(active)),4000)
        record={}
        for metric,value in data[k].items():
            d=value-data[n][metric]
            row=np.array([d[ids==j].mean() for j in active])
            lo,hi=np.percentile(boots@row/len(active),[2.5,97.5])
            record[metric]=dict(delta=float(d.mean()),equalPrompt=float(row.mean()),lo=float(lo),hi=float(hi))
        return record
    pairs=[('net','mode'),('net','nativePreview'),('edge','net'),('edge','binary'),('edgeMode','mode'),
           ('edge@25','mode'),('edge@25','binary@25'),('edge20','binary20'),('edge20','edge')]
    save(ROOT/'recovery.json',dict(controls='teacher-forced encoded held parent',rows=len(labels),promptCount=int(len(np.unique(ids))),
        tape=hashlib.sha256(tape.tobytes()).hexdigest(),models={k:avg(row) for k,row in data.items()},
        paired={k+'__vs__'+n:summary(k,n) for k,n in pairs}))
if __name__=='__main__':
    preflight();style_preflight()
    run_reconstruction()
