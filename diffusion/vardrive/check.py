"""Run from the parent directory with python -m vardrive.check."""
from . import *
assert len(TRAIN_PAIRS)==12 and len(HELD_PAIRS)==4
assert len(TRAIN_POSES)==200 and len(HELD_POSES)==16
assert len({tuple(sample_controls(i).values()) for i in range(216)})==216
for i,(t,c) in enumerate(TRAIN_PAIRS+HELD_PAIRS):
    row={'paint':i//4,'color':COLORS[i%len(COLORS)],'light':LIGHTS[i%len(LIGHTS)]}
    a,b,k=render(row,200+i,t,c)
    assert (a.shape==b.shape==(128,192) and a.dtype==b.dtype==np.uint8)
    assert a.max()==16 and np.array_equal(a==16,b==0)
    assert geometry(row,200+i,t,c)==k
    rev,mask,revk=render({**row,'facing':'right'},200+i,t,c)
    assert np.array_equal(rev[:,::-1],a) and np.array_equal(mask[:,::-1],b)
    assert all(revk[name]==[95-x,y] for name,(x,y) in k.items())
    for world,seed in [('mountains',200+i),('city',0)]:
        try: render_train({**row,'setting':world},seed,t,c)
        except ValueError: pass
        else: raise AssertionError('Exposure leak')
    if i<12:render_train({**row,'setting':'mountains'},i,t,c)
    else:
        try:render_train(row,i,t,c)
        except ValueError:pass
        else:raise AssertionError('Withheld pairing reached training')
close()
print('16 controls, opposite-facing views and training exclusions verified')
