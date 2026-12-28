"""Native versus offline benchmark. No ranking or image selection. Same seed labels, separate noise processes."""
from wide_blind import *
from wide_native import LAB,Iris,read,sha,NOTICES
def obtain(m,phrase,seed):
    line=m.text(phrase,seed)
    _,exp=list(m.sample(line))[-1]
    actual=m.font.shape(line,m.steps)
    assert np.array_equal(exp,actual)
    return m.palette[actual],dict(prompt=phrase,seed=seed,tape=sha(line.encode()),pixels=sha(actual),choices=m.choices)
def table(d,rows,start,step):
    base='#101b20';ink='#f6f4e9';mint='#8cebc5'
    pic=Image.new('RGB',(959,117+len(rows)*137+51),base)
    dr=ImageDraw.Draw(pic)
    dr.text((18,8),'Harbor    /    What can you recognize?',font=font(25,True),fill=ink)
    dr.text((19,48),'Left pair    Offline image model at 96 × 64             Right pair    Font rendering at 192 × 128',font=font(16),fill=mint)
    for j,lab in enumerate(['4,000 updates',f'{step:,} updates','TTF   /   sample A','TTF   /   sample B']):
        dr.text((149+198*j,81),lab,font=font(16,True),fill=ink if j<2 else mint)
    for i,(name,images) in enumerate(rows):
        y=111+i*137
        dr.text((20,y+53),name.title(),font=font(16,True),fill=ink)
        for j,img in enumerate(images):
            pic.paste(Image.fromarray(img).resize((192,128),Image.Resampling.NEAREST),(149+198*j,y))
    dr.text((19,pic.height-47),'The two font samples use different seeds. A separate offline teacher supplied training examples for these subjects.',font=font(14),fill='#c4d2d4')
    dr.text((19,pic.height-25),'First draw per subject, no quality ranking. Independent training pipelines. Prompts, seeds and credits in this folder.',font=font(13),fill='#adc1c0')
    pic.save(d/f'compare-{start+1:02d}.png')
def panel(a):
    src=LAB/verify_name(a.model)
    m=Iris(src,trace=False)
    dst=WIDE/verify_name(a.out)
    assert not dst.exists()
    seeds={v['name']:v['seed']for v in read(WIDE/'blind-early/key.json')}
    names=read(src/'wide-plan.json')['classes']
    report=[];blind=[];records=[];earlier={}
    for step in [4000,a.step]:
        p=WIDE/'teacher-1'/f'panel-{step:05}-4288245-16-32-3.5'
        ids=read(p/'inputs.json');images=np.load(p/'frames.npy')
        for k,seed in seeds.items():earlier[k,step]=images[ids['names'].index(k),ids['seeds'].index(seed)]
    for k in TEST:
        phrase=m.prior['prompts'][names.index(k)]
        seed=seeds[k]
        A,meta=obtain(m,phrase,seed)
        blind.append((dict(arm=a.model,name=k,seed=seed),A))
        records.append(meta)
        seed2=seed^64 if a.flip else seed+1
        B,meta2=obtain(m,phrase,seed2)
        records.append(meta2)
        assert meta['choices']['label']==meta2['choices']['label']==names.index(k)
        assert meta['choices']['states'][2]!=meta2['choices']['states'][2] or not a.flip
        report.append((k,[earlier[k,4000],earlier[k,a.step],A,B]))
    export(dst,blind,a.order)
    for k in NOTICES:shutil.copyfile(src/k,dst/k)
    g.put(dst/'trials.json',dict(font=sha(src/'Latent.ttf'),records=records))
    for j in range(0,len(report),8):table(dst,report[j:j+8],j,a.step)
    print('Verified native',len(records),dst,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('model')
    p.add_argument('out')
    p.add_argument('--step',type=int,default=12000)
    p.add_argument('--flip',action='store_true')
    p.add_argument('--order',type=int,default=8437)
    panel(p.parse_args())
