"""Replay every selected sheet cell in the actual OpenType font and preserve source credits."""
from origin import *
def prepare(p):
    path=p.target
    grid=rows(path/'grid.jsonl');natural=rows(path/'natural.jsonl')
    neighbors=rows(path/'neighbors.jsonl')
    train=rows(path/'train-sources.jsonl');teachers=rows(path/'teacher-sources.jsonl')
    source=read(HOME/'flowers'/'rows.json')
    g=np.load(path/'grid.npy',mmap_mode='r').reshape(-1,128,192,3)
    n=np.load(path/'natural.npy',mmap_mode='r')
    sel={k:[]for k in ['regular','nearest-photo','nearest-teacher','structure']}
    for cl in range(len(p.classes)):
        a=[r for r in neighbors if r['classId']==cl and r['set']in ['natural','factorial']]
        # Fixed seed plus closest absolute RGB and highest structural similarity cases per class.
        sel['regular'].append(next(r for r in a if r['set']=='natural' and natural[r['slot']]['seed']==0))
        sel['nearest-photo'].append(min(a,key=lambda r:r['photo']['rmse']))
        sel['nearest-teacher'].append(min(a,key=lambda r:r['teacher']['rmse']))
        sel['structure'].append(max(a,key=lambda r:r['photo']['ncc']))
    credits=[]
    proof={}
    for sheet,cells in sel.items():
        for record in cells:
            query=record['query']
            if query not in proof:
                slot=record['slot']
                if record['set']=='factorial':
                    meta=grid[slot];rgb=g[slot]
                    text=p.compose(record['classId'],record['group'],meta['region'],meta['tape'])
                    leg='Mode %02d / R%d / T%d'%(record['group'],meta['regionIndex'],meta['tapeIndex'])
                else:
                    meta=natural[slot];rgb=n[slot]
                    text=p.model.text(meta['prompt'],meta['seed'])
                    leg='Seed %d / Mode %02d'%(meta['seed'],record['group'])
                assert sha(text.encode())==meta['sha']
                native=p.model.font.shape(text,p.model.steps)
                assert sha(native)==meta['pixelHash']==record['pixelHash']
                assert np.array_equal(p.model.palette[native],rgb)
                proof[query]=dict(query=query,settings=leg,head=meta['prefix'],textSHA=meta['sha'],rgbSHA=sha(rgb))
            for j in ['slot','nccSlot']:
                t=train[record['photo'][j]]
                assert t==source[t['index']] and t['split']=='train'
                credits.append(dict(sheet=sheet,category=record['category'],view='RGB' if j=='slot' else 'structure',
                                    mirrored=j=='nccSlot' and record['photo']['mirror'],**{k:t[k]for k in ['credit','key','owner','index','license','resized']}))
    save(path/'sheets.json',dict(sets={k:[dict(r,verified=proof[r['query']])for r in v] for k,v in sel.items()},native=len(proof),credits=credits))
    note=['Studio visual retrieval review. TF Flowers training images. CC BY 2.0.',
          'Transform: RGB conversion, 192x128 centered source crop. Horizontal mirrors indicated per row. The model output and teacher response are derived results.',
          'Full original archive attribution is preserved in LICENSE.txt.','']
    for r in credits:note.append(f"{r['sheet']} / {r['category']} / {r['view']}"+(' / mirrored' if r['mirrored']else '')+'    '+r['credit'])
    (path/'SHEET-CREDITS.txt').write_bytes(('\n'.join(note)+'\n').encode())
    print(len(proof),'distinct images on',len(sel),'sheets matched native output')
if __name__=='__main__':prepare(Probe(options(__doc__).parse_args()))
