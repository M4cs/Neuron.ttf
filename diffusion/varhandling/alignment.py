"""Alignment stress cases. Composite the held pose with actual CPU object predictions."""
from learn import *
from display import fixture,font,composite
from varhandling.correction import offsets,translate
from PIL import Image,ImageDraw
CASES=[
    ('red panda','eating','blackberry',2),('wizard','eating','carrot',1),
    ('rabbit','eating','pizza',1),('fox','eating','eggplant',0),
    ('robot','holding','cucumber',0),('dog','carrying','carrot',1),
    ('bird','catching','watermelon',0),('toad','throwing','pizza',0),
    ('cat','reading','spellbook',0),('pelican','lifting','magic-orb',0),
    ('bear','drinking','coffee-mug',0),('wizard','holding','blackberry',0)]
def build():
    meta,allfields,rows,x=load()
    lookup={(m['noun'],m['layout']):i for i,m in enumerate(meta)}
    index=[lookup[obj,k] for d,a,obj,k in CASES]
    pred=allfields[index]
    delta=offsets(pred,release='hand')
    aligned=translate(pred,delta)
    heads=fixture()
    palette=np.vstack([vh.PALETTE,np.uint8([229,205,169])])
    out=Image.new('RGB',(1272,1340),'#181629')
    draw=ImageDraw.Draw(out)
    def text(x,y,s,px=16,bold=False,color='#fff3ca'):draw.text((x,y),s,font=font(px,bold),fill=color)
    text(15,9,'What changes when a prop moves a few pixels?',27,True)
    text(15,49,'Held gesture 5 with predicted object stamps. Centered on the left, shared mask-based correction on the right. Training preview only.',16,False,'#bacadb')
    for j,(d,a,obj,k) in enumerate(CASES):
        r=vh.controls(action=a,design=d,gesture=5)
        px,py=r['prop']
        u,v=r['face']
        dx,dy=delta[j]
        xx=max(0,min(92,int(px*.61+u*.39)-50));yy=max(0,min(74,py-27))
        x=16+(j%2)*632;y=86+(j//2)*206
        text(x,y,f'{d.title()}   /   {a}   /   {obj}',16,True)
        text(x+451,y,'Shift  '+f'{dx:+} , {dy:+} px',16,False,'#8be3d9')
        for i,z in enumerate((pred[j],aligned[j])):
            q=composite(r,heads,z)
            image=Image.fromarray(palette[q[yy:yy+54,xx:xx+100]])
            out.paste(image.resize((300,162),Image.Resampling.NEAREST),(x+i*308,y+25))
    out.save(ROOT/'registration.png')
if __name__=='__main__':build()

