"""Checkpoint-to-font harness. Training only. No class ID is sent to the font."""
import argparse
import distill,studio,varvista
from encode import read,put,PH,MIX,PROFILE
FAMILIES={
'daisy':'daisy daisies',
'dandelion':'dandelion dandelions puffball',
'roses':'rose roses',
'sunflowers':'sunflower sunflowers',
'tulips':'tulip tulips',
'panda':'panda pandas',
'cat':'cat cats kitten kittens kitty feline',
'dog':'dog dogs puppy puppies pup canine',
'bird':'bird birds songbird waterbird',
'butterfly':'butterfly butterflies',
'train':'train trains railway railroad locomotive locomotives',
'car':'car cars automobile automobiles auto',
'airplane':'airplane airplanes plane planes aircraft aeroplane aeroplanes jet airliner',
'ship':'ship ships boat boats sailboat sailboats',
'waterfall':'waterfall waterfalls falls cascade cascades',
'mountain':'mountain mountains peak peaks ridge range',
'forest':'forest forests woodland woods trees',
'beach':'beach beaches shore coast coastline seashore',
'sunset':'sunset sunsets sunrise sunrises',
}
NAMES={k:'red panda' if k=='panda' else v.split()[0] for k,v in FAMILIES.items()}
WORDS={w:i for i,v in enumerate(FAMILIES.values()) for w in v.split()}
def configure():
    assert PROFILE
    assert tuple(NAMES)==varvista.FLOWER_LABELS+tuple(read(MIX/'index.json')['classes'])
    distill.teacher=varvista
    distill.NAMES=studio.NAMES=NAMES
    studio.WORDS=WORDS
    studio.STYLE_WORDS={k:v for k,v in studio.STYLE_WORDS.items() if k not in WORDS}
def train(source,target,k=2,edition='Vista',pack=3,sr=True):
    configure()
    studio.fit_studio(source,target,k=k,sr=sr,edition=edition,density=pack)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('source');ap.add_argument('target')
    ap.add_argument('--checkpoint');ap.add_argument('--n',type=int,default=4);ap.add_argument('--copies',type=int,default=16)
    ap.add_argument('--steps',type=int,default=24);ap.add_argument('--cfg',type=float,default=2.6);ap.add_argument('--rho',type=float,default=.985)
    ap.add_argument('--k',type=int,default=2);ap.add_argument('--edition',default='Vista');ap.add_argument('--pack',type=int,default=3)
    ap.add_argument('--basic',action='store_true')
    a=ap.parse_args()
    configure()
    if a.checkpoint:distill.query(a.source,a.checkpoint,n=a.n,copies=a.copies,steps=a.steps,cfg=a.cfg,rho=a.rho)
    train(a.source,a.target,a.k,a.edition,a.pack,not a.basic)
