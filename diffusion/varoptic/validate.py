"""Integrity checks for the local study. No private artifacts are committed."""
from fit import *
def main():
    assert (HERE/'.gitignore').read_bytes()==b'*\n!.gitignore\n'
    assert (OUT/'TF-FLOWERS-CREDITS.txt').read_bytes()==(CACHE/'LICENSE.txt').read_bytes()
    scores=read(OUT/'metrics.json')
    assert scores['n_cyclists']==4 and scores['n_flowers']==25
    images,rows,train,test=source()
    selected=read(OUT/'sources.json')['flowers']
    assert all(r['index'] in test and r==rows[r['index']] for r in selected)
    assert len({r['owner'] for r in selected})==25
    training_sha=sha('\n'.join(rows[j]['resized'] for j in train).encode())
    palette0=None
    for name,details in scores['native'].items():
        bank=OUT/name
        cfg=read(bank/'codec.json')
        data=read(bank/'Decode.json')
        assert details['hb_exact_pixels']==29*128*192
        assert data['projection']==cfg['projection']==details['projection']==sha((bank/'decoder.u8').read_bytes())
        assert details['ttf_sha256']==sha((bank/'Decode.ttf').read_bytes())
        assert np.load(bank/'cyclists.npy').shape==(4,128,192,3)
        assert [sha(line) for line in (bank/'cyclists.txt').read_bytes().splitlines()]==details['line_hashes'][:4]
        if name=='Fine':
            assert cfg==read(BASIS/'codec.json')
            continue
        assert cfg['train_sha256']==training_sha
        assert cfg['train_count']==len(train) and cfg['n_patches']==N_PATCHES*len(train)
        if palette0 is None: palette0=cfg['palette']
        assert palette0==cfg['palette'] and len(palette0)==255
        n,b=cfg['codes'],cfg['block']
        book=np.fromfile(bank/'decoder.u8',np.uint8).reshape(n,b*b)
        assert book.max()<255 and len(np.unique(book,axis=0))==n
    for browser in ('Chrome','Firefox'):
        s=read(OUT/(browser+'.json'))
        assert s['html_sha256']==sha((OUT/'proof.html').read_bytes()) and not s['javaScriptEnabled']
        assert s['screenshot_sha256']==sha((OUT/(browser+'.png')).read_bytes())
        assert s['mismatch_cells']==s['mismatch_scaled_pixels']==0
        assert s['all_pixels']==4*s['native_cells']==16*128*192*4
        raw=read(OUT/'seams.json')[browser]['measurements']
        final=read(OUT/'composited.json')[browser]['measurements']
        assert raw.keys()==final.keys()
        for z in final:
            assert set(final[z])==set(scores['native'])
            for name,d in final[z].items():
                assert d['max_channel_change']<=2 and d['mae_bilinear']<1.0,(browser,name,z,d)
    files=[p for p in sorted(HERE.rglob('*')) if p.is_file() and p.name!='LOCAL.sha256' and '__pycache__' not in p.parts]
    (OUT/'LOCAL.sha256').write_bytes(''.join(sha(p.read_bytes())+'  '+p.relative_to(HERE).as_posix()+'\n' for p in files).encode())
    print(f'Verified {len(files)} local files, {len(scores["native"])} fonts, Chrome and Firefox.')
if __name__=='__main__': main()

