"""Share trained environment fields across animal prompts inside native OpenType.

The environment is an independent conditioning variable, applied before
masked diffusion. A second offline teacher estimates silhouettes, used only
for assigning latent conditioning sites. Training transforms are logged.
"""
from wide_native import *
from wide_fidelity import FidelityFitter,controls
from wide_frame import prepare
from wide_cut import KEY,VERSION,STORE
from scipy import ndimage
DATA=ROOT/'broad/reference/r1'
MATTES=STORE/'r1'
PILOT='fox tiger frog cow elephant zebra'.split()
PILOT_SOURCES={'beach':['beach-00'],'forest':['forest-00'],'mountains':['mountain-00'],
               'field':['garden-00'],'desert':['desert-00'],'snow':['forest-02'],
               'city':['city-00'],'autumn':['forest-03'],'water':['lake-00'],'sunset':['sunset-00']}
def condition_labels(groups):
    result={}
    for k,names in groups.items():
        for s in names:
            assert s not in result
            result[s]=k
    return result
def fields(prior,fitter,groups):
    worlds=[];ids={};records=[]
    for name,ls in groups.items():
        ids[name]=[]
        for key in ls:
            p=DATA/(key+'.npy')
            check(sha(p)==read(p.with_suffix('.json'))['file'],'Training group changed')
            x,boxes=prepare(np.load(p))
            latent=fitter.project(x.mean(1,dtype='f'))
            ids[name].extend([len(worlds),len(worlds)+1])
            worlds.extend(latent)
            records.append(dict(key=key,cue=name,raw=sha(p),boxes=boxes,latent=sha(latent)))
    b=prior['ring']
    b['M']=len(worlds)
    assert 1<len(worlds)<=64
    def weights(cue):
        available=ids.get(cue,list(range(len(worlds))))
        return [available[i%len(available)]for i in range(32)]
    b['background']=[weights(t)for t in ['']+b['atmospheres']]
    return np.asarray(worlds,dtype='<u2'),records

def add_masks(model,key,slot):
    name=f'{key}-{slot:02d}'
    a=MATTES/(name+'.npz')
    f=DATA/(name+'.npy')
    with np.load(a,allow_pickle=False) as rec:
        assert rec['digest'].item()==sha(f)
        alphas=rec['alpha']
    raw=np.load(f)
    images=raw.mean(1,dtype='f')
    assert alphas.shape==(2,128,192)
    # A two-pixel block is the smallest conditional unit. Suppress isolated
    # foreground predictions, and remove background bleeding into its edge.
    code=[];sizes=[]
    for alpha,x in zip(alphas,images):
        cover=alpha.reshape(64,2,96,2).mean((1,3))
        keep=cover>=.485
        lab,parts=ndimage.label(keep,structure=np.ones((3,3),'u1'))
        counts=np.bincount(lab.ravel())
        keep&=(counts[lab]>=5)
        assert .03<keep.mean()<.88,(name,keep.mean())
        inside=alpha>=.68
        pick=ndimage.distance_transform_edt(~inside,return_distances=False,return_indices=True)
        adjusted=x[tuple(pick)]
        clean=x*alpha[...,None]+adjusted*(1-alpha[...,None])
        field=model.project(clean[None])[0]
        field[~keep]=4096
        code.append(field)
        sizes.append(int(keep.sum()))
    return np.stack(code)[[0,0,1,1]],dict(key=name,matte=sha(a),source=sha(f),sites=sizes)

def build_world(src,out,keys,groups,depth):
    assert src!=out and src.is_relative_to(LAB) and out.is_relative_to(LAB)
    plan=read(src/'wide-plan.json')
    check(plan.get('retrained') and plan.get('fit')=='calibrated' and plan.get('compact'),'Need a fresh tied source')
    check(not plan.get('worldCues'),'Do not stack world builds')
    prior=read(src/'prior.json');ring=prior['ring']
    out.mkdir()
    for k in COMPONENTS+['codec.json']:
        if k!='world.u16':shutil.copyfile(src/k,out/k)
    fitter=FidelityFitter(threads=2,risk=1.35,contrast=1.35,luma=.75,sharpen=1.12,locked=True)
    worlds,plates=fields(prior,fitter,groups)
    worlds.tofile(out/'world.u16')
    plan['worldCues']={};mappings=[]
    with (out/'clusters.u16').open('xb')as stream:
        with (src/'clusters.u16').open('rb')as r:shutil.copyfileobj(r,stream)
        for key in keys:
            i=plan['classes'].index(key)
            spec=plan['additions'][i];assert spec['name']==key
            new=[t for t in groups if t not in spec['cues'] and t in ring['atmospheres']]
            if not new:continue
            gid=len(ring['even']); cols=2*gid
            grid,meta=add_masks(fitter,key,0)
            grid.tofile(stream)
            even,bridge,wings=controls(True)
            ring['even'].append((even+cols).tolist())
            ring['wings'].extend((wings+cols).tolist())
            ring['bridge'].extend((bridge+cols).tolist())
            for t in new:
                ring['byScene'][i][ring['atmospheres'].index(t)+1]=[gid]*32
            spec['cues']+=new
            plan['worldCues'][key]=new
            mappings.append(dict(label=key,style=gid,cues=new,field=sha(grid),**meta))
    total=len(ring['even']);assert total==plan['total']+len(mappings)
    ring['latents']=2*total
    prior['globalCounts']=[1]*(4*total)
    write(out/'prior.json',prior)
    plan.update(total=total,spatial=sha(out/'clusters.u16'),prior=sha(out/'prior.json'))
    plan['sharedComponents']['world.u16']=sha(out/'world.u16')
    plan['worldFit']=dict(teacher=KEY,revision=VERSION,source=read(src/'wide-built.json')['font'],
                          worlds=len(worlds),checksum=sha(out/'world.u16'),plates=plates,links=mappings)
    for name in ['wide_compact.mjs','wide_world.py','wide_native.py','wide_cut.py','wide_frame.py']:
        plan['code'][name]=sha(HERE/name)
    write(out/'wide-plan.json',plan)
    from wide_compact import compile_compact
    compile_compact(out)
    if depth!='none':validate(out,depth)
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('source');cli.add_argument('output')
    cli.add_argument('--animals',nargs='+',default=PILOT)
    cli.add_argument('--test',choices=['none','smoke','standard','deep'],default='smoke')
    a=cli.parse_args()
    assert all(re.fullmatch(r'[a-z0-9-]+',k)for k in (a.source,a.output))
    with threadpool_limits(limits=1):build_world(LAB/a.source,LAB/a.output,a.animals,PILOT_SOURCES,a.test)
