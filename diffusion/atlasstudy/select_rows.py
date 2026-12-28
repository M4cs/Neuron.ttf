"""Narrow positive allowlist after visual review. No label-only fallback and no public exports."""
import itertools,json,numpy as np
from decode import ROOT,OUT,data,digest
from audit import save
# Sample offsets into exact rows pinned below. Only the generic subject is retained.
ALLOW={
 'robot':[11007,11992,14509,19830],
 'fox':[586,2948,14917,16856,18314],
 'owl':[10935,18375,27165],
 'cat':[4808,11810,18746,25119,27309,30534],
 'rabbit':[2197,4468,5724,26071,29790],
 'cow':[509,1830,2220,2838,2976,6269,7248,9811,17471,21392,22811,30835],
 'frog':[8724,9610,11038,12221,23180,23638,27228,29541],
 'horse':[831,4772,5301,11820,14601,21948,22851,28464,31287],
 'sparrow':[302,883,9621,11588,12245,13326,18481,18832,22124,22551,25710],
 'lantern':[806,936,1560,3297,5056,13476,17392,17897,20545],
 'car':[962,3126,3841,8098,13931,24186,31289],
 'book':[4531,7641,21164,22609,30598],
 'potion bottle':[9256,16622,28569,31499],
 'vase':[3150,6712,11320,14096,15042,31140],
 'apple':[976,1844,16740,24480,31433],
 'shield':[5367,14715,31143]}
def run():
    assert digest((OUT/'sample.u8').read_bytes())=='172acd077c18390df6a22dee65ea26703958c2ae85353ed259fddceba63e68c6'
    assert digest((OUT/'sample.jsonl').read_bytes())=='d78aac5dc139bbd7665ae04bb3c8ad02845979a7d83401347bfd26d28b4e96f2'
    rr,x=data()
    candidates=[];ids=[];hold=[];usage={}
    for name,ix in ALLOW.items():
        assert len(ix)>=3 and all(rr[i]['subject']==name for i in ix)
        for i,j in itertools.combinations(ix,2):
            u,v=x[i,:,:,3]>0,x[j,:,:,3]>0
            overlap=max((u&w).sum()/(u|w).sum() for w in [v,v[:,::-1]])
            assert overlap<.95,(i,j,float(overlap))
        test=[i for i in ix if rr[i]['split']=='validation'] or [ix[-1]]
        usage[name]=dict(train=len(ix)-len(test),test=len(test))
        for i in ix:
            split='test' if i in test else 'train'
            assert split=='test' or rr[i]['split']=='train'
            ids.append(i)
            if split=='test':hold.append(i)
            candidates.append(dict(index=len(candidates),subject=name,split=split,source_split=rr[i]['split'],
                        row_id=rr[i]['row_id'],rgba=rr[i]['rgba']))
    assert not {771,25098,16202,25700}&set(ids)
    assert len(ids)==len(set(ids))
    dest=OUT/'screened.u8'
    x[ids].tofile(dest)
    rows=OUT/'screened.jsonl'
    rows.write_bytes((''.join(json.dumps(r,sort_keys=True)+'\n' for r in candidates)).encode())
    pin=dict(indices=ids,localTest=hold,bySubject=usage,subjects=len(ALLOW),train=len(ids)-len(hold),test=len(hold),
      pixelDigest=digest(dest.read_bytes()),rowDigest=digest(rows.read_bytes()),shape=[len(ids),16,16,4],
      manifest=digest((ROOT/'sample-manifest.json').read_bytes()),source_ids=[r['row_id'] for r in candidates],
      restrictions='Visually screened generic nouns for local research only. Attribution and output rights unresolved. No redistribution.')
    save(ROOT/'selected.json',pin)
    print(pin['shape'],pin['train'],pin['test'],pin['pixelDigest'],pin['rowDigest'])
if __name__=='__main__':run()
