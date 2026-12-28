"""Local visual review only. Score no pictures against training photos."""
from native import *
from PIL import Image, ImageDraw, ImageFont
PLURALS={'sunflower':'sunflowers','daisy':'daisies','tulip':'tulips','rose':'roses','dandelion':'dandelions'}
def proposals():
    for noun in PLURALS:
        for i in range(12): yield 'a '+noun,i
    for noun,plural in PLURALS.items():
        for prompt,seed in [
            ('a field of '+plural,0),('a '+noun+' closeup',1),('a '+noun+' against the sky',2),
            ('a '+noun+' in the forest',3),('a '+noun+' in the dark',4),('a '+noun+' in sunlight',5),
            ('a red '+noun,6),('a golden '+noun,7),('a pink '+noun,8),('a white '+noun,9),
            ('a wide field of '+plural,10),('a '+noun+' in the garden',11)]:
            yield prompt,seed
def render(key):
    d=bank(key)
    out=d/'plain/checks/review'
    out.mkdir(parents=True,exist_ok=True)
    sample=Iris(key,trace=False)
    items=[]
    start=time.perf_counter()
    for i,(prompt,seed) in enumerate(proposals()):
        if i%60==0:
            page=Image.new('RGB',(6*202+8,10*158+76),'#12191e')
            g=ImageDraw.Draw(page)
            font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',12)
            g.text((8,5),key+'  /  192 × 128   •   All frames decoded in native TTF    /   prompt and seed review',fill='#aff2d7',font=font)
        line=sample.text(prompt,seed)
        expect=list(sample.sample(line))[-1][1]
        actual=sample.font.shape(line,sample.steps)
        assert np.array_equal(expect,actual),(key,prompt,seed,(actual!=expect).sum())
        meta=dict(prompt=prompt,seed=seed,index=i,choice=sample.choices,inputSHA256=sha256(line.encode()).hexdigest(),
                  pixels=sha256(actual).hexdigest())
        items.append(meta)
        x=8+(i%6)*202;y=28+(i%60//6)*158
        page.paste(Image.fromarray(sample.palette[actual]),(x,y))
        g.text((x,y+132),f'{i:02d}   {prompt}   /   {seed}',font=font,fill='#e8f4f2')
        if i%60==59:
            g.text((8,page.height-38),'Studio is a smaller model fitted to GPU diffusion teacher outputs. TF Flowers training data, CC BY 2.0. See TF-FLOWERS-CREDITS.txt for image credits.',font=font,fill='#acc5d0')
            page.save(out/f'review-{i//60+1}.png')
            print(key,i+1,'native final frames checked',flush=True)
    save(out/'choices.json',dict(model=key,font=digest(d/'Latent.ttf'),records=items,elapsedSeconds=round(time.perf_counter()-start,3)))
def selected(key):
    folder=bank(key)/'plain'
    stamp=json.loads((folder/'checks/package.json').read_bytes())
    sample=Iris(key,trace=False)
    assert digest(folder/(family(key)+'.ttf'))==stamp['ttf']==digest(bank(key)/'Latent.ttf')
    records=stamp['cases']
    assert len(records) in (3,6)
    lines=(folder/'inputs.txt').read_text(encoding='ascii').splitlines()
    w=1224;h=114+310*(len(records)//3)+50
    page=Image.new('RGB',(w,h),'#141d20')
    g=ImageDraw.Draw(page)
    font=lambda size,b=False:ImageFont.truetype('C:/Windows/Fonts/'+('seguisb' if b else 'segoeui')+'.ttf',size)
    g.text((18,12),key[:1].upper()+key[1:]+'.ttf   /   192 × 128   /   Step 16',font=font(29,True),fill='#fcfff8')
    g.text((18,62),'Native text shaping from a prompt and a noise tape. '+family(key)+' learned six overlapping bands from a GPU diffusion model’s outputs.',font=font(17),fill='#b8e8d0')
    for i,(case,line) in enumerate(zip(records,lines)):
        assert sha256(line.encode()).hexdigest()==case['inputSHA256']
        cell=sample.font.shape(line,stamp['steps'])
        assert sha256(cell).hexdigest()==case['steps'][-1]
        rgb=sample.palette[cell]
        assert sha256(rgb).hexdigest()==case['rgb'][-1]
        x=18+(i%3)*402;y=109+(i//3)*310
        page.paste(Image.fromarray(rgb).resize((384,256),Image.Resampling.NEAREST),(x,y))
        g.text((x,y+264),f"{case['caption']}   /   seed {case['seed']}",font=font(16,True),fill='#fcfff8')
    g.text((18,h-42),'TF Flowers training data, CC BY 2.0. Photographer credits and sources in TF-FLOWERS-CREDITS.txt.',font=font(15),fill='#9ebdb6')
    dst=folder/'checks/selected.png'
    page.save(dst)
    print('Verified final native stages:',dst)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('model',nargs='?',default='studio')
    p.add_argument('--selected',action='store_true')
    args=p.parse_args()
    assert family(args.model)=='Studio' or (family(args.model)=='Lens' and args.selected)
    (selected if args.selected else render)(args.model)

