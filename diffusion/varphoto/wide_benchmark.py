"""Unranked paired input benchmark of the actual TrueType fonts."""
from wide_show import *
from numerical import meaning
def stats(items):
    raw=np.array([r[0]for r in items],dtype='f')
    x=raw.reshape(-1,8,16,12,16,3).mean((2,4))
    l=x@np.array([.299,.587,.114])
    edges=np.concatenate([np.diff(l,axis=1).reshape(len(l),-1),np.diff(l,axis=2).reshape(len(l),-1)],axis=1)
    loc=l.reshape(len(l),-1);loc-=loc.mean(1,keepdims=True)
    xy=np.triu_indices(len(l),1)
    def dist(v):return np.sqrt(((v[:,None]-v[None,:])**2).mean(axis=-1))[xy]
    d=dist(loc);e=dist(edges)
    controls=set((r[1]['choices']['states'][2])for r in items)
    return dict(globalChoices=len(controls),pairs=len(d),coarseLumaRMSE=round(float(d.mean()),3),
                edgeRMSE=round(float(e.mean()),3),lowLumaVariationPairs=int((d<8).sum()),
                verySimilar=int(((d<8)&(e<10)).sum()))
def sheet(dst,key,prompt,cells,headers):
    m=2
    pic=Image.new('RGB',(1230,94+len(cells)*316+53),'#101922')
    d=ImageDraw.Draw(pic)
    d.text((17,11),'Same prompt    /    “'+prompt+'”',font=font(27,True),fill='#f7f7ef')
    d.text((18,54),'Same seeds 0–15, no ranking. Each frame is shaped in its own font from the words and the seed.',font=font(16),fill='#92e5c4')
    for j,title in enumerate(headers):
        top=92+316*j
        d.text((17,top),title,font=font(17,True),fill='#e1f3f9')
        for i,(pix,meta) in enumerate(cells[j]):
            x=17+i%8*150;y=top+33+i//8*138
            pic.paste(Image.fromarray(pix).resize((144,96),Image.Resampling.LANCZOS),(x,y))
            d.text((x+1,y+99),f"Seed {meta['seed']:02d}",font=font(13),fill='#a1b4bc')
    d.text((17,pic.height-48),'Native resolution 192 × 128. Thumbnails reduced for comparison. Full frames, noise hashes and controls saved alongside.',font=font(15),fill='#bcd2d6')
    pic.save(dst/(key+'.png'))
def compare(a):
    dst=WIDE/verify_name(a.out)
    assert not dst.exists()
    models=[Iris(LAB/verify_name(name),trace=False)for name in a.models]
    names=[read(m.d/'wide-plan.json')['classes']for m in models]
    plans=[read(m.d/'wide-plan.json')for m in models]
    headers=[plan.get('edition','Harbor')+'    ·    '+str(len(plan['classes']))+' subjects    /    '+label for plan,label in zip(plans,a.models)]
    rec=dict(models={k:sha(m.d/'Latent.ttf')for k,m in zip(a.models,models)},seeds=list(range(16)),cases={})
    dst.mkdir()
    for k in NOTICES:shutil.copyfile(models[-1].d/k,dst/k)
    for key in a.names:
        phrase=models[-1].prior['prompts'][names[-1].index(key)]
        cells=[];record={}
        for i,m in enumerate(models):
            if key not in names[i]:continue
            assert meaning(m.b,phrase)==(names[i].index(key),0)
            row=[obtain(m,phrase,seed) for seed in range(16)]
            cells.append(row)
            if len(cells)>1:assert all(x[1]['tape']==y[1]['tape']for x,y in zip(cells[0],row))
            record[a.models[i]]=dict(measure=stats(row),records=[r[1]for r in row])
        sheet(dst,key,phrase,cells,[headers[i] for i in range(len(a.models))if key in names[i]])
        np.save(dst/(key+'.npy'),np.array([[r[0]for r in t]for t in cells]))
        rec['cases'][key]=record
        print(key,[(v['measure']['globalChoices'],v['measure']['verySimilar'])for v in record.values()],flush=True)
    g.put(dst/'results.json',rec)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('out');p.add_argument('--models',nargs='+',required=True)
    p.add_argument('--names',nargs='+',required=True)
    compare(p.parse_args())
