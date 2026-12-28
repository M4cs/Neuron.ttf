"""Matched visual evidence, all frames from the TTF. Numeric equality on every image."""
from varcheck import *
CASE='a pelican riding a bicycle in a rainbow valley'
GRID=[(CASE,0),('a parrot surfing on a beach at sunset',2),('a red panda on a skateboard in tokyo',1),
      ('a cow jumping over the moon',0),('a spaceship approaching a planet',4),('a fox snowboarding',1),
      ('a corgi dancing in an autumn village',2),('a bear sleeping in a workshop',0),('a raccoon running in a desert',5),
      ('a rabbit cycling in a forest',4),('a yellow submarine under the sea',13),('a purple whale beside a rocket in space',2)]
def produce(name):
    model=Sampler(OUT/name,OUT/name,trace=False)
    d=ROOT.parent/'vareval'/name;d.mkdir(parents=True,exist_ok=True)
    proofgrid(d,model,GRID,'transfer')
    proofgrid(d,model,[(CASE,i) for i in (0,1,2,3,7,12,15,19,20,21,24,26)],'pelicans')
    print('Paired native frames in',d,flush=True)
if __name__=='__main__':produce(sys.argv[1])
