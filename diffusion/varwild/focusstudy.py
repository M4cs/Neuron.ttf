"""Small blinded foreground calibration. Only training images can enter the sheets.
Every displayed ID has one visual detail rating. Ratings are not identity labels.
"""
from frame import *
CAL=ROOT/'foreground'
TAGS=['cat','dog','car','bird']
def inventory():
    CAL.mkdir(exist_ok=True)
    src=ROOT/'focused-pilot'
    for k in ['CREDITS.txt','LICENSE-Metadata.txt']:shutil.copyfile(src/k,CAL/k)
    x=np.load(src/'pixels.npy',mmap_mode='r')
    rows=read(src/'rows.json')
    ptrs={}
    for k in TAGS:
        # Stratify across the automatic target scores. Don't expose any scores.
        items=sorted([r for r in rows if r['split']=='train' and r['category']==k],key=lambda r:r['focusWeight'])
        rng=np.random.default_rng(3865+TAGS.index(k))
        ix=np.array([int(rng.choice(chunk)) for chunk in np.array_split(np.arange(len(items)),100)])
        rng.shuffle(ix)
        pages=[items[j] for j in ix]
        ptrs[k]=[dict(id=r['record'],crop=r['crop'],digest=r['resized']) for r in pages]
        page=Image.new('RGB',(1020,816),'#142127')
        panel=ImageDraw.Draw(page)
        font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',12)
        for j,r in enumerate(pages):
            v=x[r['index']]
            assert r['resized']==sha(v)
            p=102*(j%10);q=80*(j//10)
            page.paste(Image.fromarray(v).resize((96,64),Image.Resampling.LANCZOS),(p,q))
            panel.text((p+34,q+64),f'{j:02}',font=font,fill='white')
        panel.text((6,800),'Training photos    /    Wikimedia Commons via PD12M    /    CC0    /    '+k+'    /    See CREDITS.txt',font=font,fill='white')
        page.save(CAL/(k+'.png'))
    if (CAL/'rows.json').exists():assert read(CAL/'rows.json')==ptrs
    put(CAL/'rows.json',ptrs)
    print(sha((CAL/'rows.json').read_bytes()))
if __name__=='__main__':inventory()
