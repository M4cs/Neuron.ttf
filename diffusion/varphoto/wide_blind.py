"""Blind a fixed subject sample. Show judges only the numbered pages, never the key."""
from wide_inspect import *
TEST=WANT+['giraffe','church','dragonfly','lizard','rabbit','snail']
def export(folder,entries,seed):
    assert folder.resolve()==folder
    folder.mkdir(exist_ok=True)
    plan=np.random.default_rng(seed).permutation(len(entries))
    answers=[]
    for i,idx in enumerate(plan):
        if i%24==0:
            pic=Image.new('RGB',(6*209+13,4*170+13),'#192129')
            draw=ImageDraw.Draw(pic)
            f=font(18,True)
        p=i%24;cx,cy=p%6,p//6
        a,b=13+cx*209,13+cy*170
        item,pixels=entries[idx]
        img=Image.fromarray(pixels)
        assert img.size in [(192,128),(96,64)]
        pic.paste(img.resize((192,128),Image.Resampling.NEAREST),(a,b))
        draw.text((a+2,b+130),str(i+1),font=f,fill='white')
        answers.append(dict(item,index=i+1))
        if p==23 or i==len(plan)-1:pic.save(folder/f'board-{i//24+1}.png')
    g.put(folder/'key.json',answers)
def teacher(folder,stages):
    indices=np.random.default_rng(5220964).integers(0,16,len(TEST))
    entries=[]
    for key in stages:
        src=WIDE/'teacher-1'/f'panel-{key:05}-4288245-16-32-3.5'
        ids=g.read(src/'inputs.json')
        images=np.load(src/'frames.npy')
        for name,s in zip(TEST,indices):
            v=ids['names'].index(name)
            entries.append((dict(arm=key,name=name,seed=ids['seeds'][s]),images[v,s]))
    export(folder,entries,7631391)
    notices('data-1',folder)
if __name__=='__main__':
    teacher(WIDE/'blind-early',[4000,12000])
