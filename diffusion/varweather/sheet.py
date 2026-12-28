"""QA contact sheets from the frozen labels, with no touch-ups."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import varweather as vw
BG='#faf5e9';TEXT='#171426';MUTED='#705566';AC='#bd4238'
def text(art,x,y,label,size=16,color=TEXT):
    ImageDraw.Draw(art).text((x,y),label,font=ImageFont.load_default(size=size),fill=color)
def paste(art,p,x,y,zoom=2):
    im=Image.fromarray(vw.PALETTE[p])
    im=im.resize((192*zoom,128*zoom),Image.Resampling.NEAREST)
    art.paste(im,(x,y))
def main():
    rows,pix=vw.load(None)
    by={(r['world'],r['layout'],r['tone'],r['variant']):r['id'] for r in rows}
    layouts=Image.new('RGB',(1604,1856),BG)
    text(layouts,20,12,'Varweather     /     24 source layouts',28)
    text(layouts,20,50,'Training 01',17,MUTED)
    text(layouts,416,50,'Training 02',17,MUTED)
    text(layouts,812,50,'Training 03',17,MUTED)
    text(layouts,1208,50,'Held design',17,AC)
    for w in range(6):
        for j in range(4):
            idx=by[w,j,(w+j)%2,(w+j+1)%8]
            x=20+j*396;y=78+w*296
            paste(layouts,pix[idx],x,y)
            r=rows[idx]
            text(layouts,x,y+262,r['design']+'    /    '+r['light']+'    #'+str(idx),16,AC if j==3 else TEXT)
    layouts.save(ROOT/'layouts.png')
    pairs=Image.new('RGB',(1612,976),BG)
    text(pairs,20,10,'Matched lighting    /    192 x 128 training scenes',26)
    text(pairs,20,46,'Same layout and seed in each pair. Daylight on the left and sunset on the right.',16,MUTED)
    for w in range(6):
        x=20+794*(w%2);y=79+298*(w//2)
        j=[0,1,2,0,1,2][w]
        for t in range(2):
            idx=by[w,j,t,[6,4,3,1,5,3][w]]
            paste(pairs,pix[idx],x+t*394,y)
        r=rows[idx]
        text(pairs,x,y+263,r['setting']+'    /    '+r['design']+'    /    seed '+str(r['seed']),17)
    pairs.save(ROOT/'lighting.png')
    pad=Image.new('RGB',(1232,618),BG)
    text(pad,18,11,'Floor contacts    /    unobstructed support strip',24)
    text(pad,18,44,'White marks show the left, center and right contact points. The line brackets cover the checked strip.',16,MUTED)
    d=ImageDraw.Draw(pad)
    for w in range(6):
        x=20+(w%3)*400;y=76+(w//3)*270
        idx=by[w,0,0,1]
        paste(pad,pix[idx],x,y)
        d.rectangle((x+127,y+203,x+258,y+214),outline='#17dfdf',width=1)
        for u,v in vw.support(rows[idx],2).values():
            d.ellipse((x+2*u-3,y+2*v-3,x+2*u+3,y+2*v+3),fill='white',outline=TEXT)
    pad.save(ROOT/'contact.png')
if __name__=='__main__':main()
