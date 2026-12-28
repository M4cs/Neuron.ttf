"""Draw fixed-condition evidence and write a compact Markdown result per run."""
from measure import *

def disagreement(mask):
    n=mask.sum(0)
    table=np.asarray([[255,255,250],[255,83,36],[22,28,46]],np.uint8)
    return table[(n>0).astype(int)+(n==len(mask)).astype(int)]
def evidence(folder):
    m=get(folder/'run.json')
    mt=get(folder/'metrics.json')
    assert mt['source']==digest((folder/'run.json').read_bytes())
    page=Image.new('RGB',(1636,1680),'#f7f5ee');d=ImageDraw.Draw(page)
    d.text((32,18),'What changes across 16 seeds?',font=font(36,True),fill='#191a1c')
    d.text((1604,30),m['directory'].upper()+'    /    '+('NATIVE + NUMERICAL' if m['nativeFrames'] else 'NUMERICAL'),fill='#41454e',font=font(16,True,True),anchor='ra')
    d.text((32,76),'Orange marks locations that vary across seeds. Navy marks locations present in every seed. Figures in the last three columns come from numerical controls.',font=font(18),fill='#494950')
    for j,s in enumerate(['01   Full render, seed 0','02   Foreground footprint','03   Foreground edges','04   Scenery edges']):
        d.text((32+396*j,121),s,font=font(19,True),fill='#191a1c')
    status='All 80 numerical outputs match native TTF shaping' if m['nativeFrames']==80 else 'Numerical output only'
    lines=['# Matched seed results for '+m['directory'],'',status+'. All five prompts use the same 16 tapes. Each row summarizes 120 unordered pairs of different seeds.','',
      '| Subject | Pixel change | Layout only | Noise only | Foreground IoU | Edge F1 | Similar pairs at 0.90 | Separated subset at 0.90 |',
      '|---|---:|---:|---:|---:|---:|---:|---:|']
    extra=['','## Controls and sensitivity','',
      '| Subject | Foreground rows | World rows | Similar at 0.85 | Similar at 0.90 | Similar at 0.95 | Field vs rendered difference IoU |',
      '|---|---:|---:|---:|---:|---:|---:|']
    bikes=['','## Lower rider and vehicle band','',
      'The band spans output rows 76–127. It includes the lower rider as well as the bike. An independent component mask for the motorcycle is unavailable.','',
      '| Subject | Upper IoU | Lower IoU | Lower edge F1 | Similar pairs at 0.95 | Front axle positions |',
      '|---|---:|---:|---:|---:|---:|']
    for i,key in enumerate(NAMES):
        x,info=loadrun(folder,key)
        row=mt['summary'][key]
        a=x['alpha']>=128
        figs=[x['palette'][x['pixels'][0]],disagreement(a),disagreement(edges(x['actorOnly'],a)),disagreement(edges(x['emptyWorld']))]
        y0=158+i*297
        for j,v in enumerate(figs):
            page.paste(Image.fromarray(v).resize((384,256),Image.Resampling.NEAREST),(32+j*396,y0))
        p=row['pairs']
        near=row['nearDuplicates']
        d.text((32,y0+261),key.capitalize(),font=font(17,True),fill='#191a1c')
        for j,field in enumerate(['actorIoU','actorEdgeF1','worldEdgeF1']):
            text=('Silhouette IoU  ' if j==0 else 'Edge F1  ')+pct(p[field]['mean'])
            d.text((428+j*396,y0+261),text,font=font(16,True,True),fill='#414652')
        cols=[key]+[pct(p[k]['mean']) for k in ('natural','fixedNoise','noiseOnly','actorIoU','actorEdgeF1')]+[str(near['0.90'][k]) for k in ('pairs','maxSeparated')]
        lines.append('| '+' | '.join(cols)+' |')
        cols=[key,str(row['foregroundRows']),str(row['backgroundRows'])]+[str(near[v]['pairs']) for v in ('0.85','0.90','0.95')]+[pct(row['geometry']['overlapWithRenderedChange']['mean'])]
        extra.append('| '+' | '.join(cols)+' |')
        if key in ['robot','rabbit']:
            cols=[key]+[pct(p[v]['mean']) for v in ('upperMaskIoU','lowerMaskIoU','lowerEdgeF1')]+[
                str(row['bikeBand']['nearDuplicates']['0.95']['pairs']),str(row['anchors'].get('frontAxle',{}).get('unique','n/a'))]
            bikes.append('| '+' | '.join(cols)+' |')
    d.text((32,1641),'Foreground edges hold noise and world fixed. Scenery edges hold noise fixed with the actor removed. Each score averages 120 seed pairs.',font=font(18),fill='#494950')
    page.save(folder/'evidence.png')
    lines+=extra+bikes+['','[View the evidence chart](evidence.png) · [Inspect the metric details](metrics.json) · [Methods](../README.md)','']
    (folder/'report.md').write_text('\n'.join(lines),encoding='utf8',newline='\n')
if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('run',nargs='+',type=name)
    for x in arg.parse_args().run:evidence(HERE/x)
