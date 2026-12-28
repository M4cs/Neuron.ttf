"""Validate compact evidence and inventory independent source surfaces."""
from actual import *
from collections import Counter
import csv
def run():
    stats=read(ROOT/'summary.json'); vocab=read(release('xl')/'vocab.json')
    pairs=rows(ROOT/'review.jsonl')
    assert len(pairs)==64 and all(q['pre']['seed']==q['post']['seed']==SEEDS[0] for q in pairs)
    assert stats['study']==sha(SUITE)
    count={k:len(vocab[k]) for k in ('objects','scenes','layouts','colors','lights','relations','triples','quads','words','fallback','languages','cameras','cameraSeeds','portraits')}
    count['interactionTargets']=sum(v.startswith('action-') for v in vocab['objects'])
    results={}; inventory={}
    for tier,(title,w,h) in TIER.items():
        root=release(tier);dest=target(tier)
        q=read(root/'vocab.json');assert q==vocab
        model=Release(tier)
        assert model.lookups==(1063,1064,1065)
        files=['Neuron.ttf','Neuron.json','Parser.ttf','Parser.json','vocab.json','noise.txt','spec.json','weights.npz','projection.npz','reverse.u8']
        digestMap=compare_files(root,files)
        proof=read(dest/'capture.json');browser=read(dest/'chrome-0.json');timing=read(dest/'benchmark.json')
        assert browser['ttf']==timing['source']==proof['ttf']==digestMap['Neuron.ttf']
        assert browser['suite']==timing['suite']==proof['suite']==sha(SUITE)
        assert browser['screenshot']==sha(dest/'chrome-0.png') and browser['wrong']==0 and not browser['scripts']
        assert proof['exact'] and proof['labels']==sha(dest/'captures.jsonl') and proof['cells']==640*w*h
        assert proof['seed_order']==SEEDS and proof['shape']==[640,h,w]
        for f in proof['arrays'].values():
            if (dest/f['file']).exists():assert f['sha256']==sha(dest/f['file'])
        cat=dest/'catalog.csv'
        assert sha(cat)==sha(target('xl')/'catalog.csv')
        records=list(csv.DictReader(cat.read_text('utf8').splitlines()))
        assert len(records)==count['objects']+count['scenes'] and all(r['match']=='True' for r in records)
        assert len(set(r['code'] for r in records))==len(records)
        results[tier]=dict(title=title,width=w,height=h,source=digestMap,bytes=(root/'Neuron.ttf').stat().st_size,
           tapeCharacters=len(model.noise),glyphs=model.font.face.glyph_count,tables=table_tags(model.font.face),
           lookups=list(model.lookups),positionCells=proof['cells'],browserCells=browser['total'],browser=browser['version'],
           rssDelta=timing['rssDelta'],loadedDefaultMedianMs=timing['ms']['16']['median'],axis=timing['rawAxis'],
           mediansMs={k:v['median'] for k,v in timing['ms'].items()},catalog=sha(cat))
    inventory=dict(tiers=results,aliases={k:read(ROOT/(k+'-sweep.json'))['counts'] for k in ['words','fallback']},
        coreByPrefix=dict(Counter(row[0][0] for row in vocab['words'].values())),
        counts=count,labels=count['objects']+count['scenes'],allVocabularyEqual=True,study=sha(SUITE),summary=sha(ROOT/'summary.json'),
        nativeCells=sum(v['positionCells'] for v in results.values()),browserCells=sum(v['browserCells'] for v in results.values()))
    save(ROOT/'inventory.json',inventory)
    print(count,inventory['nativeCells'],inventory['browserCells'])
    for tier,r in results.items():print(tier,r['bytes'],r['tables']['GSUB'],r['mediansMs'])
if __name__=='__main__':run()
