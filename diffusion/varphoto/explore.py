"""Check cue matches with a panel of reproducible text-only font-shaped samples."""
from numerical import *
CUES=[
    'a beach at sunset','a forest at sunset','a mountain at sunset','a waterfall in a forest',
    'a ship at sunset','an airplane at sunset','a train in the mountains','a train in a forest',
    'a bird on a branch','a bird flying','a black cat','a dog sitting','a red panda in a forest',
    'a car on the road','a field of sunflowers','a sunflower at sunset','a pink rose','a wide mountain',
    'a closeup of a butterfly','a white daisy','a blue airplane','a snowy mountain','an orange sunset','a tulip in the mountains',
]
def explore(key):
    m=Iris(key,False)
    for i,panel in enumerate([m.prior['prompts'],CUES]):
        p=4 if i else 6
        name='cues' if i else 'base'
        for j in range(0,len(panel),6):
            board(m,[(k,a) for k in panel[j:j+6] for a in range(p)],name+str(j//6),cols=p,zoom=1 if i==0 else 2)
            print(name,j//6,'matched',len(m.font.times),'p50',np.median(m.font.times),flush=True)
if __name__=='__main__':explore(sys.argv[1])
