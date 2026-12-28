"""Sample real native shapes in a compact sheet and verify phrase parity."""
from numerical import *
tests=[
'a red panda in a forest','a red panda in the mountains','a panda','a red panda','a beach at sunset','mountains at sunset','a bird flying','a flying airplane','a bird on a branch','a dog in a field','an airplane above a mountain','a white cat','a cat sitting','a car on a road','a pink rose','a field of sunflowers','a dark forest','a sunset by the water','a red panda over a beach','a mountain and a forest','the waves on a beach','clouds in a blue sky against hills and a sunset','blue mountains at sunset','the forest by the railroad','a bright purple butterfly in the mountains','a bird near a forest in the mountains','a cat in the snow','a car on the road','a side view of a train','a dark beach at sunset','sky ship sky']
def run(key):
    m=Iris(key)
    b=m.b
    board(m,[(n,0) for n in m.prior['prompts']],'sheet',cols=5,zoom=2)
    board(m,[(n,0) for n in tests[:18]],'language',cols=3,zoom=2)
    assert set(b['words']).isdisjoint(b['sky'])
    if b.get('names'):
        i=b['words']['panda']
        assert meaning(b,'a red panda')==meaning(b,'a panda')==(i,0)
        assert meaning(b,'a red panda in a forest')==(i,b['atmospheres'].index('forest')+1)
    # Every declared alias and direction must work in the TTF, including
    # compound names, dual-role locations and ignored words.
    qs=list(tests)+list(b['words'])+[word+' '+('airplane' if j%2 else 'bird') for j,word in enumerate(b['sky'])]
    results=[]
    for j,q in enumerate(qs):
        line=m.text(q,101+j)
        img=list(m.sample(line))[-1][1]
        actual=m.font.shape(line,m.steps)
        assert np.array_equal(img,actual),(q,j,meaning(b,q),m.choices,(img!=actual).sum())
        results.append(dict(prompt=q,seed=j+101,label=meaning(b,q),choice=m.choices,stamp=sha(line.encode())))
    print('All words matched',len(results),'median shaping',np.median(m.font.times),flush=True)
    put(m.d/'language-check.json',dict(n=len(results),ttf=sha((m.d/'Latent.ttf').read_bytes()),p50=float(np.median(m.font.times)),p95=float(np.percentile(m.font.times,95)),results=results))
if __name__=='__main__':run(sys.argv[1])
