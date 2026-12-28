from varcross import *
def animalgrid(name):
    d=OUT/name; m=Sampler(d,d,trace=False); q=ROOT.parent/'vareval'/name
    q.mkdir(exist_ok=True)
    proofgrid(q,m,[(CASE,0),('a tiger on a bicycle in the city',0),('an elephant riding a motorcycle in the desert',1),('a zebra riding a bicycle in a rainbow valley',0),('a dog driving a car in the forest',1),('a giraffe surfing',0),('a cow running in a meadow',0),('a mouse sleeping in a workshop',0),('a pig dancing',0),('a fox running in a meadow',1),('a rabbit surfing',2),('a cat skateboarding by the beach',1)],'animals')
if __name__=='__main__':animalgrid(sys.argv[1])
