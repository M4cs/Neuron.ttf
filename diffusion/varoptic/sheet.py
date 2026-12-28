"""Local score figures from the validated OpenType outputs and their common input."""
from fit import *
from PIL import Image,ImageDraw,ImageFont,PngImagePlugin
FONTS=Path('C:/Windows/Fonts')
def face(kind,size):
    choices={'main':('segoeui.ttf','DejaVuSans.ttf'),'strong':('seguisb.ttf','DejaVuSans-Bold.ttf'),
             'weight':('segoeuib.ttf','DejaVuSans-Bold.ttf'),'mono':('consola.ttf','DejaVuSansMono.ttf')}
    a,b=choices[kind]
    return ImageFont.truetype(str(FONTS/a if (FONTS/a).exists() else b),size)
def figure(detail=False):
    meta=read(OUT/'sources.json')['cyclists']
    stats=read(OUT/'metrics.json')
    bg='#10151d'
    ash='#aeb9c8'
    white='#f0f5f8'
    hi='#89e5c0'
    ink='#263241'
    w,h=1632,1450
    paper=Image.new('RGB',(w,h),bg)
    d=ImageDraw.Draw(paper)
    def put(x,y,words,size=16,fill=white,style='main'):
        assert d.textlength(words,font=face(style,size))+x <=w-8,words
        d.text((x,y),words,font=face(style,size),fill=fill,anchor='lt')
    put(30,22,'NEURON.TTF   /   OPTIC     •     LOCAL RECONSTRUCTION STUDY      /      0'+('2' if detail else '1'),17,hi,'mono')
    put(30,55,'Where fine detail survives' if detail else 'How much of a photo can a font preserve?',36,white,'weight')
    put(30,107,('48 × 32 crops, 8× nearest-neighbor view. ' if detail else '192 × 128 pixels, 2× nearest-neighbor view. ')+
       'Each TTF decodes a complete string of image codes. No prompt or diffusion model is involved.',19,ash)
    labels=[('Input photo',None),('VarFine  ·  16 colors','Fine'),('4 × 4  ·  255 colors','Photo4'),('2 × 2  ·  255 colors','Photo2')]
    crops=[(62,9),(20,68),(32,60),(105,76)]
    for j,(head,bank) in enumerate(labels):
        col=30+397*j
        tint=hi if j==3 else white
        put(col,156,head,23,tint,'strong')
        if not bank:
            put(col,192,'Cropped and downsampled RGB',16,ash)
            arr=np.load(OUT/'reference.npy')
        else:
            a=stats['native'][bank]
            b=stats['metrics'][bank]['cyclists']
            put(col,192,f"{a['codes']:,} codes  ·  {b['pooled_psnr']:.2f} dB  ·  {b['ssim_y']:.3f} SSIM",16,ash)
            arr=np.load(OUT/bank/'cyclists.npy')
        for i,im in enumerate(arr):
            top=222+i*294
            if detail:
                x,y=crops[i]
                im=im[y:y+32,x:x+48]
            paper.paste(Image.fromarray(im).resize((384,256),Image.Resampling.NEAREST),(col,top))
            if j==0:
                m=meta[i]
                credit=f"{m['sourceTitle']}  /  {m['author']}  •  {m['page']}  •  CC BY 2.0"
                put(col,top+265,credit,15,ash)
                if detail:
                    put(1390,top+265,f"Crop origin  {x:03d}, {y:03d}",15,hi,'mono')
    d.line((30,1393,w-30,1393),fill=ink,width=1)
    put(30,1405,'Photos cropped, resized and quantized under https://creativecommons.org/licenses/by/2.0/  •  Metrics use the four full images, pooled RGB PSNR and mean luma SSIM.',15,ash)
    put(30,1426,'All decoded images passed exact HarfBuzz checks. Both 255-color dictionaries use TF Flowers training data only. Per-image credits accompany this study.',15,ash)
    info=PngImagePlugin.PngInfo()
    info.add_text('Description','Source crops, resizing and VQ. '+json.dumps(meta,ensure_ascii=False))
    paper.save(OUT/('detail.png' if detail else 'comparison.png'),pnginfo=info)
if __name__=='__main__':
    figure();figure(True)

