"""Shared PLAY trace and full-resolution, position-checked 16-bit readouts."""
from vista import (Iris, PH, CREDITS, digest, get, root, save, selection, snapshot,
                   np, hb, sha256, Image, ImageDraw, ImageFont, re, time)
from check import Font,decode
from fontTools.ttLib import TTFont

WIDTHS=(96,192,384)
TABLES=('GSUB','GPOS','GDEF','cmap','fvar','CPAL')
TOPICS=('Red panda','Airplane','Waterfall')
DEFAULT=('a red panda in a forest','an airplane','a waterfall')
def base_hashes(d):
    # The recorded prompt/seed pairs are the contract, independently of the editor.
    return {k:v for k,v in snapshot(d).items() if k not in ('cards.json','picks.json')}
def paths(key):
    base=root(key)
    layers=PH.parent/'layers'/key
    assert layers.resolve().parent==(PH.parent/'layers').resolve()
    assert not (layers/'tiers').is_symlink()
    return {96:layers/'small',192:base,384:layers/'large'},layers/'tiers'
def prepare(key):
    sources,out=paths(key)
    (out/'checks').mkdir(exist_ok=True,parents=True)
    return sources,out
def examples(key,prompts=None,seeds=None):
    d=root(key);b=get(d/'prior.json')['ring']
    ls=selection(d)
    result=[]
    for i,(topic,fallback) in enumerate(zip(TOPICS,DEFAULT)):
        kind=next(b['words'][w] for w in fallback.split() if w in b['words'])
        entry=next((c for c in ls if c['label']==kind),None)
        prompt=prompts[i] if prompts else entry['prompt'] if entry else fallback
        seed=seeds[i] if seeds else entry['seed'] if entry else 0
        assert re.fullmatch(r'[a-z]+(?: [a-z]+)*',prompt) and len(prompt)<=128
        assert next(b['words'][w] for w in prompt.split() if w in b['words'])==kind
        assert isinstance(seed,int) and 0<=seed<=4294967295
        result.append(dict(id='scene'+str(i),prompt=prompt,seed=seed,subject=topic,label=kind))
    return result
def gallery(key,indices,paired=False):
    assert 1<=len(indices)<=6 and len(set(indices))==len(indices)
    d=root(key);cards=get(d/('cards.json' if (d/'cards.json').exists() else 'picks.json'))
    by_input={(c['prompt'],c['seed']):c for c in selection(d)}
    result=[]
    for number,index in enumerate(indices):
        assert 0<=index<len(cards)
        entry=cards[index]
        row=by_input[entry['prompt'],entry['seed']] if isinstance(entry,dict) else by_input[tuple(entry)]
        result.append(dict(id='scene'+str(number),prompt=row['prompt'],seed=row['seed'],card=index,
                           subject=row['title'],label=row['label']))
    if not paired:return result
    assert key=='harbor' and indices==list(range(6))
    source=get(d/'plain/checks/local-kit/kit.json')['controls']
    final=[]
    for k,pet in [(0,'dog'),(2,'cat')]:
        c=result[k]
        first,other=source[pet]['controls']
        assert c['prompt']==first['prompt']==other['prompt']=='a '+pet
        assert c['seed']==first['seed']==other['seed']-64
        assert first['choices']['style']==other['choices']['style']
        assert all(a!=b for a,b in zip(first['choices']['states'],other['choices']['states'],strict=True))
        final.extend([c,dict(c,petControl=pet,seed=other['seed'])])
        del final[-1]['card']
    final.extend(result[k] for k in (1,3,4,5))
    return [dict(c,id='scene'+str(i)) for i,c in enumerate(final)]
def fingerprint(key):
    sources,_=paths(key)
    data={}
    for w,folder in sources.items():
        file=folder/'Latent.ttf'
        if not file.exists():raise FileNotFoundError('Awaiting '+str(file))
        m=get(folder/'Latent.json');b=w//96
        assert (m['width'],m['height'],m['block'],m['w'],m['h'],m['N'],m['T'],m['K'])==(w,64*b,b,96,64,6144,16,12288)
        assert (m['inkBits'],len(m['palette']))==(16,4096)
        with TTFont(file,lazy=True) as f:
            hashes={tag:sha256(f.getTableData(tag)).hexdigest() for tag in TABLES}
        data[str(w)]=dict(file=key.capitalize()+'-'+str(w)+'.ttf',family='Layer'+str(w),width=w,height=b*64,
                          block=b,bytes=file.stat().st_size,ttf=digest(file),metadata=digest(folder/'Latent.json'),
                          decoder=digest(folder/'decoder.u16'),tables=hashes)
    for tag in TABLES:
        assert len({v['tables'][tag] for v in data.values()})==1,('table differs',tag)
    return data
def dictionary(src,w):
    b=w//96;book=np.fromfile(src/'decoder.u16','<u2').reshape(12288,b*b)
    assert int(book.max())<4095
    return np.vstack([book,np.full((1,b*b),4095,dtype='<u2')])
def trace(model,line,t,grid):
    buf=hb.Buffer();buf.add_str(line);buf.guess_segment_properties()
    model.trace.set_variations({'PLAY':t});hb.shape(model.trace,buf)
    ids=np.array([q.codepoint for q in buf.glyph_infos],np.int32)
    assert ids.shape==(6145,) and ids[-1]==model.meta['end']
    assert np.array_equal(model.symbols[grid.ravel()],ids[:-1]),('trace',t)
def readout(font,line,t,z):
    """Read the actual glyph IDs, including codes whose output patch happens to coincide."""
    m=font.meta
    buf=hb.Buffer();buf.add_str(line);buf.guess_segment_properties()
    font.hb.set_variations({'PLAY':t})
    tic=time.perf_counter();hb.shape(font.hb,buf)
    font.times.append((time.perf_counter()-tic)*1000)
    ids=np.array([q.codepoint for q in buf.glyph_infos],np.int32)
    assert ids.shape==(6144*3+1,) and ids[-1]==m['end']
    plane=ids[:-1].reshape(64,96,3);k=1 if m.get('paired') else 2
    assert (plane[:,:,0]==np.asarray(m['xs'])[None,:]).all()
    assert (plane[:,:,3-k]==np.asarray(m['ys'])[:,None]).all()
    assert np.array_equal(plane[:,:,k],np.asarray(m['symbols'])[z]),(font.W,t,'latent glyph IDs')
    xy=np.array([(p.x_offset,p.y_offset,p.x_advance,p.y_advance) for p in buf.glyph_positions],np.int32)
    assert (xy[-1]==[0,0,font.W*font.scale,0]).all() and not xy[:-1,2:].any()
    pos=xy[k:-1:3,:2].reshape(64,96,2)
    assert (pos[:,:,0]==np.arange(96)[None,:]*font.B*font.scale).all()
    assert (pos[:,:,1]==-np.arange(64)[:,None]*font.B*font.scale).all()
    actual=plane[:,:,k]-m['symbols'][0]
    assert np.array_equal(actual,z)
    return decode(actual,font.book)
def native(key,records):
    tic=time.perf_counter();src,out=prepare(key);profile=fingerprint(key)
    inputs=base_hashes(src[192])
    model=Iris('lumen/'+key,trace=True)
    lines=[];grids={};frames={}
    for row in records:
        name=row['id'];line=model.text(row['prompt'],row['seed'])
        row.update(chars=len(line),sha256=sha256(line.encode('ascii')).hexdigest(),latents=[],indices={},rgb={})
        lines.append(line)
        for t,(grid,_) in enumerate(model.sample(line)):
            trace(model,line,t,grid)
            grids[name,t]=grid
            row['latents'].append(sha256(grid.astype('<u2')).hexdigest())
        assert len(set(row['latents']))==17 and model.choices['label']==row['label']
        row['choices']=model.choices
    print(key,'matched reference and native trace',len(grids)*6144,'latent sites',flush=True)
    for w,d in src.items():
        font=model.font if w==192 else Font(d/'Latent.ttf')
        for field in ('N','w','h','T','alphabet','prefix','symbols','palette','K'):
            assert font.meta[field]==model.meta[field],(w,field)
        book=dictionary(d,w)
        assert np.array_equal(font.book,book),('mismatch between glyph colors and decoder',w)
        for c,line in zip(records,lines,strict=True):
            name=c['id']
            c['indices'][str(w)]=[];c['rgb'][str(w)]=[]
            for t in range(17):
                grid=grids[name,t]
                expected=decode(grid,book)
                actual=readout(font,line,t,grid)
                assert actual.dtype==np.uint16 and np.array_equal(actual,expected),(w,name,t)
                assert np.count_nonzero(actual==4095)==np.count_nonzero(grid==12288)*(w//96)**2
                frame=model.palette[actual]
                frames[w,name,t]=frame
                c['indices'][str(w)].append(sha256(actual.astype('<u2')).hexdigest())
                c['rgb'][str(w)].append(sha256(frame).hexdigest())
            assert len(set(c['rgb'][str(w)]))==17 and np.any(actual>255) and not (actual==4095).any()
        profile[str(w)].update(hbMedianMs=round(float(np.median(font.times)),3))
        print(key,w,len(font.times),'shaped frames',profile[str(w)]['hbMedianMs'],'ms median',flush=True)
        del font
    assert inputs==base_hashes(src[192])
    for width,signature in fingerprint(key).items():
        assert all(profile[width][k]==v for k,v in signature.items())
    stamp=dict(key=key,title=key.capitalize(),cases=records,tiers=profile,base=inputs,
               input=sha256(('\n'.join(lines)+'\n').encode('ascii')).hexdigest(),tape=model.n*2+model.meta['prefix'],
               nativeFrames=len(frames),nativePixels=sum(x.size//3 for x in frames.values()),
               sharedLatents=len(grids)*6144,fullFontLatents=len(frames)*6144,seconds=round(time.perf_counter()-tic,3))
    save(out/'checks/native.json',stamp)
    sheet(out,stamp,frames)
    return out,stamp,lines,frames

def pen(image):
    draw=ImageDraw.Draw(image);fonts={}
    def mark(x,y,text,size=14,bright=False):
        if size not in fonts:fonts[size]=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',size)
        draw.text((x,y),text,font=fonts[size],fill='#90f3c5' if bright else '#f7f5ee')
    return mark
CREDIT='Training sources    /    TF Flowers CC BY 2.0   ·   PD12M Commons CC0   ·   See the adjacent attribution files.'
def sheet(out,m,frames):
    im=Image.new('RGB',(1216,124+296*len(m['cases'])),'#102321');label=pen(im)
    label(18,14,m['title']+'.ttf     /     Same prompt, noise and 6,144 sampled sites',24)
    for j,w in enumerate(WIDTHS):
        label(16+j*400,55,f'{w} × {w*2//3}     /     {w//96} × {w//96} patch',17,True)
    for i,c in enumerate(m['cases']):
        y=86+i*296
        for j,w in enumerate(WIDTHS):
            f=frames[w,c['id'],16]
            im.paste(Image.fromarray(f).resize((384,256),Image.Resampling.NEAREST),(16+j*400,y))
        label(16,y+262,c['prompt']+'    /    seed '+str(c['seed'])+'    /    PLAY 16',15)
    label(16,im.height-33,CREDIT,13,True)
    im.save(out/'checks'/'three-sizes.png')
def scout(key,records,amount,width=192):
    assert 1<=amount<=32
    sources,out=prepare(key);m=Iris('lumen/'+key,trace=False)
    font=m.font if width==192 else Font(sources[width]/'Latent.ttf')
    book=dictionary(sources[width],width)
    assert np.array_equal(font.book,book) and font.meta['palette']==m.meta['palette']
    postfix='' if width==192 else '-'+str(width)
    for c in records:
        columns=min(amount,6);rows=(amount+columns-1)//columns
        im=Image.new('RGB',(max(848,columns*204+12),rows*162+85),'#102321')
        label=pen(im);label(12,10,key.capitalize()+'.ttf     /     '+c['prompt']+f'     /     {width} × {width*2//3}     /     PLAY 16',19)
        for seed in range(amount):
            line=m.text(c['prompt'],seed)
            grid=list(m.sample(line))[-1][0]
            actual=readout(font,line,16,grid)
            assert np.array_equal(actual,decode(grid,book))
            x=12+seed%columns*204;y=47+seed//columns*162
            im.paste(Image.fromarray(m.palette[actual]).resize((192,128),Image.Resampling.NEAREST),(x,y))
            label(x,y+131,'Seed '+str(seed),14,True)
        label(12,im.height-28,CREDIT,12)
        dest=out/'checks'/('seeds-'+c['id']+postfix+'.png')
        im.save(dest);print(dest,flush=True)

