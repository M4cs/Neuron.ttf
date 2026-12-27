"""Verify final frames, timesteps, placements and intermediate activations.

For natural-language tests the compact parser is exercised independently.
Hand-written semantic expectations pin down the most important prompts.
"""
import sys,json,hashlib,statistics
import numpy as np
from verify import *
from parse import Parser
def check(phrase,expected=None,steps=False,noise=tape):
    h,u,c,o,d,b,e,a,g,q,k,s,layout,frame=parser.parse(phrase)
    vals=[o,b,a,q]
    colors=[None if not i else voc['colors'][i-1] for i in (c,d,e,g)]
    scene=m['scenes'][s]
    if k>=len(m['scenes']):colors.append(voc['lights'][k-len(m['scenes'])])
    named=[m['subjects'][v] for v in vals if v]
    name=voc['layouts'][layout]['name']
    if expected is not None:
        assert (named,scene,name)==expected,(phrase,named,scene,name,expected)
    z=compare(phrase,vals,s,colors,h*100+u,noise,allsteps=steps,layout=layout,framing=frame-1 if frame else None)
    print(phrase,'=>',', '.join(named),scene,name,hashlib.sha256(z.astype('uint8').tobytes()).hexdigest()[:12],flush=True)
def run(level):
    cases=[
        ('a blue toad driving a car',(['toad','convertible'],'highway','driving')),
        ('a blue toad wearing a gold crown driving a red car',(['toad','crown','convertible'],'highway','driving with headwear')),
        ('a dog on a skateboard',(['dog','action-skateboard'],'street','skating')),
        ('a red panda riding a dragon',(['red-panda','action-dragon'],'sky','sitting')),
        ('a rabbit riding a broom at night',(['rabbit','action-broom'],'sky','sitting')),
        ('two robots wearing crowns in a palace',(['robot','robot','crown'],'palace','two hats')),
        ('a robot wearing sunglasses playing a guitar on a stage',(['robot','sunglasses','action-guitar'],'stage','playing music with eyewear')),
        ('a pink cat driving a blue car in the desert at night 0195',(['cat','convertible'],'desert','driving')),
        ('a golden retriever wearing a crown in the palace',(['golden-retriever','crown'],'palace','wearing')),
        ('three pink bunnies',(['rabbit']*3,'paper','three across')),
        ('a blue astronaut flying a spaceship',(['astronaut','open-spaceship'],'space','piloting')),
        ('a drawing of a cute cat',(['cat'],'paper','solo')),
        ('a fox and a blue robot in the forest',(['fox','robot'],'forest','beside')),
        ('A CAR ON THE ROAD AT SUNSET',(['automobile'],'road','solo')),
        ('a castle at twilight',([],'castle','solo')),
        ('a fox on a horse in the enchanted forest',(['fox','action-horse'],'enchantedforest','sitting')),
        ('a cat in blue',(['cat'],'paper','solo')),
        ('sunset',([],'mountains','solo')),
        ('hello',(['waving-hand'],'paper','solo')),
        ('a blue toad in a bathtub',(['toad','action-bathtub'],'bathroom','peek')),
        ('langfr un crapaud bleu qui conduit une voiture rouge',(['toad','convertible'],'highway','driving')),
        ('langes un sapo azul conduciendo un coche rojo',(['toad','convertible'],'highway','driving')),
        ('a blue toadd driving a car',(['toad','convertible'],'highway','driving'))]
    for ix,args in enumerate(cases):
        check(*args,steps=level=='all' or level=='standard' and ix in [0,1,2,6,7,9,13,14])
    for x in ['a dog wearing a red hat riding a skateboard in a rainy town 0000','a rocket and an astronaut in space',
           'a yellow owl at sunset 9999','a pitch black raven above a sunset','three blue turtles 6908',
           'a red cat playing a green guitar 0123','a pizza in the kitchen','a fish under a bridge 1337',
           'an elephant in front of a tree','a lion behind a cactus','a toad left of a dog','a pig on a surfboard',
           'a penguin in a hot air balloon','a fox in an arcade','a panda in a haunted forest','a pilot at the airport',
           'an astronaut in space 4412','a robot?!','a-skull-2189','hello world','a wolf chasing a sheep','pink',
           'a crocodile beside a huge elephant','a blue robot and a fox at sunset 9966','rain','theater','a purple owl in a circuit world',
           'upside down penguin on a skateboard 5534','a blue toad driving a car close up',
           'a fox wearing a crown on the left','mirrored gold car','tilted astronaut in orbit',
           'wide shot blue toad driving a car 5432','fixed shot blue toad driving a car 9853']:
        check(x,steps=level=='all')
    for q in ([*m['alphabet'],tape[::-1]] if level!='quick' else [tape[::-1]]):
        check('a cat 2189',noise=q*len(tape) if len(q)==1 else q)
    if level=='all':
        for camera in voc['cameras']:
            if not camera['phrases']:continue
            check(camera['phrases'][0]+' a blue toad driving a car 9853')
        # One real TTF render of every label, using explicit reserved
        # object/scene names as a backstop for ambiguous English names.
        picks={}
        for term,(word,rank) in sorted(voc['words'].items(),key=lambda e:(e[1][1],len(e[0]),e[0])):
            picks.setdefault(word,term)
        for kind,names in [('o',voc['objects']),('s',voc['scenes'])]:
            for j,label in enumerate(names):
                literal=picks[kind+str(j)]
                nums=parser.parse(literal)
                assert nums[3 if kind=='o' else 11]==j+1,(kind,label,literal,nums)
                check(literal+' %04d'%((213+721*j)%10000))
    print('PASS',len(speeds),'renders',len(speeds)*N,'sites. Median',round(statistics.median(speeds),2),'ms. HarfBuzz',hb.version_string(),flush=True)
if __name__=='__main__':
    parser=Parser(root)
    run(sys.argv[1] if len(sys.argv)>1 else 'standard')
