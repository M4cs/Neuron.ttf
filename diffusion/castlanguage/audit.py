"""Guard the exact candidate, then test an unchanged verb on new objects."""
from reader import *

def pin(folder):
    verify()
    for f,h in read(HERE/'start.json').items():assert digest(HERE/f)==h,f
    pinned=read(HERE/'candidate.json')
    for f,h in pinned.items():assert digest(folder/f)==h,f
    write(folder/'frozen.json',pinned)

def contrasts(folder):
    native=Selector(folder)
    reference=Reference(folder)
    old=Sampler(BASE,BASE)
    new=Sampler(folder,folder,source=BASE)
    active=set(new.meta['symbols'])
    pairs={}
    for object_name,verb in [('a piano','playing keys'),('a guitar','playing guitar'),('the violin',None),('',None)]:
        phrase=('a purple fox plays '+object_name).strip()
        text=new.text(phrase,7)
        result=native(phrase,7)
        assert result==reference(phrase)
        if verb:
            assert reference.grammar['subjects'][result[0]]['action']==verb
            goal=old.text(reference.text(result),7)
            for stage,(states,pixels) in enumerate(old.sample(goal)):
                glyphs=shape(new.trace,text,stage)
                assert np.array_equal(glyphs[:-1],new.symbols[states.ravel()])
                new.font.test(text,pixels,stage)
        else:
            assert result is None
            for stage in range(9):
                assert not active.intersection(shape(new.font.hb,text,stage))
        pairs[phrase]=reference.text(result) if result else None
    write(folder/'contrasts.json',pairs)
    print(pairs)

if __name__=='__main__':
    target=(HERE/(sys.argv[1] if len(sys.argv)>1 else 'sense')).resolve()
    assert target!=HERE and target.is_relative_to(HERE)
    pin(target)
    contrasts(target)
