"""Matched schedules. Prompts + identical noise enter each TTF, never teacher images.
We reconstruct a pose-matched reference separately, after all samples are frozen.
The designs are familiar. The subject, action and scene conjunctions are new.
"""
from varcross import *
from measure import edges,dilation,f1
import varmotion as motion
import varbirds as birds
import varweather as weather
import varvalley as valley
from functools import lru_cache
TEST=[CASE,'a duck surfing on a beach at sunset','a toucan dancing in a forest','a puffin snowboarding in the snowy mountains',
      'a penguin sleeping in a workshop','an owl running in a meadow','a parrot skateboarding in the desert','a raven jumping in a valley']
SCHEDULES=['varwings','varstretch','varlong']
WHERE=ROOT.parent/'vareval'/'schedule'
def spokes(a):
    v=np.pad(a,1,mode='edge')
    ns=[v[1+y:1+y+a.shape[0],1+x:1+x+a.shape[1]] for y in (-1,0,1) for x in (-1,0,1) if x or y]
    return (np.stack(ns)!=a).all(0)
def generate(where,names,limit=16):
    report={};inputs=[]
    where.mkdir(parents=True,exist_ok=True)
    for name in names:
        folder=OUT/name
        model=Sampler(folder,folder,trace=False)
        hashes={k:digest(folder/k) for k in ['Latent.ttf','actors.u16','worlds.u16','prior.json','decoder.u8','transition.u16','training.npz']}
        ms=[];sheets=[];records=[];lines=[]
        model.font.shape(model.text(TEST[0],3999),model.steps)
        for text in TEST:
            frames=[]
            for seed in range(limit):
                line=model.text(text,seed);start=time.perf_counter()
                pix=model.font.shape(line,model.steps)
                ms.append((time.perf_counter()-start)*1000)
                out=list(model.sample(line))[-1][1];assert np.array_equal(pix,out)
                frames.append(pix);lines.append(sha256(line.encode()).hexdigest())
                ids=model.parse(text);actor,world=select(model.prior['composition'],*ids,seed%32)
                pair=model.parse.flex.attachment(text)
                records.append([int(actor),int(world),int(pair[0]),seed])
            sheets.extend(frames)
        if inputs:assert records==inputs and lines==lines0
        else:inputs=records;lines0=lines
        np.savez_compressed(where/(name+'.npz'),samples=np.stack(sheets).astype('u1'),controls=records)
        report[name]=dict(files=hashes,steps=model.steps,frames=len(sheets),bytes=(folder/'Latent.ttf').stat().st_size,ms=np.round(ms,3).tolist(),medianMs=float(np.median(ms)),p95Ms=float(np.percentile(ms,95)))
        print('Native',name,'median (ms)',report[name]['medianMs'],flush=True)
    put(where/'trials.json',dict(names=names,seeds=list(range(limit)),prompts=TEST,records=records,tapes=lines0,hashes=report))
    return report
@lru_cache
def corpus():
    a=birds.load('train')
    world={}
    for lib in [weather,valley]:
        w,x=lib.load('train')
        for row,y in zip(w,x):
            world[tuple(row[k] for k in ['setting','layout','light','variant'])]=y
    head=defaultdict(list)
    for r,img in zip(a[0],a[1]):head[r['legacyId']].append(img)
    return head,world
from collections import defaultdict
def teacher(plan,record):
    a,w,n,seed=record;body=plan['people'][a];world=plan['worlds'][w];heads,scenes=corpus()
    assert body['kind']=='motion'
    raw=motion.controls(body)
    assert raw['split']=='train'
    back,front,anchors=motion.render_train(raw)
    x,y=anchors['face'];dx,dy=-2*(x%2),-2*(y%2)
    back=np.roll(back,(dy,dx),(0,1));front=np.roll(front,(dy,dx),(0,1))
    face=birds.place(heads[n][body['slot']%3],*body['anchors']['face'])
    hero=motion.composite(back,face,front)
    bg=scenes[tuple(world[k] for k in ['setting','layout','light','variant'])]
    target=np.where(hero!=16,hero,bg)
    return target,hero!=16,face!=16
def score(where,base='varwings'):
    info=get(where/'trials.json');recs=info['records'];names=info['names']
    plan=get(OUT/(base+'-source')/'plan.json')
    y,ink,face=map(np.stack,zip(*(teacher(plan,r) for r in recs)))
    pal=np.uint8(get(OUT/base/'codec.json')['palette']);sources=[]
    base_edge=edges(y);expand=dilation(base_edge)
    q=np.stack([spokes(v) for v in y])
    result={}
    def stats(x):
        ed=edges(x);de=dilation(ed)
        sp=np.stack([spokes(v) for v in x])
        other=sources[0]
        dif=np.abs(pal[x].astype('i2')-pal[y].astype('i2')).mean(-1)
        d=np.arange(len(x))
        a=dict(paletteMatch=float((x==y).mean()),ink=float((x[ink]==y[ink]).mean()),face=float((x[face]==y[face]).mean()),
          colorMAE=float(dif.mean()),edgeF1=float(np.mean([f1(ed[i],base_edge[i],de[i],expand[i]) for i in d])),
          exactEdgeF1=float(2*(ed&base_edge).sum()/(ed.sum()+base_edge.sum())),changedVsFirst=float((x!=other).mean()),
          isolatedSpotsOffTarget=float((sp&~q&(x!=y)).sum()/len(d)),sourceSpots=float(q.sum()/len(d)),
          absoluteIsolated=float(sp.sum()/len(d)),vsFirstWins=int(((x==y).sum((1,2))>(other==y).sum((1,2))).sum()))
        return a
    for k in names:
        z=np.load(where/(k+'.npz'))['samples'];sources.append(z)
        result[k]=stats(z)
        print(k,{k:round(v,6) for k,v in result[k].items()})
    put(where/'scores.json',result)
    choose=[0,12,18,37,53,70,89,100,116]
    columns=[sources[0]]+sources[1:]+[y];titles=names+['matched components']
    w=408*len(columns)+30
    im=Image.new('RGB',(w,106+290*len(choose)),'#f9f6ee')
    g=ImageDraw.Draw(im)
    g.text((25,12),'Neuron.ttf   /   Same words, pose and noise',font=font(31,True),fill='#1c1a23')
    for j,n in enumerate(titles):
        title={'varwings':'8 steps','varstretch':'16 steps · original weights','varlong':'16 steps · retrained','matched components':'Training components · reference'}.get(n,n)
        g.text((24+408*j,59),title,font=font(19,True),fill='#c44217')
    for i,t in enumerate(choose):
        a=94+i*290
        for j,s in enumerate(columns):im.paste(Image.fromarray(pal[s[t]]).resize((384,256),Image.Resampling.NEAREST),(24+408*j,a))
        g.text((24,a+258),TEST[t//16]+'   ·   seed '+str(t%16),font=font(16),fill='#45444b')
    im.save(where/'comparison.png')
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--score',action='store_true')
    a=args.parse_args()
    if not a.score:generate(WHERE,SCHEDULES)
    score(WHERE)
