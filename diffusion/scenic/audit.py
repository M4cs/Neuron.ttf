"""Audit the extra scene dictionaries and optional 120-seed diagnostics."""
from pathlib import Path
import argparse
import json
import re
from fields import Field, extra, settings

def inspect(base=None):
    anchors=set()
    colors=set()
    assert len(extra)==len(set(extra))==48
    for name, spec in settings.items():
        assert name.isalpha() and name.islower() and callable(getattr(Field,name))
        assert spec['sky'] in ('default','stars','flat','none')
        assert spec['aliases'][0]==name
        ink=spec['palette'].split()
        assert len(ink)==8 and all(re.fullmatch('[0-9a-f]{6}',word) for word in ink)
        colors.update(ink)
        for word in spec['aliases']:
            assert re.fullmatch('[a-z]+[a-z0-9]*( [a-z0-9]+)*',word),word
            assert word not in anchors,word
            anchors.add(word)
    print(len(extra),'new IDs,',len(anchors),'distinct terms,',len(colors),'distinct RGB entries')
    if base is None:
        return
    data=json.loads(base.read_bytes())
    words=data['words']
    old=set(words)&anchors
    removed=[(term,words[term][0]) for term in old if not words[term][0].startswith('s')]
    assert not removed,removed
    surviving={int(tag[1:]) for term,(tag,rank) in words.items() if term not in anchors and tag.startswith('s')}
    assert surviving==set(range(len(data['scenes'])))
    print(len(old),'legacy scene aliases refined. All previous settings remain addressable.')

def reports():
    folder=Path(__file__).with_name('check')
    for w in (72,96):
        stats=json.loads((folder/f'all-{w}.json').read_bytes())
        assert list(stats)==extra
        for name,item in stats.items():
            assert item['seeds']==item['distinct']==120,(name,w)
            assert item['alignment']>=.8 and item['unstable']<.05 and item['contrast']>30,(name,w)
            assert sum(item['ink_areas'])==w*(w*2//3)
        print(w,'wide,',len(stats)*120,'samples, mean label agreement',
              f"{100*sum(row['alignment'] for row in stats.values())/len(stats):.1f}%")
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--base',type=Path)
    parser.add_argument('--reports',action='store_true')
    args=parser.parse_args()
    inspect(args.base)
    if args.reports:reports()
