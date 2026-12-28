from detail import *
from types import SimpleNamespace
from validate import forms
from grammar import Parse
d=ROOT/'cast'
c=get(d/'grammar.json')
m=SimpleNamespace(meta=dict(composition=c,prompts=[x['prompt'] for x in get(d/'cases.json')],aliases={}),
        alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ234567',parse=Parse(c))
print(forms(d,m))
