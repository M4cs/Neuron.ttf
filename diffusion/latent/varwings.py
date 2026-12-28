"""Combine independently learned bird portraits, motion and valley layouts."""
from varweave import *
def birds():
    t=Teacher('aviary')
    q=defaultdict(list)
    for a,b in t.d['structures']:q[a].append(dict(noun=a,design=b,variant=0,tone=0))
    assert len(q)==12 and all(len(v)==3 for v in q.values())
    return q
if __name__=='__main__':run('varwings',True,birds())
