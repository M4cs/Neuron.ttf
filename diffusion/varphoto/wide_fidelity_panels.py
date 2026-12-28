"""Compact native comparison sheets for the nested training study."""
from wide_fidelity_count import *

def render(root,tag):
    src=STUDY/root
    dst=src/tag
    assert root.isalnum() and tag.isalnum() and not dst.exists()
    proof=read(src/'verified.json')
    data=read(src/'estimated.json')
    assert proof['records']==sha(src/'estimated.json')
    rows=data['rows'];slabs=[]
    for row in proof['fonts']:
        n=row['n']
        location=STUDY/'coherent' if n==8 else src/f'n{n}'
        assert row['digest']==sha(location/'Latent.ttf')
        m=Iris(location,False)
        trial=[]
        for case in rows:
            # These bitmaps were verified against actual shaping at compilation.
            # Recreate them deterministically and require exact recorded hashes.
            line=m.text(case['prompt'],case['seed'])
            _,idx=list(m.sample(line))[-1]
            image=m.palette[idx]
            assert sha(line.encode())==case['tape']
            assert sha(image)==case['trials'][str(n)]['pixels']
            trial.append(image)
        slabs.append(trial)
        del m
    dst.mkdir()
    for k in NOTICES:shutil.copyfile(src/k,dst/k)
    order=sorted(range(len(rows)),key=lambda i:rows[i]['drift'])
    sheets={'overview':[order[j]for j in [0,9,16,23,31,39,44,47]]}
    for j in range(0,len(rows),8):sheets[f'panel-{1+j//8:02d}']=list(range(j,j+8))
    for key,seq in sheets.items():
        sx,sy,dx,dy=148,118,198,137
        im=Image.new('RGB',(sx+len(ALL)*dx+8,sy+len(seq)*dy+61),'#101920')
        draw=ImageDraw.Draw(im)
        def text(x,y,s,size=14,color='#f8f8ef',bold=False):
            draw.text((x,y),s,fill=color,font=typography(size,bold))
        mint='#8de5c1';fog='#aebec6'
        text(16,10,'Harbor   /   How many examples does one design need?',27,bold=True)
        text(17,51,'Same prompt and noise across each row. Each column shows a separately fitted font. Smaller error is better.',17,mint)
        text(16,85,'Training draws',16,fog,True)
        for j,n in enumerate(ALL):
            info=data['overview'][str(n)]
            label=f"{n}   /   {'reference only' if n==8 else format(info['heldRGB'],'.2f')+' error'}"
            text(sx+j*dx,85,label,16,mint if n==4 else '#f8f8ef',True)
        for i,idx in enumerate(seq):
            r=rows[idx]
            y=sy+i*dy
            text(16,y+37,r['name'].capitalize(),16,bold=True)
            text(16,y+64,f"seed {r['seed']}",13,mint)
            for j,trial in enumerate(slabs):
                im.paste(Image.fromarray(trial[idx]),(sx+j*dx,y))
        text(17,im.height-57,'Error is average RGB RMSE against two reserved draws on 48 designs. The eight-draw reference used both reserved draws.',15,fog)
        note='Selected across the range of training variation.' if key=='overview' else 'Complete panel in original noun order.'
        text(17,im.height-29,'192 × 128   /   All 288 outputs matched native shaping.   '+note+'   Private trial. Credits in this folder.',14,fog)
        im.save(dst/f'{key}.png')
    write(dst/'rows.json',dict(source=proof['records'],indices=sheets,
        prompts=[dict(prompt=r['prompt'],seed=r['seed'],tape=r['tape'])for r in rows]))
if __name__=='__main__':
    with threadpool_limits(limits=1):render(*sys.argv[1:])
