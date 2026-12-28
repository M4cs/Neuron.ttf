"""Native Lens readouts aligned at 384 × 256. No external image inputs."""
from tier_native import *
from PIL import Image,ImageDraw,ImageFont
def magnify(array,factor):
    return array.repeat(factor,axis=0).repeat(factor,axis=1)
def measure(old,new):
    low=old.astype(np.float32)
    high=new.astype(np.float32)
    diff=np.abs(high-magnify(low,2))
    blocks=high.reshape(len(high)//2,2,high.shape[1]//2,2,3)
    pooled=blocks.mean((1,3))
    changed=blocks.max((1,3))!=blocks.min((1,3))
    return dict(fractionChangedFromNearest=float((diff>0).any(2).mean()),maeNearest=float(diff.mean()),
        nonuniform2x2Fraction=float(changed.any(2).mean()),maeAfterBoxReduction=float(np.abs(pooled-low).mean()))
def panel():
    stamp=get(RUNS/'package.json')
    lines=(ART/'inputs.txt').read_text(encoding='ascii').splitlines()
    assert len(lines)==len(stamp['cases'])==3
    paper=Image.new('RGB',(1224,1068),'#162124')
    draw=ImageDraw.Draw(paper)
    font=lambda sz,bold=False:ImageFont.truetype('C:/Windows/Fonts/'+('seguisb' if bold else 'segoeui')+'.ttf',sz)
    def write(x,y,text,sz,color='#f6f8f0',bold=False):
        f=font(sz,bold)
        assert x+draw.textlength(text,font=f)<1215
        draw.text((x,y),text,font=f,anchor='lt',fill=color)
    write(18,18,'Lens.ttf    /    One line, three resolutions',28,bold=True)
    write(18,65,'Within each row, text, seed and step are identical. Each TTF paints the same 6,144 code positions at a different resolution.',17,'#bbd8ce')
    results={}
    previous={}
    for j,(w,d) in enumerate(SOURCE.items()):
        src=d/'Latent.ttf'
        assert digest(src)==stamp['tiers'][str(w)]['ttf']==digest(ART/NAMES[w])
        f=Font(src)
        x=18+402*j
        write(x,111,f'{w} × {w*2//3}    /    {w//96} × {w//96} patch',20,'#7de3ad',True)
        palette=np.asarray(f.meta['palette'],np.uint8)
        for i,(row,line) in enumerate(zip(stamp['cases'],lines)):
            key=row['scene']
            y=168+i*289
            if j==0:write(x,y-23,f"{row['caption']}    ·    seed {row['seed']}    ·    step 16",14)
            assert sha256(line.encode()).hexdigest()==row['inputSHA256']
            actual=palette[f.shape(line,16)]
            assert sha256(actual).hexdigest()==row['rgb'][str(w)][16]
            paper.paste(Image.fromarray(magnify(actual,384//w)),(x,y))
            if key in previous:results.setdefault(key,{})[str(w)]=measure(previous[key],actual)
            previous[key]=actual
    write(18,1029,'Native HarfBuzz output at a common scale. TF Flowers training data, CC BY 2.0. See TF-FLOWERS-CREDITS.txt for photographers and sources.',15,'#abcac2')
    paper.save(RUNS/'comparison.png')
    save(RUNS/'difference.json',results)
    print('Verified nine final outputs at step 16.',flush=True)
    for scene in results:
        print(scene,'2×2 subcells with multiple colors at 384 width: %.1f%%'%(100*results[scene]['384']['nonuniform2x2Fraction']))
if __name__=='__main__':panel()

