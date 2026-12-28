"""Readable nearest-pixel rider and intervention sheets from diagnostic arrays."""
from source import *
from PIL import Image,ImageDraw,ImageFont
import argparse,re

def font(sz,strong=False,mono=False):
    name=('consolab' if strong else 'consola') if mono else ('segoeuib' if strong else 'segoeui')
    try:return ImageFont.truetype(name+'.ttf',sz)
    except OSError:return ImageFont.load_default(size=sz)
paper='#f7f5ee';ink='#151927';muted='#535765';red='#bf3818'
def paste(page,array,point,z=1,at=None,window=None):
    a=vc.PALETTE[array]
    if at is not None:
        u,v=center(at);w,h=window
        x=min(max(0,u-w//2),a.shape[1]-w)
        y=min(max(0,v-h//2),a.shape[0]-h)
        a=a[y:y+h,x:x+w]
    tile=Image.fromarray(a)
    if z!=1:tile=tile.resize((tile.width*z,tile.height*z),Image.Resampling.NEAREST)
    page.paste(tile,point)

def contact_sheet(key,firstOnly):
    d=ROOT/key;source=get(d/'details.json');pred=get(d/'image-only.json')['predictions']
    data=np.load(VAR/key/'robot.npz')['pixels'];ref=np.load(d/'diagnostic-only.npz')['reference']
    n=10 if firstOnly else 16
    page=Image.new('RGB',(1572,150+298*(n//2)),paper);draw=ImageDraw.Draw(page)
    draw.text((29,12),'Do the hands and wheels survive the font?',font=font(35,True),fill=ink)
    draw.text((1543,28),'NEURON.TTF    /    '+key.upper()+'    /    192 × 128',font=font(17,True,True),fill=muted,anchor='ra')
    draw.text((30,68),'Source uses the requested pose over matching scenery. TTF comes from native shaping. Figures show agreement on visible source pigments.',font=font(19),fill=muted)
    draw.text((30,97),'The detector searches for two hand and grip patterns. It cannot reliably distinguish a one-pixel gap. Each crop uses the same screen coordinates in both rows.',font=font(17),fill=muted)
    for i in range(n):
        x=30+(i%2)*774;y=134+(i//2)*298
        r=source[i];a=r['sourceAnchors'];p=pred[i]
        draw.line((x,y,x+738,y),fill='#bbb8b0')
        title='Seed '+str(i).zfill(2)+'   /   '+r['robot'].capitalize()+' on '+r['bike'].capitalize()
        draw.text((x,y+5),title,font=font(18,True),fill=ink)
        msg='Two grips, two wheels' if p['bothGrips'] and p['bothWheels'] else 'Check highlights'
        if not r['correctRobot'] or not r['correctBike']:msg='Both images read as '+p['robot'].capitalize() if r['sourceRobotReadout']==p['robot'] else 'Read as '+p['robot'].capitalize()
        draw.text((x+738,y+8),msg,font=font(14,False,True),fill=muted if r['correctRobot'] and r['correctBike'] else red,anchor='ra')
        for j,label in enumerate(['Source','TTF']):
            draw.text((x,y+101+115*j),label,font=font(16,True),fill=muted)
        specs=[('grips','Hands','handlebar',202,3,(60,36)),('frontWheel','Front','frontAxle',371,2,(56,56)),('rearWheel','Rear','rearAxle',516,2,(56,56)),('face','Head','face',657,2,(56,56))]
        for k,name,site,offset,z,wh in specs:
            value=r['reference'][k]['pigment']
            draw.text((x+offset,y+35),name+' '+f'{value*100:.0f}%',font=font(14,True,True),fill=muted,anchor='ma')
            for j,frame in enumerate([ref[i],data[i]]):
                paste(page,frame,(x+offset-wh[0]*z//2,y+56+115*j),z,a[site],wh)
    page.save(d/('hands-wheels-10.png' if firstOnly else 'hands-wheels.png'))

def source_sheet():
    a=np.load(TEST/'samples.npz')['images'];r=get(TEST/'samples.json')
    y=[x for x in get(TEST/'predictions.json') if x['meta']['pose']==200 and x['meta']['kind']=='valid' and x['meta']['pair']=='train']
    assert len(a)==len(r)==len(y)==12
    page=Image.new('RGB',(1624,1024),paper);draw=ImageDraw.Draw(page)
    draw.text((26,13),'Source drawings   /   twelve familiar pairings, held pose 200',font=font(33,True),fill=ink)
    draw.text((26,68),'Every pose in the probe fit was below 160. Each caption gives the source design and the image-only prediction.',font=font(18),fill=muted)
    for i,(data,row,test) in enumerate(zip(a,r,y)):
        x=26+i%4*396;v=115+i//4*301
        paste(page,data,(x,v),2)
        pred=test['visual']
        draw.text((x,v+263),row['robot']+' / '+row['bike'],font=font(15,True,True),fill=ink)
        draw.text((x+384,v+263),'read '+pred['robot']+' / '+pred['bike'],font=font(14,False,True),fill=muted if test['pair'] else red,anchor='ra')
    page.save(TEST/'source-pairs.png')
def knockout_sheet():
    # Regenerate the exact evaluation rows for one representative held-pose case.
    rng=np.random.default_rng(78691)
    rows,g=frozen();unused=[i for i in rows if i not in set(g['train'])|set(g['calibration'])]
    entries=get(TEST/'predictions.json')
    probe=[e for e in entries if e['meta']['kind']=='gap' and e['bothGrips']][0]
    pos=probe['meta'];a,b,s=pos['robot'],pos['bike'],pos['pose']
    sample=[e for e in entries if (e['meta']['robot'],e['meta']['bike'],e['meta']['pose'])==(a,b,s)]
    r=vc.controls(dict(color='silver',paint=s%4,light='sunset'),s,a,b)
    source,parts,anchor=render(r);vc.close()
    worlds=layer('world')
    for pair in vc.TRAIN_PAIRS:
        for seed in range(200,216):
            back=worlds[rng.choice(unused)]
            if (pair,seed)==((a,b),s):break
            if seed<=203:roughen(np.zeros((128,192),'u1'),rng,.15)
        if (pair,seed)==((a,b),s):break
    page=Image.new('RGB',(1540,616),paper);d=ImageDraw.Draw(page)
    d.text((27,13),'A one-pixel break can fool the detector',font=font(33,True),fill=ink)
    d.text((27,66),'Held source pose '+str(s)+'   /   '+a+' on '+b+'   /   controlled procedural drawings',font=font(17),fill=muted)
    for i,(kind,label) in enumerate([('valid','Intact'),('hand','Hand removed'),('grip','Grip removed'),('move','Hand shifted'),('gap','One-pixel gap')]):
        row=next(e for e in sample if e['meta']['kind']==kind)
        x=27+300*i
        img,ids=cut(source,parts,back,kind,pos['side'],pos['wheel'])
        z=anchor[pos['side']+'Grip']
        paste(page,img,(x,137),8,z,(36,27))
        d.text((x,106),label,font=font(18,True),fill=ink)
        actual=bool(contact(ids,anchor)[pos['side']+'Contact'])
        d.text((x,361),'Source   '+('touching' if actual else 'separated'),font=font(15,True,True),fill=muted)
        d.text((x,386),'Probe    '+('contact' if row['alteredLocated'] else 'missing'),font=font(15,True,True),fill=red if row['alteredLocated']!=actual else ink)
        lookup=np.full((35,3),[231,228,217],'u1')
        lookup[PART[pos['side']+'Hand']]=[33,121,147]
        lookup[PART[pos['side']+'Grip']]=[237,86,45]
        u,v=center(z);crop=lookup[ids[v-8:v+8,u-16:u+16]]
        page.paste(Image.fromarray(crop).resize((288,144),Image.Resampling.NEAREST),(x,426))
    d.text((27,579),'Source masks show the hand in teal and the handle in orange. The visual detector receives only the upper raster.',font=font(16),fill=muted)
    page.save(TEST/'gap.png')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('run')
    k=p.parse_args().run
    assert re.fullmatch('[a-zA-Z0-9_-]+',k)
    source_sheet();knockout_sheet()
    for flag in [True,False]:contact_sheet(k,flag)
