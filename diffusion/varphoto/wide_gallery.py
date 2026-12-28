"""Unranked renders from the final TTF. Use only the text and seed to produce a frame."""
from wide_show import *
def all_draws(a):
    src=LAB/verify_name(a.model);dst=WIDE/verify_name(a.out)
    assert not dst.exists()
    m=Iris(src,trace=False)
    names=read(src/'wide-plan.json')['classes']
    gallery=[]
    rng=np.random.default_rng(a.shuffle)
    seeds=rng.integers(0,0x7fffffff,len(names))
    for i,k in enumerate(names):
        phrase=m.prior['prompts'][i]
        seed=int(seeds[i]) if a.seed is None else a.seed
        raw,rec=obtain(m,phrase,seed)
        assert rec['choices']['label']==i
        gallery.append((dict(rec,name=k),raw))
    export(dst,gallery,a.shuffle+1)
    for k in NOTICES:shutil.copyfile(src/k,dst/k)
    g.put(dst/'model.json',dict(font=sha(src/'Latent.ttf'),trials=len(names),seconds=np.sum(m.font.times),seed=a.seed,shuffle=a.shuffle))
    for pos in range(0,len(names),30):
        cols=5;total=min(30,len(names)-pos)
        w=202*cols+14;h=163*((total+cols-1)//cols)+100
        pic=Image.new('RGB',(w,h),'#0f1a20')
        dr=ImageDraw.Draw(pic)
        dr.text((17,9),read(src/'wide-plan.json').get('edition','Harbor')+'    /    '+str(len(names))+' subjects     ·     First draw, 192 × 128',font=font(23,True),fill='#f9f4ea')
        dr.text((18,45),'Shaped by the TrueType font from prompt and noise. No ranking.    /    '+str(pos+1)+'–'+str(pos+total),font=font(15),fill='#8cebc5')
        for j,(rec,img) in enumerate(gallery[pos:pos+total]):
            x=12+202*(j%cols);y=77+163*(j//cols)
            pic.paste(Image.fromarray(img),(x,y))
            dr.text((x+1,y+130),rec['prompt'],font=font(14,True),fill='#f9f4ea')
        pic.save(dst/f'gallery-{pos+1:03d}.png')
    print('Verified',len(gallery),'native outputs',dst)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('model')
    p.add_argument('out')
    p.add_argument('--seed',type=int)
    p.add_argument('--shuffle',type=int,default=6614937)
    all_draws(p.parse_args())
