"""Render numerical diagnostic panels from raw label matrices and checked native hashes."""
from attribution import *
from sheet import font
from PIL import Image,ImageDraw
from io import StringIO
import csv

WHITE=(249,245,238)
MUTED=(185,202,217)
GOLD=(255,201,118)
MINT=(124,233,212)
GROUND=(14,21,34)
RULE=(52,67,88)
def sample(x):return PAL[x]
def diff(a,b):return np.where((a!=b)[...,None],np.uint8(GOLD),np.uint8([35,46,62]))
def panel(kind):
    first=kind=='controls'
    ids=[0,1,2] if first else [0,1,2,5]
    cols=([('Original','Header A  /  tape 0'),('Noise only','Header A  /  tape 15'),('Changed pixels','Original vs noise only'),
           ('Foreground only','Header B  /  tape 0'),('Backdrop only','Header K  /  tape 0')]
          if first else [('Current','Native font'),('Shared draws','Native 8 x 8 groups'),('Stronger neighbors','Numerical 2x residual'),
            ('Hot sampling','Numerical T = 1.00'),('Changed pixels','Current vs 2x residual')])
    w=2016;stride=314
    im=Image.new('RGB',(w,180+len(ids)*stride+34),GROUND)
    pen=ImageDraw.Draw(im)
    def text(x,y,label,size=18,c=WHITE,bold=False):pen.text((x,y),label,font=font(size,bold),fill=c)
    text(24,14,'Which part of the text shapes the scene?' if first else 'How much more can the local draw change?',32,WHITE,True)
    text(26,64,'Green columns match the actual font at PLAY 8. Each of the last two columns changes a single letter. Gold dots mark exact palette changes.'
         if first else 'Tape 15 with selector A. Sharing repeats each group’s upper-left draw. Orange columns show numerical tests.',20,MUTED)
    for k,(a,b) in enumerate(cols):
        x=24+396*k
        text(x,102,a,21,MINT if k<2 or (first and k>2) else GOLD,True)
        text(x,134,b,17,MUTED)
    native=get(HERE/'native-varpantry.json')
    tapes=get(HERE/'native-tapes.json')
    report=get(HERE/'attribution.json')
    for j,i in enumerate(ids):
        rows=raw_cache(i)
        scores=report['cases'][i]
        q=native['cases'][i]
        hashes={case['pixels'] for case in q['records'] if case['stage']==8}
        y=171+j*stride
        pen.line((24,y,w-24,y),fill=RULE)
        text(24,y+8,ALL[i].capitalize(),20,WHITE,True)
        if first:
            a,b,c,d=decode(rows['full'][[0,0,1,10],[0,15,0,0]],BOOK)
            hashes.update(r['pixels'] for r in get(HERE/'layout.json')['native'] if r['prompt']==ALL[i])
            assert all(sha(x.tobytes()) in hashes for x in [a,b,c,d])
            shots=sample(a),sample(b),diff(a,b),sample(c),sample(d)
            note=f"Pixels changed     |     tapes 0 and 15   {np.mean(a!=b)*100:.2f}%     |     A to B   {np.mean(a!=c)*100:.2f}%     |     A to K   {np.mean(a!=d)*100:.2f}%"
        else:
            variants=packed(CACHE/f'variants-{i}.npz')
            a,b,c,d=[decode(variants[k][15],BOOK) for k in ['base','cluster8','guided','T100']]
            assert sha(a.tobytes()) in hashes
            assert sha(b.tobytes()) in {r['pixels'] for r in tapes['cases'] if r['variant']=='cluster8' and r['prompt']==ALL[i] and r['tape']==15}
            shots=sample(a),sample(b),sample(c),sample(d),diff(a,c)
            note=f"Changed relative to current     |     shared  {np.mean(a!=b)*100:.2f}%     |     neighbors  {np.mean(a!=c)*100:.2f}%     |     T = 1   {np.mean(a!=d)*100:.2f}%"
        text(865,y+9,note,18,MUTED)
        for k,q in enumerate(shots):
            im.paste(Image.fromarray(q.repeat(2,0).repeat(2,1)),(24+396*k,y+43))
    text(24,174+len(ids)*stride,'NEURON  /  VARPANTRY     •     192 × 128 output     •     96 × 64 sites     •     fixed example strings     •     palette differences include lighting and texture',17,MUTED)
    im.save(HERE/(kind+'.png'))

def tabulate():
    d=get(HERE/'attribution.json')
    b=get(OLD/'stats.json')['varstudent']
    s=StringIO();w=csv.writer(s,lineterminator='\n')
    w.writerow(['model','case','normal_px_pct','selector_px_pct','fixed_px_pct','fixed_tiles_pct','timing_px_pct','draw_px_pct',
                'empirical_mode_diff_pct','no_neighbor_diff_pct','strong_fixed_blocks_pct','header_label_share_pct','header_coarse_share_pct'])
    def row(name,caption,a,old=False):
        z=a['spread'];q=a['paired'];v=a['variance']
        w.writerow([name,caption,z['natural' if old else 'normal']['pixels'],z['headerOnly' if old else 'selector']['pixels'],
          z['fixed']['pixels'],z['fixed']['latent'],z['timingOnly']['pixels'],z['rollOnly']['pixels'],
          q['fixedMode' if old else 'histogramMode']['pixels'],q['noNeighbor' if old else 'noNeighbors']['pixels'],
          z['fixed']['strongCells'],v['labels']['header'],v['rgb8']['header']])
    for x in b['prompts']:row('varstudent',x['prompt'],x,True)
    row('varstudent','legacy mean',b['average'],True)
    for x in d['cases']:row('varpantry',x['prompt'],x)
    for key,x in d['groups'].items():row('varpantry',key+' mean',x)
    (HERE/'matched.csv').write_bytes(s.getvalue().encode())
if __name__=='__main__':
    tabulate();panel('controls');panel('sensitivity')
