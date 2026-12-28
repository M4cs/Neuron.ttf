"""Paired summaries, provenance and compact review crops."""
from common import *
from PIL import Image,ImageDraw,ImageFont
def score():
    ref,z=masks()
    stages=dict(ref=ref)
    for path in ['stages','teachers','detail']:
        with np.load(ROOT/(path+'.npz')) as pack:stages.update(dict(pack))
    info={}
    unique={}
    for i,r in enumerate(records):
        unique.setdefault((r['actor'],r['world'],r['noun']),i)
    for key,s in [('all',slice(None)),('pelicanCycling',slice(None,32)),('other',slice(32,None)),('oneTapeEach',list(unique.values()))]:
        info[key]=dict(count=len(records[s]) if isinstance(s,slice) else len(s),
           pixels={k:int(v[s].sum()) for k,v in z.items()},
           accuracy={k:evaluate(ref,z,x,s) for k,x in stages.items()})
    data={k:digest(OUT/'vardata'/k/'teacher.npz') for k in ('feathers','aviary','valleys','seasons')}
    data['centers']=digest(OUT/'varjoint50/distribution.npz')
    data['lowBook']=digest(OUT/'varjoint50bank/small.u8')
    cases=[]
    for i,r in enumerate(records):
        row=dict(prompt=r['prompt'],seed=r['seed'])
        for k in ['native','singleAlpha','oracle4','fullPrism','mixed2','ink2','alpha2Ink']:
            row[k]=evaluate(ref,z,stages[k],slice(i,i+1))
        cases.append(row)
    write('measurements.json',dict(groups=info,checkpoints=data,case=cases))
    rowkeys=['all','ink','eye','beak','spoke','gap','mixed','opaque','blank']
    lines=['stage,'+','.join(rowkeys)]
    for key,q in info['all']['accuracy'].items():lines.append(key+','+','.join(str(q[t]) for t in rowkeys))
    (ROOT/'summary.csv').write_bytes(('\n'.join(lines)+'\n').encode())
    def font(px,bold=False):
        for path in ('C:/Windows/Fonts/'+('segoeuib' if bold else 'segoeui')+'.ttf', 'DejaVuSans.ttf'):
            try:return ImageFont.truetype(path,px)
            except OSError:pass
        return ImageFont.load_default()
    columns=[('ref','Reference'),('native','Native TTF'),('fullPrism','Full evidence'),('singleAlpha','Alpha overlay'),('alpha2Ink','2x2 masked detail')]
    canvas=Image.new('RGB',(1534,976),'#111622');d=ImageDraw.Draw(canvas)
    def label(x,y,txt,sz=17,c='#dae1e9',bold=False):d.text((x,y),txt,font=font(sz,bold),fill=c)
    label(22,14,'What survives the decoder?',29,'#ffffff',True)
    label(22,56,'Same rider, pose and tape. Only the second column is native font output. The other readouts are numerical controls.',18)
    for j,(key,title) in enumerate(columns):
        x=23+300*j
        label(x,98,title,20,'#7fe4cb' if key=='native' else '#fff8db',True)
        for i,(ridx,region) in enumerate([(0,'face'),(0,'wheel'),(5,'wheel'),(37,'face')]):
            r=records[ridx];body=plan['people'][r['actor']]
            _,_,anchors=plume.render_train(plume.controls(body))
            xx,yy=body['anchors']['face'] if region=='face' else anchors['frontAxle']
            if region=='face':xx-=2
            xx=max(0,int(xx*2)-30);yy=max(0,min(88,int(yy*2)-20))
            crop=stages[key][ridx,yy:yy+40,xx:xx+60]
            panel=Image.fromarray(birds.PALETTE[crop]).resize((288,192),Image.Resampling.NEAREST)
            canvas.paste(panel,(x,134+i*202))
    label(22,943,'Pelican eye and front spokes, seeds 0 and 5. Cardinal eye, seed 6. 2x2 masked detail uses the predicted foreground over a sampled background.',16)
    canvas.save(ROOT/'crops.png')
    print('groups',[(k,g['count']) for k,g in info.items()])
if __name__=='__main__':score()

