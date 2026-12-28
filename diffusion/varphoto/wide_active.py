"""Offline fitting inputs for the compositional Animals experiment."""
GROUND='fox dog wolf tiger rabbit elephant cat horse lion toad frog zebra penguin goat giraffe deer sheep squirrel raccoon leopard cow bear lizard panda monkey turtle snail owl pelican duck eagle bird butterfly bee dragonfly'.split()
ACTION='baby running jumping sitting standing flying walking sleeping pair'.split()
# Only use complete land poses or clear flight silhouettes. The fitted
# curriculum retains intact water/swimming scenes without a backdrop split.
FLIERS='bird eagle pelican owl duck butterfly bee dragonfly'.split()
def jobs():
    from wide_animals import pair
    chosen=[]
    for t in ['flying','standing','walking','sitting','baby','running','jumping','sleeping','pair']:
        for k in GROUND:
            if k in FLIERS and t not in ('standing','flying'):continue
            for j in range(16):
                tags=pair(k,j)[0]['tags']
                if t in tags and not set(tags)&{'closeup','underwater','swimming','water'}:
                    if (k,j) not in chosen:chosen.append((k,j))
                    break
    return chosen
if __name__=='__main__':
    from wide_cut import *
    cli=argparse.ArgumentParser()
    cli.add_argument('--cap',type=int,default=32)
    cli.add_argument('--threads',type=int,default=3)
    cli.add_argument('--check',action='store_true')
    cli.add_argument('--players',action='store_true')
    a=cli.parse_args()
    items=[]
    for k,j in [(k,0)for k in GROUND if k not in FLIERS]+jobs():
        key=f'{k}-{j:02d}'
        if (STORE.parent/'reference/r1'/(key+'.npy')).exists() and not (STORE/'r1'/(key+'.npz')).exists() and key not in items:items.append(key)
    if a.players:
        from wide_players import LABELS
        for label in LABELS:
            key=label+'-00'
            if (STORE.parent/'reference/r1'/(key+'.json')).exists() and not (STORE/'r1'/(key+'.npz')).exists():items.append(key)
    print('Unprocessed',len(items),items[:5],flush=True)
    if items and not a.check:study(*session(a.threads),items[:a.cap])
