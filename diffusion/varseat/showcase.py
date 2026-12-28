"""Original source alignment previews. Use only QA assets, never inference data."""
from preview import *
import varweather as weather,wonderworld as worlds
SCENES=[
('wizard',0,'unicorn',1,'floating citadel','sunset'),
('fox',1,'dragon',1,'pine mountain lake','daylight'),
('robot',2,'t-rex',0,'Tokyo at night','neon dusk'),
('rabbit',2,'horse',2,'snowy mountains','daylight'),
('toad',0,'elephant',1,'forest','sunset'),
('red panda',3,'camel',1,'desert','daylight'),
('pelican',1,'dolphin',2,'beach','daylight'),
('bird',0,'tiger',2,'autumn Japanese village','afternoon'),
('cat',2,'pegasus',0,'deep space','violet'),
('dog',4,'rhinoceros',3,'meadow','daylight'),
('bear',4,'sauropod',3,'meadow','sunset'),
('wizard',4,'whale',3,'underwater reef','twilight')]
def show():
    faces=heads()
    scenery=[a.load('test_design') for a in (worlds,weather)]
    rr,mount=mounts.load(None);lookup={(r['name'],r['layout']):p for r,p in zip(rr,mount)}
    sheet=Image.new('RGB',(1200,1300),'#151526');d=ImageDraw.Draw(sheet)
    d.text((16,12),'Riders and mounts',font=font(30,True),fill='#fff1cf')
    d.text((16,54),'Body, mount and portrait registration   /   Source labels with independent objects   /   Last row holds out both pose and mount design',font=font(16),fill='#bad6d9')
    for j,(name,g,animal,layout,setting,light) in enumerate(SCENES):
        backgrounds=[p for rows,z in scenery for q,p in zip(rows,z) if q['setting']==setting and q['light']==light]
        row=s.controls(design=name,gesture=g)
        b,f=s.render(row)
        image=composite(backgrounds[0],b,lookup[animal,layout],portrait(row,faces),f)
        x=14+(j%3)*394;y=91+(j//3)*299
        sheet.paste(Image.fromarray(s.PALETTE[image]).resize((384,256),Image.Resampling.NEAREST),(x,y))
        d.text((x,y+262),name.title()+'   /   '+animal.title()+'   /   '+row['pose'].title(),font=font(16,True),fill='#ffe2aa')
    sheet.save(ROOT/'showcase.png')
    sheet=Image.new('RGB',(1416,390),'#151526');d=ImageDraw.Draw(sheet)
    d.text((14,8),'Reserved pose 4   /   All 14 held mount designs   /   Source alignment only',font=font(18,True),fill='#ffe2aa')
    pal=np.vstack([s.PALETTE,np.uint8([234,211,176])])
    for j,animal in enumerate(mounts.NAMES):
        rider=s.DESIGNS[(j*7+2)%11];row=s.controls(design=rider,gesture=4)
        b,f=s.render(row);image=composite(b,lookup[animal,3],portrait(row,faces),f)
        x=12+(j%7)*200;y=44+(j//7)*170
        sheet.paste(Image.fromarray(pal[image]),(x,y))
        d.text((x,y+132),rider.title()+'   /   '+animal.title(),font=font(14,True),fill='#fff1cf')
    sheet.save(ROOT/'held.png')
if __name__=='__main__':show()

