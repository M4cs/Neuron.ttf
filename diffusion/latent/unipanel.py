"""Matched proofs from the numerical teachers, student field, and shaped font."""
from detail import *
from PIL import Image,ImageDraw,ImageFont
def sheet(source,labels,columns,path,title,scale=2):
    w,h=192*scale,128*scale
    n=(len(labels)+columns-1)//columns
    pal=np.array(get(OUT/'unibank/codec.json')['palette'],'uint8')
    canvas=Image.new('RGB',(columns*(w+10)+10,n*(h+36)+44),'#11131e')
    draw=ImageDraw.Draw(canvas)
    def font(size):
        try:return ImageFont.truetype('consola.ttf',size)
        except OSError:return ImageFont.load_default()
    draw.text((10,9),title,fill='#ffad6a',font=font(17))
    for j,(label,pixels) in enumerate(zip(labels,source)):
        x=10+j%columns*(w+10);y=40+j//columns*(h+36)
        canvas.paste(Image.fromarray(pal[pixels]).resize((w,h),Image.Resampling.NEAREST),(x,y))
        draw.text((x+2,y+h+4),label,fill='#e7e9fd',font=font(min(14,int(w/(max(1,len(label))*.57)))))
    canvas.save(path)
def teachers(name):
    d=OUT/name
    x=np.fromfile(d/'teacher.u8','u1').reshape(-1,128,192)
    labels=get(d/'teacher.json')['labels']
    sheet(x,[r['color']+' '+r['actor']+' '+r['action']+' / '+r['setting']+' / '+r['light'] for r in labels],3,d/'draft.png','JOINT MODEL   /   Offline teacher controls before quantization   /   seed 0')
if __name__=='__main__':
    teachers('unified')
