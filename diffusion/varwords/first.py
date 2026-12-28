from core import *
def priority(r):
    w=r['term'];i=r['id'];prior=r.get('prior')
    matches=prior and prior[0]==i
    if rows[i]['prompt']==w:rank=0
    elif r['origin']=='approved':rank=1
    elif r['origin']=='reviewed':rank=2 if matches and prior[1]<2 else 3
    elif r['origin']=='plural':rank=4 if matches else 5
    else:rank=6
    return (rank,len(w.split()),len(w),w)
def build():
    x,c=direct()
    ordered=sorted(x.values(),key=priority)
    strict={r['term']:r['id'] for r in ordered}
    write('out/strict.json',strict)
    write('out/ordered.json',list(strict.items()))
    stream('out/strict.jsonl',ordered)
    stream('out/conflicts.jsonl',({'term':w,'accepted':a,'alternative':b,'cause':k} for w,a,b,k in c))
    qa=json.loads(QA.read_bytes())
    print('strict',len(strict),'targets',len(set(strict.values())))
    print('miss',[(w,i,strict.get(w)) for w,i in qa['positive'].items() if strict.get(w)!=i])
    print('false positive',[(w,strict[w]) for w in qa['negative'] if w in strict])
if __name__=='__main__':build()
