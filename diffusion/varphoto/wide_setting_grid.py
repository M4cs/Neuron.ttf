"""Prove a paired change of setting with identical prompt subject, foreground draw and noise tape."""
from wide_show import *
from numerical import meaning
def grid(a):
    src=LAB/verify_name(a.model);m=Iris(src,trace=False)
    plan=read(src/'wide-plan.json'); bg=plan['worldCues']
    dst=WIDE/verify_name(a.out);dst.mkdir()
    keys=a.subjects or ['fox','elephant','frog','tiger','zebra']
    cues=a.cues or ['beach','city','autumn','mountains','desert']
    width=120+198*len(cues)
    pic=Image.new('RGB',(width,117+136*len(keys)+51),'#101922');d=ImageDraw.Draw(pic)
    d.text((17,9),'Animals    /    One subject, independent settings',font=font(25,True),fill='#f4f1e9')
    d.text((18,45),'Each row uses the same animal draw and the same noise tape. Only the setting word changes.',font=font(16),fill='#93e9ce')
    for j,cue in enumerate(cues):d.text((106+198*j,78),cue.title(),font=font(16,True),fill='white')
    cases=[];quant=[]
    for i,k in enumerate(keys):
        y=110+136*i;d.text((17,y+52),k.title(),fill='#f4f1e9',font=font(16,True))
        seed=a.seed
        fg=None;worlds=set();base_index=None
        for j,cue in enumerate(cues):
            assert cue in bg[k],(k,cue)
            marker='at the' if cue=='beach' else 'in the' if cue not in ['autumn','snow'] else 'in'
            s=m.prior['prompts'][plan['classes'].index(k)]+' '+marker+' '+cue
            assert meaning(m.b,s)==(plan['classes'].index(k),m.b['atmospheres'].index(cue)+1)
            pix,r=obtain(m,s,seed)
            states=r['choices']['states']
            if fg is None:fg=states
            idx=next(v.get('origin',0)for v in plan['worldFit']['links']if v['style']==r['choices']['style'])
            if base_index is None:base_index=idx
            assert idx==base_index and states[0]%2==fg[0]%2
            tape=m.text(s,seed).split('|')[1];r['noise']=sha(tape.encode())
            worlds.add(r['choices']['background'])
            cases.append(r)
            subject_cells=m.r[states[0]*2+states[0]%2]<4096
            if j==0:ref=pix
            else:
                changed=(ref!=pix).any(2)
                mask=subject_cells.repeat(2,0).repeat(2,1)
                quant.append(dict(name=k,foreground=float(changed[mask].mean()),background=float(changed[~mask].mean())))
            pic.paste(Image.fromarray(pix),(106+198*j,y))
        assert len(worlds)==len(cues)
    assert len({r['noise']for r in cases})==1
    for name in NOTICES:shutil.copyfile(src/name,dst/name)
    d.text((18,pic.height-46),'Native TTF    /    16 masked steps    /    Separate subject and environment fields    /    No full-scene fit for these pairings',fill='#a9bfca',font=font(14))
    g.put(dst/'trials.json',dict(font=sha(src/'Latent.ttf'),records=cases,deltas=quant))
    pic.save(dst/'comparison.png')
    print(len(cases),'native checks',np.mean([a['foreground']for a in quant]),np.mean([a['background']for a in quant]))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('model');p.add_argument('out')
    p.add_argument('--seed',type=int,default=1)
    p.add_argument('--cues',nargs='+');p.add_argument('--subjects',nargs='+')
    grid(p.parse_args())
