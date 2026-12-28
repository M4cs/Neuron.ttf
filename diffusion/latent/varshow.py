"""Triplet contrasts. Only the raw prompt and noise are shaped. No source art."""
from varcross import *
FIRST='a wizard eating a blackberry'
FOODS=['a blackberry','an apple','a pizza','a banana','a strawberry','a carrot','a watermelon','a taco','noodles']
BERRY=[(f'a wizard eating {z}',107) for z in FOODS]
ACTIONS=['eating','holding','drinking','carrying','throwing','catching','reading','lifting']
REAL=[(FIRST,107),('a wizard eating an apple',107),('a wizard eating a banana',107),('a red panda eating a blackberry',107),('a toad eating a blackberry',107),('a pelican eating a blackberry',107),('a rabbit holding a blackberry',107),('a rabbit throwing a blackberry',107),('a rabbit catching a blackberry',107),('a robot drinking coffee',107),('a cat lifting a guitar',107),('a fox reading a book',107)]
MORE=[('a blue wizard eating a blackberry in a forest',0),('a wizard eating a blue blackberry in a forest',0),('a blue wizard eating a green apple in a forest',0),('a rabbit eating a carrot',0),('a dog carrying a bone',2),('a cat holding an umbrella',6),('a pelican lifting a violin in a rainbow valley',1),('a bear catching a baseball by the beach',4),('a toad drinking a potion in a workshop',0),('a fox carrying a sunflower through a meadow',0),('a red panda eating noodles',0),('a tiger riding a bicycle in tokyo',0)]
def run(name,short=False):
    m=Sampler(OUT/name,OUT/name,trace=False)
    out=ROOT.parent/'vareval'/name;out.mkdir(exist_ok=True,parents=True)
    for title,panel in [('meaning',REAL),('foods',BERRY),('bound',MORE)]:
        for text,s in panel:
            info=m.parse.flex.attachment(text);line=m.text(text,s)
            a,b=select(m.prior['composition'],*m.parse(text),s%32)
            result=m.font.shape(line,m.steps)
            expected=list(m.sample(line))[-1][1]
            print(text,s,info,a,b,'errors',int((result!=expected).sum()),flush=True)
            assert np.array_equal(result,expected)
        proofgrid(out,m,panel,title)
        if short:break
if __name__=='__main__':run(sys.argv[1],'--short' in sys.argv)
