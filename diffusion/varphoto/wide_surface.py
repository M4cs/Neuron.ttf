"""Train a factorized foreground, contact and environmental light model.

Ground placement and attenuation are geometric priors. The silhouette model
is offline, as are camera scaling, exposure clustering and patch assignment.
The shaper samples independent scene and body latents and joins the resulting
conditions, including the two shadow levels, before the 16-step sampler.
"""
from wide_world import *
from wide_shadow import compile_shadow
from wide_active import GROUND,FLIERS,ACTION,jobs
from wide_ground import LABELS as PLACES
from wide_animals import pair as animal_pair
from wide_roster import ANIMALS
from wide_distill import design
from PIL import Image
def ground_sources():
    return {k:[f'plate-{k}-{n:02d}'for n in (0,1)] for k in PLACES}

def lights(fields,places,levels):
    # Learn a small exposure codebook from the sampled scenery. Surround
    # and ground light are estimated separately; clip extreme shifts so a
    # very dark background does not erase the subject's silhouette.
    def robust(x):return np.mean(np.clip(x,20,225),axis=(0,1,2))
    v=np.array([.64*robust(fields[ids,48:112])+.36*robust(fields[ids,:68])for ids in places.values()])
    z=np.log(v+8);z-=np.median(z,0)
    e=z.mean(1,keepdims=True)
    f=np.concatenate([e*.8,(z-e)*1.7],1)
    proto=[np.argmin((f*f).sum(-1))]
    for _ in range(levels-1):
        d=np.square(f[:,None]-f[proto]).sum(-1).min(-1)
        proto.append(int(np.argmax(d)))
    centers=f[proto]
    for _ in range(12):
        groups=np.argmin(np.square(f[:,None]-centers).sum(-1),1)
        centers=np.array([f[groups==j].mean(0)for j in range(levels)])
    state=[]
    for j in range(levels):
        q=z[groups==j].mean(0)
        light=np.exp(q.mean()*.57+(q-q.mean())*.58).clip(.55,1.17)
        state.append(dict(gain=light.astype('f').tolist(),settings=[label for i,label in enumerate(places) if groups[i]==j]))
    return state,{k:int(g)for k,g in zip(places,groups)}

def environment(prior,fitter,sources,levels):
    images=[];ids={};records=[]
    for key,ls in sources.items():
        ids[key]=[]
        for name in ls:
            f=DATA/(name+'.npy')
            receipt=read(f.with_suffix('.json'));check(sha(f)==receipt['file'],'Changed input')
            p=receipt['plan']
            plan,jobs0=design(p['cls'],p['slot'],p['rho'],len(p['jobs'])//2)
            check(plan==p['conditioning'] and [list(r[1:])for r in jobs0]==p['jobs'],'Changed scenery captions')
            raw,boxes=prepare(np.load(f),detect=True)
            ids[key].extend([len(images),len(images)+1])
            images.extend(raw.mean(1,dtype='f'))
            records.append(dict(key=name,cue=key,raw=sha(f),crops=boxes))
    images=np.stack(images)
    check(len(images)<=64,'Excessive backgrounds')
    learned,index=lights(images,ids,levels)
    # Two shadow strengths darken only selected ground sites.
    planes=np.array([fitter.project(images*s) for s in (1.,.84,.61)],dtype='<u2')
    b=prior['ring'];b['M']=len(images);b['shadowPlanes']=3
    def row(t):
        pool=ids.get(t,list(range(len(images))))
        return [pool[j%len(pool)]for j in range(32)]
    b['background']=[row(t)for t in ['']+b['atmospheres']]
    return planes,records,learned,index

def parts(alpha):
    y,x=np.where(alpha>.45)
    if len(x)<400:return None
    blobs,n=ndimage.label(alpha>.45,np.ones((3,3),bool))
    mass=np.bincount(blobs.ravel())
    roi=(blobs>0)&(mass[blobs]>max(12,.012*len(x)))
    y,x=np.where(roi)
    if len(y)<400 or roi.mean()>.80:return None
    return roi, (int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1))

def shade(keep,kind):
    yy,xx=np.indices((64,96))
    y,x=np.nonzero(keep)
    low=y.max();span=x.max()-x.min()+1
    if kind in ('close','fly'):return np.zeros_like(keep,'u2')
    # Flatten a soft projection of the body onto its ground plane, then
    # strengthen the shadow directly underneath grounded limbs.
    contact=np.zeros_like(keep,'f')
    bottom=np.max(np.where(keep,yy,-100),axis=0)
    feet=np.where(bottom>low-max(3,(low-y.min()+1)*.14))[0]
    center=low+1 if kind=='ground' else 55
    projection=np.zeros_like(contact)
    np.add.at(projection,(np.clip((center-(low-y)*.054).astype(int),0,63),
                          np.clip((x+(low-y)*.15).astype(int),0,95)),1.)
    p=ndimage.gaussian_filter(projection,(1.08,1.85))
    p=p/max(1e-4,float(p.max()))
    if kind=='ground':
        for u in feet:
            contact[min(63,bottom[u]+1),u]=1
    c=ndimage.gaussian_filter(contact,(.78,1.05))
    c=c/max(.18,float(c.max()))
    density=.72*p+.96*c
    return ((density>.19).astype('u2')+(density>.90).astype('u2'))

def move(x,a,action):
    info=parts(a)
    if info is None:return None
    roi,rect=info
    l,t,r,b=rect
    # Do not leave straight portrait crop lines suspended in mid-air.
    cutbottom=b>=127 and roi[-2:].sum()>9
    cutside=(l<=1 and roi[:,:2].sum()>10)or(r>=191 and roi[:,-2:].sum()>10)
    cuttop=t<=1 and roi[:2].sum()>10
    if cutbottom or cutside or cuttop:
        kind='close'
        if cutside and not cutbottom and action not in ('flying','jumping'):return None
        if cutside and cuttop and cutbottom:return None
        scale=1.;dx=dy=0.
    else:
        kind='fly' if action=='flying' else 'jump' if action=='jumping' else 'ground'
        scale=min(1.18,151/(r-l),97/(b-t))
        dx=96.-scale*(l+r)/2.
        dy=(62.-scale*(t+b)/2. if kind=='fly' else (90 if kind=='jump' else 112)-scale*b)
        if scale*(b-t)<42 and scale*(r-l)<68:return None
        # Keep the complete subject in frame.
        dy=max(3-scale*t,dy)
    corrected=np.where(ndimage.maximum_filter(roi,size=7),a,0.).astype('f')
    pick=ndimage.distance_transform_edt(~(corrected>.65),return_indices=True,return_distances=False)
    x=x*corrected[...,None]+x[tuple(pick)]*(1-corrected[...,None])
    if scale!=1. or dx!=0 or dy!=0:
        y,u=np.indices((128,192))
        idx=[(y-dy)/scale,(u-dx)/scale]
        corrected=ndimage.map_coordinates(corrected,idx,order=1,mode='constant')
        x=np.stack([ndimage.map_coordinates(x[...,c],idx,order=1,mode='nearest')for c in range(3)],2)
    keep=corrected.reshape(64,2,96,2).mean((1,3))>.49
    if keep.sum()<130:return None
    shadows=shade(keep,kind)
    return x,keep,shadows,dict(mode=kind,bounds=rect,scale=float(scale),offset=[float(dx),float(dy)],
                               area=int(keep.sum()),shaded=int(((~keep)&(shadows>0)).sum()))

def cut(name,action):
    f=DATA/(name+'.npy');p=MATTES/(name+'.npz')
    if not p.is_file() or not f.is_file():return None
    with np.load(p,allow_pickle=False)as z:
        assert z['digest'].item()==sha(f)
        alphas=z['alpha']
    raw=np.load(f);images=raw.mean(1,dtype='f')
    capture=[]
    for x,a in zip(images,alphas):
        y=move(x,a,action)
        if y is None:return None
        capture.append(y)
    return capture,dict(source=sha(raw),container=sha(f),matte=sha(p),reference=name,geometry=[r[3]for r in capture])
def relight(capture,light,fitter):
    gain=np.array(light['gain'],'f')
    x=np.array([v[0]for v in capture])
    v=fitter.project((x*gain[None,None,None]).clip(0,255))
    for field,(_,keep,levels,_)in zip(v,capture):
        field[~keep]=4096+levels[~keep]
    return v[[0,0,1,1]]

def finish_routes(plan,b,groups):
    """Link incomplete requests only after *all* exact masters have been assigned.

    World selection runs independently of the animal table. Copying only
    the style indices silently changes the scenery in a winter → snow
    approximation. Require an exact match of both native controls.
    """
    names=b['atmospheres']; audit={}
    def col(s):return 1+names.index(s)
    for i,k in enumerate(plan['classes']):
        spec=plan['additions'][i];table=b['byScene'][i]
        back=b['background'];available=set(spec['cues'])
        fallback=spec.setdefault('fallbacks',{})
        scene=set(plan['worldCues'].get(k,[]))
        def mirror(label,target):
            if target in fallback:target=fallback[target]
            assert target in available and target not in fallback,(label,target,k)
            table[col(label)]=list(table[col(target)])
            if target in scene:
                scene.add(label)
                if label not in groups and '+' not in label:
                    back[col(label)]=list(back[col(target)])
                assert back[col(label)]==back[col(target)],(k,label,target)
            else:scene.discard(label)
            fallback[label]=target;available.add(label)
        for cue,target in list(fallback.items()):
            if '+' not in cue:mirror(cue,target)
        for x,y,j in b['combinations']:
            tag=names[j];action=names[x];place=names[y]
            if tag in available and tag not in fallback:continue
            target=next((z for z in (action,place) if z in available and z not in fallback),None)
            if target is None:target=next((z for z in (action,place) if z in available),None)
            if target:mirror(tag,target)
        if scene:plan['worldCues'][k]=[s for s in names if s in scene]
        spec['cues']=[s for s in names if s in available]
        audit[k]=dict(approximate=len(fallback),exact=len(available)-len(fallback),
                      joint=sum('+' in v and v not in fallback for v in available))
    # A late alias change must never disturb an earlier animal.
    for i,spec in enumerate(plan['additions']):
        table=b['byScene'][i]
        scene=set(plan['worldCues'].get(spec['name'],[]))
        for label,target in spec['fallbacks'].items():
            assert table[col(label)]==table[col(target)]
            assert (label in scene)==(target in scene)
            if target in scene:assert b['background'][col(label)]==b['background'][col(target)]
    return audit

def assemble(a):
    src=LAB/a.source;out=LAB/a.output
    assert all(re.fullmatch('[a-z0-9-]+',q) for q in [a.source,a.output])
    plan=read(src/'wide-plan.json')
    check(plan.get('retrained') and plan['fit']=='calibrated' and plan.get('compact'),'Use tied retrained source')
    check(plan['edition']=='Animals' and not plan.get('worldFit'),'Expected first Animals bank')
    prior=read(src/'prior.json');b=prior['ring']
    check(sha(src/'clusters.u16')==plan['spatial'] and b.get('compactFlat'),'Parent fields mismatch')
    out.mkdir()
    for k in COMPONENTS+['codec.json']:
        if k!='world.u16':shutil.copyfile(src/k,out/k)
    fitter=FidelityFitter(threads=2,risk=1.35,contrast=1.35,luma=.75,sharpen=1.12,locked=True)
    groups=PILOT_SOURCES if a.pilot else ground_sources()
    worlds,plates,learned,index=environment(prior,fitter,groups,a.levels)
    worlds.tofile(out/'world.u16')
    names=b['atmospheres'];b['combinations']=[]
    if a.balanced:
        # Select a different pair of quantile bits in the TTF. With the
        # documented text tape this spans two poses × four backgrounds
        # over eight sequential seeds, without changing any input bytes.
        for t in groups:
            col=names.index(t)+1
            arr=b['background'][col]
            assert len(set(arr))==4
            b['background'][col]=[arr[j>>3]for j in range(32)]
    if a.players:
        for act in ACTION:b['background'][names.index(act)+1]=list(b['background'][names.index('field')+1])
    if not a.simple:
        for action in ACTION:
            for setting in groups:
                first,second=names.index(action),names.index(setting)
                b['combinations'].append([first,second,len(names)])
                names.append(action+'+'+setting)
                b['background'].append(b['background'][second+1])
                for i,k in enumerate(plan['classes']):
                    spec=plan['additions'][i];table=b['byScene'][i]
                    request=action+'+'+setting
                    if action in spec['cues']:
                        v=table[first+1]
                        spec['cues'].append(request)
                        spec.setdefault('fallbacks',{})[request]=action
                    elif setting in spec['cues']:
                        v=table[second+1]
                        spec['cues'].append(request)
                        spec.setdefault('fallbacks',{})[request]=setting
                    else:v=table[0]
                    table.append(v)
    plan['worldCues']={};links=[];skipped=[]
    available=[(k,j,None)for k,j in [(k,0)for k in GROUND if k not in FLIERS]+jobs()]
    if a.players:
        import wide_players
        additional=[(key,None,act)for _,key,act in (z.split('-')for z in wide_players.LABELS)]
        available=additional+available
    if a.keys:available=[r for r in available if r[0]in a.keys]
    with (out/'clusters.u16').open('xb')as stream:
        with (src/'clusters.u16').open('rb')as f:shutil.copyfileobj(f,stream)
        for key,slot,clean in available:
            i=plan['classes'].index(key);spec=plan['additions'][i]
            if clean:
                origin=None;acts=[clean];inp=f'pose-{key}-{clean}-00'
                f=DATA/(inp+'.npy')
                receipt=read(f.with_suffix('.json'))
                p=receipt['plan']
                cfg,jobs0=design(p['cls'],p['slot'],p['rho'],len(p['jobs'])//2)
                check(sha(f)==receipt['file'] and cfg==p['conditioning'] and [list(r[1:])for r in jobs0]==p['jobs'],'Changed pose source')
            else:
                if slot>=spec['slots']:continue
                acts=[t for t in animal_pair(key,slot)[0]['tags']if t in ACTION]
                if not acts and slot!=0:continue
                origin=spec['start']+slot
                inp=f'{key}-{slot:02d}'
            if not (MATTES/(inp+'.npz')).is_file():
                skipped.append([inp,'not available']);continue
            view=cut(inp,acts[0]if acts else '')
            if view is None:
                skipped.append([inp,'silhouette out of bounds']);continue
            capture,meta=view
            if clean:check(meta['container']==receipt['file'],'Pose mismatch')
            else:check(meta['source']==plan['records'][origin]['source'],'Source mismatch')
            bygroup={}
            for t in groups:
                requests=[v+'+'+t for v in acts if not a.simple]
                if slot==0 and (t not in spec['cues'] or t in spec.get('fallbacks',{}) or a.force):requests.append(t)
                if clean and t=='field' and clean not in spec['cues']:requests.append(clean)
                for q in requests:
                    if q in plan['worldCues'].get(key,[]):continue
                    if q not in names:continue
                    # Preserve an existing full-scene fit where both tags
                    # were present together on the same training slot.
                    if '+' in q and not a.force:
                        good=[j for j in range(spec['slots'])if set(q.split('+'))<=set(animal_pair(key,j)[0]['tags'])]
                        if good:
                            b['byScene'][i][names.index(q)+1]=[spec['start']+good[z%len(good)]for z in range(32)]
                            spec.setdefault('fallbacks',{}).pop(q,None)
                            if q not in spec['cues']:spec['cues'].append(q)
                            continue
                    bygroup.setdefault(index[t],[]).append(q)
            for group,requests in bygroup.items():
                gid=len(b['even']);offset=2*gid
                grid=relight(capture,learned[group],fitter)
                grid.tofile(stream)
                even,bridge,wings=controls(True)
                if a.balanced:even[:]=np.arange(32)%2
                b['even'].append((even+offset).tolist())
                b['wings'].extend((wings+offset).tolist())
                b['bridge'].extend((bridge+offset).tolist())
                for q in requests:
                    b['byScene'][i][names.index(q)+1]=[gid]*32
                    if q not in spec['cues']:spec['cues'].append(q)
                    spec.setdefault('fallbacks',{}).pop(q,None)
                plan['worldCues'].setdefault(key,[]).extend(requests)
                links.append(dict(label=key,style=gid,origin=origin,cues=requests,light=group,field=sha(grid),**meta))
    plan['routeAudit']=finish_routes(plan,b,groups)
    total=len(b['even']);assert total==plan['total']+len(links)
    b['latents']=total*2;prior['globalCounts']=[1]*(total*4)
    plan['controls']=terms.verify(plan['classes'],b['atmospheres'],b)
    write(out/'prior.json',prior)
    plan.update(total=total,spatial=sha(out/'clusters.u16'),prior=sha(out/'prior.json'))
    plan['sharedComponents']['world.u16']=sha(out/'world.u16')
    plan['worldFit']=dict(teacher=KEY,revision=VERSION,source=read(src/'wide-built.json')['font'],
                          planes=3,worlds=b['M'],checksum=sha(out/'world.u16'),plates=plates,
                          links=links,learned=learned,skipped=skipped,pilot=a.pilot,force=a.force,players=a.players,balanced=a.balanced)
    for name in ['wide_compact.mjs','wide_surface.py','wide_native.py','wide_cut.py','wide_frame.py','wide_shadow.py','wide_shadow.mjs','wide_players.py','wide_terms.py','wide_active.py','wide_ground.py']:
        plan['code'][name]=sha(HERE/name)
    write(out/'wide-plan.json',plan)
    print('Shared surfaces',len(links),'lighting groups',a.levels,'crossed pairs',sum(len(r)for r in plan['worldCues'].values()),'skipped',len(skipped),flush=True)
    compile_shadow(out)
    if a.test!='none':validate(out,a.test)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('source');p.add_argument('output')
    p.add_argument('--pilot',action='store_true')
    p.add_argument('--force',action='store_true')
    p.add_argument('--players',action='store_true')
    p.add_argument('--balanced',action='store_true')
    p.add_argument('--simple',action='store_true')
    p.add_argument('--keys',nargs='+')
    p.add_argument('--levels',type=int,default=3,choices=range(1,6))
    p.add_argument('--test',default='smoke',choices=['none','smoke','standard','deep'])
    with threadpool_limits(limits=1):assemble(p.parse_args())
