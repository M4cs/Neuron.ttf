"""Re-link a one-reader, caption-hidden object naming pass. These are reviewer guesses, never training labels."""
import numpy as np,json
from decode import ROOT,OUT,data,digest
from audit import save
GUESS=["wooden spinning top","wasp","gold star token","rock with crystal","rifle","asteroid","green floppy disk","brown backpack","green drink","red chair","horse","arrow","dark armored mask","armored shoulder","dark sweater","green armored torso","pink dumbbell","gold ring","hourglass","black top hat","arrow","purple potted flowers","duckling","arch doorway","grey cooking pot","dark shield","knife","gold pillar","dark orb","white flower","green-cloaked traveler","orange shoe","gun","blue computer mouse","brown book","sword","black workstation","brown bird","bookshelf","blue potion bottle","thorny stem","white ball","bat wings","green-clad worker","dark armor","pear","heart letter","rolled map","rock","solar panel","winged emblem","green mitten","steak","yellow lock","brown armor","table with red object","dual wielding fighter","brown tooth","barrel","dark curved blade","orange coin","cookie","blue animal","orange knight","stack of rocks","black rod","green suit","yellow car","red potion","watermelon","sprout","bowl of noodles","silver bolt","red dragon","basket","warrior","spotted cat","horned armor","gold staff","crowned skull","blue number 5","paper with seal","black hair","seashell","yellow marker","holiday dessert","wooden door","red flask","white spring","green flask","white mask","wooden cabinet","frying pan","purple pendant","open chest","lute"]
BROAD=[1,2,3,4,6,8,10,11,12,13,14,15,17,18,19,21,22,23,24,26,27,28,29,32,33,35,37,40,41,42,46,47,49,51,54,56,57,59,63,64,69,70,73,74,77,79,80,81,83,87,90,92,95]
RELATED=[0,5,20,30,43,44,45,50,62,65,66,67,68,71,72,75,78,84,93]
def run():
    rr,_=data()
    assert digest((OUT/'sample.jsonl').read_bytes())=='d78aac5dc139bbd7665ae04bb3c8ad02845979a7d83401347bfd26d28b4e96f2'
    rng=np.random.default_rng(4912)
    sample=[]
    for shard in range(16):
        choices=[i for i,r in enumerate(rr) if r['shard']==shard]
        sample.extend(map(int,rng.choice(choices,6,replace=False)))
    assert len(sample)==len(GUESS)==96 and not set(BROAD)&set(RELATED)
    guesses=[dict(position=i,sourceRow=rr[index]['row_id'],guess=GUESS[i],
       rating='broad noun' if i in BROAD else 'related family or shape' if i in RELATED else 'unclear or different')
       for i,index in enumerate(sample)]
    summary=dict(seed=4912,perGroup=6,n=len(sample),reviewer='one model, captions hidden during guesses',
        broad=len(BROAD),related=len(RELATED),other=len(sample)-len(BROAD)-len(RELATED),rows=guesses)
    save(ROOT/'review.json',summary)
    print(summary['broad'],summary['related'],summary['other'])
if __name__=='__main__':run()
