from data import *
import sys
sys.path.insert(0,str(LAT))
from grammar import Parse

def freeze():
    grammar=read(LAT/'cast/grammar.json')
    cases=read(LAT/'cast/cases.json')[:12]
    parse=Parse(grammar)
    assert grammar['actions']==PLAN['actions']
    assert [x['heldAction'] for x in cases]==[True]*6+[False]*6
    assert all({c['action'] for c in cases[i:i+6]}==set(grammar['actions']) for i in [0,6])
    for i,c in enumerate(cases):
        assert (PLAN['held'][c['actor']]==c['action'])==c['heldAction']
        c['id']=i
        c['action_id']=grammar['actions'].index(c['action'])
        assert parse(c['prompt'])==(c['subject'],c['world'])
        assert c['world']//16==c['action_id']
        c['pose']=PLAN['poses'][c['action']]
    obj=dict(cases=cases,actions=grammar['actions'],seed_range=[0,31],scales=[1,2],
               held_prompt_ids=list(range(6)),probe_seeds=[3191,4109,9521],
               model_grammar_sha256=digest(LAT/'cast/grammar.json'),
               cast_selection=read(SOURCE/'freeze.json')['selection'],
               native=read(SOURCE/'out/manifest.json')['hashes'],high=read(SOURCE/'out2x/manifest.json')['hashes'])
    target=ROOT/'protocol.json'
    if target.exists():assert read(target)==obj
    else:store(target,obj)
    print('Frozen',len(cases),'prompts, canonical action IDs',grammar['actions'])
if __name__=='__main__':freeze()
