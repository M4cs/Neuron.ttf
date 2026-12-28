"""Diagnostic sheets generated from the Python data API, one cell per design."""
from pathlib import Path
import sys,hashlib,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from varworld import render,DESIGNS,PALETTE
def controls(setting,j,light,action,variant=0):
    return dict(setting=setting,action=action,view='profile',light=light,horizon=35+variant%2,
                floor=44 if action in ('reading','fishing') else 59 if action in ('driving','riding') else 53,
                cx=61 if action in ('reading','fishing') else 52,sunX=[18,15,22,28][j%4],sunY=[16,18,14,13][j%4],radius=7)
def panel(cases,name,cols=4,zoom=2):
    w,h=192*zoom,128*zoom;gap=6
    n=len(cases)
    out=Image.new('RGB',(cols*(w+gap)+gap,((n+cols-1)//cols)*(h+30)+gap),(16,15,29))
    labels=ImageDraw.Draw(out)
    try:font=ImageFont.truetype('consola.ttf',14)
    except OSError:font=ImageFont.load_default()
    for j,(label,frame) in enumerate(cases):
        color=np.asarray(PALETTE,dtype='uint8')[frame]
        x=gap+(j%cols)*(w+gap);y=gap+j//cols*(h+30)
        out.paste(Image.fromarray(np.repeat(np.repeat(color,zoom,0),zoom,1)),(x,y))
        size=14
        face=font
        while size>10 and labels.textlength(label,font=face)>w-4:
            size-=1
            try:face=ImageFont.truetype('consola.ttf',size)
            except OSError:break
        labels.text((x+2,y+h+5),label,font=face,fill=(239,232,211))
    out.save(HERE/(name+'.png'))
def proof(settings,name):
    cases=[]
    for j,place in enumerate(settings):
        for i,design in enumerate(DESIGNS[place]['train']+DESIGNS[place]['test']):
            light=['daylight','sunset','moonlight','dawn','sunset','daylight','moonlight'][(i+j)%7]
            if light=='dawn' and place in ('mountains','sea cliffs','city','cherry grove'):light='daylight'
            row=controls(place,i,light,['riding','driving','riding','riding','fishing','riding','driving'][i])
            pix=render(row,21+j*11+i,design)
            cases.append((f'{place} / {design} / {light}'+(' / held' if i>=5 else ''),pix))
        row=controls(place,2,'sunset','riding',3)
        cases.append((place+' / alternate seed',render(row,7387,DESIGNS[place]['train'][0])))
    panel(cases,name)
if __name__=='__main__':
    proof(sys.argv[2:],sys.argv[1])
