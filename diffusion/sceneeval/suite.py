"""Matched panel driver. No tensor is taken from reference or planned geometry."""
from panel import *
BASE=LAT/'detail/overland'
NAMES=['balanced','style','teacher','quantized','additive']
def suite(k):
    src=BASE/('panel-'+k)
    checks=read(src/'checks.json')
    assert checks['high']==sha(src/'192/scenes.u8') and checks['small']==sha(src/'96/scenes.u8')
    assert checks['selection']==sha(src/'192/rows.jsonl')==sha(src/'96/rows.jsonl')
    if k!='style':assert checks['selection']==read(BASE/'panel-balanced/checks.json')['selection']
    return src
if __name__=='__main__':
    for k in sys.argv[1:] or NAMES:
        src=suite(k)
        print(k,flush=True)
        result=evaluate(src/'96',src/'192',k)
        print(k,'done',result['valid'],flush=True)
