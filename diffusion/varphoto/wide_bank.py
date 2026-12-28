"""Validate and pack independently seeded, related training neighborhoods. Offline only."""
from wide_inspect import *
from wide_blind import TEST
from wide_distill import design, ID, REV
def run(a):
    dst=WIDE/verify_name(a.out)
    src=WIDE/'reference'/verify_name(a.src)
    classes=g.read(WIDE/'data-1/index.json')['classes'][19:]
    keys=TEST if a.group=='panel' else TEST+[k for k in classes if k not in TEST]
    if a.group=='full':keys=g.read(WIDE/'data-1/index.json')['classes']
    if a.group=='general':
        from wide_roster import ANIMALS,SCENES
        keys=list(dict.fromkeys(g.read(WIDE/'data-1/index.json')['classes']+ANIMALS+SCENES))
    if a.group in ('animals','scenes'):
        from wide_roster import family
        keys=family(a.group).LABELS
    assert not dst.exists() and 1<=a.slots<=32
    rows=[];receipts=[];files=[]
    indices=[]
    for i,k in enumerate(keys):
        slots=4 if a.group=='general' and k not in ANIMALS+SCENES else a.slots
        row={'name':k,'slots':slots,'cues':{},'counts':[]}
        for j in range(slots):
            indices.append((i,j))
            fn=src/f'{k}-{j:02d}'
            r=g.read(fn.with_suffix('.json'))
            p=r['plan']
            n_draw=len(p['jobs'])//2
            assert n_draw in (4,8)
            row['counts'].append(n_draw)
            plan,jobs=design(k,j,p['rho'],n_draw)
            assert (p['teacher'],p['revision'],p['cls'],p['slot'])==(ID,REV,k,j)
            assert p['conditioning']==plan and p['jobs']==[list(z[1:]) for z in jobs]
            assert plan[0]['tags']==plan[1]['tags']
            for cue in plan[0]['tags']:row['cues'].setdefault(cue,[0]*slots)[j]=1
            img=fn.with_suffix('.npy')
            assert r['file']==g.sha(img.read_bytes())
            receipts.append(r);files.append(img)
        rows.append(row)
    assert len(set(r['file']for r in receipts))==len(files)
    dst.mkdir()
    notices('data-1',dst)
    with (dst/'COMMONS-CREDITS.txt').open('ab') as f:
        f.write(b'\n\n--- Separate source for synthetic training neighborhoods ---\n')
        for name in ('TEACHER-NOTICE.txt','TEACHER-LICENSE.md'):
            shutil.copyfile(src/name,dst/name)
            f.write((src/name).read_bytes()+b'\n')
    pix=np.lib.format.open_memmap(dst/'samples.npy',mode='w+',dtype=np.uint8,shape=(len(rows),a.slots,2,8,128,192,3))
    for n,img in enumerate(files):
        a0=np.load(img,allow_pickle=False)
        r,j=indices[n]
        count=rows[r]['counts'][j]
        assert a0.dtype==np.uint8 and a0.shape==(2,count,128,192,3)
        pix[r,j,:,:count]=a0
        if count!=8:pix[r,j,:,count:]=0
    pix.flush();del pix
    g.put(dst/'classes.json',rows)
    n_sample=sum(len(entry['plan']['jobs'])for entry in receipts)
    g.put(dst/'receipts.json',dict(folders=[a.src],group=a.group,count=n_sample,independent=len(files)*2,checks=receipts))
    print(len(rows),'labels;',len(files)*2,'independent anchors;',n_sample,'responses',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('src')
    p.add_argument('out')
    p.add_argument('slots',type=int)
    p.add_argument('--group',choices=['panel','all','full','animals','scenes','general'],default='all')
    run(p.parse_args())
