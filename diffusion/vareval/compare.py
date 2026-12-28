"""Generate side-by-side seed sheets and paired metric deltas."""
from measure import *

def source(run):
    return run['directory']+(' · TTF' if run['nativeFrames']==80 else ' · numerical')
def paired(dest,prompt,left,right,x,y,deltas,large=False):
    margin=32;gap=20;bar=4
    z=2 if large else 1
    w=2*192*z+bar;h=128*z+50
    columns=2 if large else 4
    width=w*columns+gap*(columns-1)+margin*2
    height=126+(16//columns)*h+20
    page=Image.new('RGB',(width,height),'#f7f5ee')
    draw=ImageDraw.Draw(page)
    draw.rectangle((margin,25,margin+12,37),fill='#ff5829')
    draw.text((margin+22,20),'NEURON.TTF   /   MATCHED SEEDS   /   192 × 128   /   '+source(left).upper()+'   →   '+source(right).upper(),font=font(18,True,True),fill='#343742')
    draw.text((margin,48),prompt,font=font(31,True),fill='#181923')
    draw.text((margin,95),'Each pair uses the same caption and 3,073 input characters. The percentage shows how many output pixels changed between models.',font=font(17),fill='#474a57')
    for s in SEEDS:
        x0=margin+(s%columns)*(w+gap);y0=139+(s//columns)*h
        draw.text((x0,y0),'SEED %02d   /   '%s+left['directory']+'  →  '+right['directory'],font=font(14,True,True),fill='#373852')
        draw.text((x0+w,y0),pct(deltas[s]),anchor='ra',font=font(15,True,True),fill='#9f3616')
        for j,images in enumerate([x,y]):
            pix=Image.fromarray(images[s]).resize((192*z,128*z),Image.Resampling.NEAREST)
            page.paste(pix,(x0+j*(192*z+bar),y0+23))
    page.save(dest)

def run(baseline,candidate):
    left,right=[get(z/'run.json') for z in (baseline,candidate)]
    l,r=[get(z/'metrics.json') for z in (baseline,candidate)]
    assert left['panel']==right['panel']==l['panel']==r['panel']
    for src,m in [(baseline,l),(candidate,r)]:
        assert digest((src/'run.json').read_bytes())==m['source']
    dest=candidate/('vs-'+baseline.name)
    dest.mkdir(exist_ok=True)
    out=dict(left=source(left),right=source(right),panel=left['panel'],leftRun=l['source'],rightRun=r['source'],results={})
    for key,caption in zip(NAMES,PROMPTS):
        a,p=loadrun(baseline,key)
        b,q=loadrun(candidate,key)
        assert p['meaning']==q['meaning']
        x,y=[i['palette'][i['pixels']] for i in (a,b)]
        pixels=np.any(x!=y,axis=-1)
        delta=pixels.mean((1,2))
        ma,mb=a['alpha']>=128,b['alpha']>=128
        result=dict(
            matchingControls=p['controls']==q['controls'],
            samePalette=np.array_equal(a['palette'],b['palette']),
            sameSeedPixelChange=stats(delta),
            changeInCommonForeground=stats(count(f&g&t)/max(1,count(f&g)) for f,g,t in zip(ma,mb,pixels)),
            changeInCommonBackground=stats(count(~(f|g)&t)/max(1,count(~(f|g))) for f,g,t in zip(ma,mb,pixels)),
            sameSeedFieldIoU=stats(iou(f,g) for f,g in zip(ma,mb)),
            sameSeedEdgeF1=stats(edge_stability(a['pixels'],b['pixels'])),
            perSeedPixelChange=np.round(delta,6).tolist(),
            withinModelPairMeans={k:[m['summary'][key]['pairs'][k]['mean'] for m in (l,r)] for k in l['summary'][key]['pairs']})
        if key in ['robot','rabbit']:
            result['sameSeedLowerBandIoU']=stats(iou(f[BAND:],g[BAND:]) for f,g in zip(ma,mb))
        out['results'][key]=result
        paired(dest/(key+'.png'),caption,left,right,x,y,delta)
        if key in ['robot','rabbit']:paired(dest/(key+'-large.png'),caption,left,right,x,y,delta,True)
        print(key,'same seed Δ',pct(result['sameSeedPixelChange']['mean']),'mask IoU',pct(result['sameSeedFieldIoU']['mean']),
          'edge F1',pct(result['sameSeedEdgeF1']['mean']),'same controls',result['matchingControls'],flush=True)
    save(dest/'comparison.json',out)
    print('Paired sheets',dest,flush=True)
if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('candidate',type=name)
    arg.add_argument('--baseline',type=name,default='unified')
    a=arg.parse_args()
    run(HERE/a.baseline,HERE/a.candidate)
