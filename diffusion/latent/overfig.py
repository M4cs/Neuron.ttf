"""Diagnostic panels from measured palette-index arrays, no smoothing."""
from detail import *
from PIL import Image,ImageDraw,ImageFont
def sheet(panels,path,columns,zoom=2):
    w=192*zoom;h=128*zoom
    pal=np.array(get(OUT/'overbank/codec.json')['palette'],dtype='u1')
    rows=(len(panels)+columns-1)//columns
    im=Image.new('RGB',(columns*(w+4)+4,rows*(h+31)+4),'#14121F')
    draw=ImageDraw.Draw(im)
    try:font=ImageFont.truetype('consola.ttf',13)
    except OSError:font=ImageFont.load_default()
    for i,(px,caption) in enumerate(panels):
        a=Image.fromarray(pal[px])
        x=(i%columns)*(w+4)+4;y=i//columns*(h+31)+4
        im.paste(a.resize((w,h),Image.Resampling.NEAREST),(x,y))
        draw.text((x+8,y+h+6),caption,font=font,fill='white')
    im.save(path)
def teacher(folder):
    m=get(folder/'teacher.json')
    x=np.fromfile(folder/'teacher.u8','u1').reshape(-1,128,192)
    assert len(x)==len(m['labels'])
    rows=[(image,' / '.join([a['actor'],a['action'],a['setting'],a['light']])) for image,a in zip(x,m['labels'])]
    sheet(rows,folder/'teacher.png',3)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('model',nargs='?',default='overland')
    teacher(OUT/p.parse_args().model)
