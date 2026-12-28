"""Paired caption-and-noise measurements. Native rows plus 160 CPU pairs.
Reference is a generated image from the baseline, not a target photograph.
"""
from numerical import *
from scipy.ndimage import uniform_filter,gaussian_filter
def ssim(a,b):
    aa=uniform_filter(a,(1,7,7));bb=uniform_filter(b,(1,7,7))
    va,vb=uniform_filter(a*a,(1,7,7))-aa*aa,uniform_filter(b*b,(1,7,7))-bb*bb
    co=uniform_filter(a*b,(1,7,7))-aa*bb
    return ((2*aa*bb+6.5025)/(aa**2+bb**2+6.5025)*(2*co+58.5225)/(va+vb+58.5225))[:,3:-3,3:-3].mean((1,2))
def meter(x,match):
    x=x.astype('f')
    ref=match.astype('f')
    L=np.array([.299,.587,.114],'f')
    y=x@L; yr=ref@L
    grad=(np.abs(np.diff(y,axis=1)).mean((1,2))+np.abs(np.diff(y,axis=2)).mean((1,2)))/2
    fine=(y-gaussian_filter(y,(0,1.2,1.2)))
    def pool(a):return a.reshape(len(a),8,16,12,16,3).mean((2,4))
    delta=(pool(x)-pool(ref))**2
    coarse=pool(x).reshape(5,32,-1)
    distances=(((coarse[:,:,None,:]-coarse[:,None,:,:])**2).mean(-1))**.5
    close=int((np.triu(distances<12,1)).sum())
    return dict(captionPairsClose=close,coarseRMS=float(np.sqrt(delta.mean())),rgbRMS=float(np.sqrt(np.mean((x-ref)**2))),ssim=float(ssim(y,yr).mean()),meanAbsGradient=float(grad.mean()),highFrequencyRMS=float(np.sqrt(np.mean(fine**2))))
def compare(title,names,panels):
    root=PH/'comparisons'/title;root.mkdir(exist_ok=True,parents=True)
    cols=len(names)
    w,h=384,256
    board=Image.new('RGB',((w+12)*cols+12,len(panels)*(h+36)+123),'#101b23')
    d=ImageDraw.Draw(board)
    d.text((12,8),'Neuron.ttf   /   Identical text and seed',font=typography(28,True),fill='#f5f0e7')
    d.text((12,45),'Native HarfBuzz    ·    192 × 128    ·    16 steps    ·    No input image',font=typography(16),fill='#90dbc0')
    report=[]
    texts=[]
    for i,name in enumerate(names):
        m=Iris(name,False)
        x=12+i*(w+12)
        size=(m.d/'Latent.ttf').stat().st_size
        stamp=sha((m.d/'Latent.ttf').read_bytes())
        d.text((x,74),name.capitalize()+f'    ·    {size/1e6:.1f} MB',font=typography(18,True),fill='#ebede7')
        images=[];lines=[]
        for prompt in m.prior['prompts']:
            for seed in range(32):
                line=m.text(prompt,seed)
                lines.append(sha(line.encode()))
                img=list(m.sample(line))[-1][1]
                images.append(m.palette[img])
                if (prompt,seed) in panels:
                    j=panels.index((prompt,seed))
                    y=101+j*(h+36)
                    final=m.font.shape(line,16)
                    assert np.array_equal(final,img)
                    view=Image.fromarray(m.palette[final]).resize((w,h),Image.Resampling.NEAREST)
                    board.paste(view,(x,y))
                    d.text((x,y+h+5),prompt+'   /   '+str(seed),font=typography(15),fill='#f5f4f0')
        images=np.stack(images)
        if i==0:ref=images;texts=lines
        assert lines==texts and len(lines)==160
        result=dict(key=name,sha=stamp,bytes=size,native=len(m.font.times),p50=float(np.median(m.font.times)),**meter(images,ref))
        report.append(result)
        print(name,{k:round(v,3) if isinstance(v,float) else v for k,v in result.items() if k!='sha'},flush=True)
        del m
    extra=next((PH/key for key in names if (PH/key/'COMMONS-CREDITS.txt').exists()),None)
    note='TF Flowers · CC BY 2.0 · PD12M Commons · CC0 labels · See accompanying credits and metadata license.' if extra else 'TF Flowers · CC BY 2.0 · See adjacent TF-FLOWERS-CREDITS.txt for the photographers, license and sources.'
    d.text((12,board.height-20),note,font=typography(14),fill='#accecf')
    board.save(root/'native.png')
    put(root/'report.json',dict(reference=names[0],frames=160,inputs=texts,proven=panels,results=report))
    import shutil
    shutil.copyfile(CACHE/'LICENSE.txt',root/'TF-FLOWERS-CREDITS.txt')
    if extra:
        for f in ['COMMONS-CREDITS.txt','LICENSE-Metadata.txt']:shutil.copyfile(extra/f,root/f)
if __name__=='__main__':
    compare(sys.argv[1],sys.argv[2:],[('a sunflower',21),('a rose',1),('a daisy',7),('a dandelion',5),('a tulip',16),('a sunflower',9)])
