"""Predeclared proof texts. Keep a companion receipt of the exact natural language and seed."""
from wide_inspect import WIDE,g
PICKS={
'scenes':[['a lighthouse under the aurora',1],['a castle in autumn',65],['a city at night',2],['a volcano at sunset',66],['a waterfall in mist',4],['a forest in the spring',16],['a red moon',7],['a mountain in snow',9]],
'animals':[['a wolf in snow',1],['a flying pelican',4],['a closeup of a toad',5],['a fox in snow',7],['a tiger in water',1],['an owl in flight',3],['a penguin',9],['a raccoon',12]],
'harbor':[['a fox in the forest',1],['a mountain bike',4],['a tiger in water',8],['a castle at sunset',64],['a train in the mountains',3],['a red panda in a forest',9],['an airplane in the sky',3],['a frog',0]]
}
if __name__=='__main__':
    for name,rows in PICKS.items():
        path=WIDE/('picks-'+name+'.json')
        if path.is_file():assert g.read(path)==rows
        else:g.put(path,rows)
