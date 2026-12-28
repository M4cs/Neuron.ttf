"""Side-by-side native quality comparison without a best-of-draws pass."""
from wide_show import *
def pairs(a):
    root=LAB/verify_name(a.before)
    dst=WIDE/verify_name(a.out)
    assert not dst.exists()
    a_name=[a.before,a.after]
    src=[root,LAB/verify_name(a.after)]
    models=[Iris(p,trace=False) for p in src]
    classes=[read(p/'wide-plan.json')['classes']for p in src]
    control={v['name']:v['seed'] for v in read(WIDE/'gallery-1/key.json')}
    if a.legacy:
        goals=['a train in the mountains','an airplane in the sky','a daisy in a field','a cat in a garden','a dog in water','a red panda in a forest','a car on a road','a mountain in snow']
        keys='train airplane daisy cat dog panda car mountain'.split()
    elif a.more:
        keys='fox tiger castle frog motorcycle bicycle rainbow house'.split()
        goals=['a fox in a forest','a tiger in snow','a castle at sunset','a red frog','a motorcycle in a city','a mountain bike','a rainbow in a city','a house in the woods']
    else:
        keys='zebra cow fox bicycle tiger frog castle bus'.split()
        goals=['a group of zebras','cattle in a field','a fox in snow','a blue bicycle','a tiger in water','a green frog in water','a castle in snow','a red bus']
    pen='#f7f6ef';green='#8eecca'
    pic=Image.new('RGB',(990,117+len(goals)*139+46),'#111d22')
    d=ImageDraw.Draw(pic)
    d.text((16,10),'Harbor   /   Same seeds, new fit',fill=pen,font=font(24,True))
    d.text((17,46),'First two columns share the prompt and seed. Last two add the cue in the left margin. All four come from TTFs.',fill=green,font=font(15))
    for j,title in enumerate(['Previous','Revised','Revised + cue','Cue + new seed']):
        d.text((178+200*j,80),title,fill=pen if j==0 else green,font=font(16,True))
    records=[]
    for i,(name,prompt) in enumerate(zip(keys,goals)):
        seed=control[name]
        phrase=models[0].prior['prompts'][classes[0].index(name)]
        y=108+139*i
        d.text((16,y+26),name.title(),fill=pen,font=font(17,True))
        from textwrap import wrap
        d.multiline_text((16,y+54),'\n'.join(wrap(prompt,width=20)),fill=green,font=font(15))
        for j,(w,p,s) in enumerate([(0,phrase,seed),(1,phrase,seed),(1,prompt,seed),(1,prompt,seed^64)]):
            pix,meta=obtain(models[w],p,s)
            assert classes[w][meta['choices']['label']]==name
            records.append(dict(meta,model=a_name[w]))
            pic.paste(Image.fromarray(pix),(178+200*j,y))
    dst.mkdir()
    for k in NOTICES:shutil.copyfile(src[1]/k,dst/k)
    g.put(dst/'trials.json',dict(fonts={key:sha(p/'Latent.ttf') for key,p in zip(a_name,src)},records=records))
    d.text((17,pic.height-40),'192 × 128    /    16 steps    /    No ranking    /    Synthetic training examples from FLUX.2 Klein 4B    /    Full records alongside',fill='#bad1cc',font=font(14))
    pic.save(dst/'comparison.png')
    print('Verified',len(records),'draws from both fonts',dst)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('before');p.add_argument('after');p.add_argument('out')
    p.add_argument('--legacy',action='store_true')
    p.add_argument('--more',action='store_true')
    pairs(p.parse_args())
