"""Visual and statistical checks on the categorical training distributions.
This renders diagnostic swatches from ink labels. It does not run a model.
Use: python proof.py [IDs] [--count 120] [--size 72 or 96] [--start 0 --end 8]
"""
from pathlib import Path
from time import monotonic
import argparse, json
import numpy as np
from PIL import Image, ImageDraw
from fields import extra, landscape, settings, sample

out = Path(__file__).with_name('check')
out.mkdir(exist_ok=True)

def scene_palette(scene):
    return np.array([list(bytes.fromhex(t)) for t in settings[scene]['palette'].split()], 'uint8')

def measure(scene, w, n):
    h=w*2//3
    j=extra.index(scene)+49
    seed=272123+j*257
    rng=np.random.default_rng(26171+j)
    a=landscape(scene,seed)
    assert a.shape==(108,192) and a.dtype==np.uint8 and a.max()<=8
    assert np.array_equal(a,landscape(scene,seed))
    obs=np.stack([sample(scene,seed+i,w,h,rng) for i in range(n)])
    assert obs.shape==(n,h,w) and obs.dtype==np.uint8 and obs.max()<=7
    labels=np.stack([(obs==k).sum(axis=0) for k in range(8)])
    modal=labels.argmax(axis=0)
    expected=obs.mean(axis=0)
    # The same modal/expectation blend used during the fit, rounded to
    # the nearest ink. This assesses alignment before quantized training.
    project=np.rint(.84*modal+.16*expected).astype(np.uint8)
    rgb=scene_palette(scene)[project]
    confidence=labels.max(axis=0)/n
    lum=(rgb@np.array([.26,.56,.18]))
    m=len(np.unique(obs.reshape(n,-1),axis=0))
    stats={'seeds':n,'distinct':m,'alignment':round(confidence.mean().item(),4),
           'unstable':round((confidence<.5).mean().item(),4),
           'contrast':round(lum.std().item(),2),
           'ink_areas':np.bincount(project.ravel(),minlength=8).tolist()}
    if scene=='highway':
        # The largest intended subject covers the middle of the scene.
        x=(np.arange(w)+.5)/w*192
        y=(np.arange(h)[:,None]+.5)/h*108
        road=(y>=90)&(y<108)
        dashes=(y>=99)&(y<102)
        left=(x<20)
        right=(x>=172)
        clear=(y<20)|(y>=91)|(x<20)|(x>=172)
        peak=(y<37)&(x>=130)
        assert project[road[:,0]].shape[1]==w
        stats['asphalt_fraction']=round((project[road[:,0]]==1).mean().item(),3)
        stats['lane_fraction']=round((project[dashes[:,0]]==7).mean().item(),3)
        stats['sun_cells']=int((project[peak&clear]==7).sum())
        stats['occluded_contrast']=round(lum[clear].std().item(),2)
        for name,part in [('left',left),('right',right)]:
            stats[name+'_contrast']=round(lum[:,part].std().item(),2)
        assert stats['asphalt_fraction']>.45 and .15<stats['lane_fraction']<.9
        assert stats['sun_cells']>32 and stats['occluded_contrast']>40
    print(scene,'distinct',m,'mode confidence',stats['alignment'],'contrast',stats['contrast'],flush=True)
    return rgb, stats

def contact(tiles,w,cols):
    s=4 if w==72 else 3
    tw=288;th=192
    cols=min(cols,len(tiles))
    rows=(len(tiles)+cols-1)//cols
    panel=Image.new('RGB',(cols*tw,rows*(th+26)),(11,11,20))
    pen=ImageDraw.Draw(panel)
    for i,(name,raw,stats) in enumerate(tiles):
        x=i%cols*tw;y=i//cols*(th+26)
        panel.paste(Image.fromarray(raw).resize((tw,th),Image.Resampling.NEAREST),(x,y))
        pen.text((x+8,y+th+4),name,fill=(235,238,255),font_size=13)
        pen.text((x+214,y+th+4),f"{100*stats['alignment']:.1f}%",fill=(133,221,198),font_size=13)
    return panel

def run():
    p=argparse.ArgumentParser()
    p.add_argument('ids',nargs='*')
    p.add_argument('--start',type=int,default=0)
    p.add_argument('--end',type=int,default=48)
    p.add_argument('--count',type=int,default=24)
    p.add_argument('--size',type=int,default=72)
    p.add_argument('--prefix',default='sheet')
    p.add_argument('--cols',type=int,default=4)
    args=p.parse_args()
    ids=args.ids or extra[args.start:args.end]
    started=monotonic()
    tiles=[(k,*measure(k,args.size,args.count)) for k in ids]
    label=args.prefix+'-'+str(args.size)
    contact(tiles,args.size,args.cols).save(out/(label+'.png'))
    if len(ids)==1:
        img=Image.fromarray(tiles[0][1])
        img.resize((864,576),Image.Resampling.NEAREST).save(out/(label+'-detail.png'))
    report={name:stats for name,rgb,stats in tiles}
    (out/(label+'.json')).write_text(json.dumps(report,indent=2)+'\n')
    print(label,len(ids),'fields in',round(monotonic()-started,2),'seconds')
if __name__=='__main__':
    run()
