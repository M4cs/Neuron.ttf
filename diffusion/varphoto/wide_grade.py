"""Record pre-reveal image-only guesses. Not a human study, nor a held-out generation test."""
from wide_inspect import *
def summarize(root,labels,write):
    records=g.read(WIDE/root/'key.json')
    guesses=[x.strip().lower() for x in labels.split(',')]
    assert len(records)==len(guesses)
    for j,(row,guess)in enumerate(zip(records,guesses),1):
        assert row['index']==j
        row.update(guess=guess,exact=guess==row['name'])
    totals={}
    for run in dict.fromkeys(str(row['arm'])for row in records):
        matched=[r for r in records if str(r['arm'])==run]
        totals[run]=dict(exact=sum(r['exact']for r in matched),samples=len(matched),unknown=sum(r['guess']=='unknown'for r in matched))
    s=dict(totals=totals,items=records,method='One AI reviewer per randomized board set, no context or word list. Exact string matches. Unseen seeds for supported training labels. No human participants.')
    if write:g.put(WIDE/root/'review.json',s)
    print(root,totals)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--save',action='store_true')
    a=p.parse_args()
    summarize('blind-early','unknown, forest, unknown, unknown, badger, unknown, unknown, unknown, ocean, tomato, unknown, frog, volcano, motorcycle, unknown, unknown, windmill, unknown, bus, unknown, volcano, motorcycle, unknown, lake, unknown, leaf, bark, unknown, tiger, leaf, lake, unknown, unknown, bus, ocean, unknown, sky, castle, unknown, unknown, unknown, tomato, unknown, badger, unknown, windmill, frog, unknown',a.save)
    summarize('blind-native-v1','tiger, house, dragonfly, windmill, moon, frog, rainbow, bus, pizza, snail, lake, mushroom, apple, zebra, church, lizard, rabbit, elephant, motorcycle, fox, lighthouse, castle, bicycle, giraffe',a.save)
