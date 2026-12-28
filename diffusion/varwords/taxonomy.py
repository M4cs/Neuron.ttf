"""Only nominal WordNet relations. Taxonomic widening does not add new artwork."""
from core import *
import re,collections
from functools import lru_cache
DOMAINS={'wildlife':5,'plant':20,'food':13,'things':6,'transport':6,'games':6,'structures':6,'nature':17}
# Incompatible broad noun senses are left out of the registration, even if a noun
# was registered by the old catalog. Shortest graph distance wins only in one domain.
block_roots=set([0,1,2,4,5,6,8,9,11,13,17,19,21,22,24,26,27,28,29,32,35,38,39,42,44,45,46,48,49,50,52,54,55,56,
 67,70,71,81,84,86,91,95,98,99,103,105,110,114,124,131,132,137,148,162,163,164,166,167,172,173,184,187,189,191,
 200,203,207,211,217,219,224,226,228,236,241,243,245,248,251,255,261,262,269,279,281,287,289,296,302,303,305,309,313,
 316,319,321,322,323,331,333,335,336,337,339,342,345,346,348,351,353,355,356,359,361,366,368,370,371,375,377,378,379,
 381,384,386,388,390,391,392,394,395,397,398,399,401,403,404,405,406,408,411,416,417,418,419,420,421,422,424,427,428,431,
 434,435,439,440,441,444,446,447,451,452,455,458,460,461,462,463,464,466,468,469,470,471,473,474,476,477,478,479,480,481,483,485,
 487,489,491,493,494,495,497,498,499,501,502,504,505,506,509,513,514,516,517,519,521,522,526,527,528,529,531,532,533,536,537,
 541,542,544,545,546,547,548,549,551,552,562,564,567,570,571,573,581,582,587,594,597,604,606,607,610,611,613,621,626,632,633,634,
 636,637,639,643,651,661,665,671,672,680,682,697,698,721,727,728,739,747,749,751,755,758,777,782,784,785,787,790,796,797,
 798,800,802,803,809,814,815,817,818,821,822,824,826,828,833,842,853,860,865,872,874,876,878,882,885,892,898,899,900,901,902,
 907,908,910,911,916,917,918,919,928,934,935,954,955,956,963,970,973,974,976,978,979,980,981,984,985,995,997,998,999,1000,
 1001,1002,1003,1004,1005,1006,1007,1008,1009,1010,1016,1021,1033,1034,1035,1036,1037,1040,1041,1051,1052,1053,1054,1055,
 1059,1060,1063,1064,1065,1066,1067,1068,1069,1070,1080,1081,1082,1083,1084,1085,1086,1087,1090])
terms={
 64:['bird','songbird'],75:['domestic cat'],77:['domestic fowl'],81:['cow'],87:['dog','domestic dog'],96:['pine tree'],
 97:['sheep'],105:['true frog','frog'],117:['bee','honeybee'],118:['domestic horse'],132:[],143:['palm tree'],153:['rabbit'],
 165:['shark'],177:['tyrannosaurus'],182:['turtle','tortoise'],186:['whale'],188:['wolf'],216:['chocolate bar'],
 246:['hamburger'],250:['chili pepper'],283:['apple'],313:[],356:[],362:['guitar'],412:['saxophone'],445:['airplane'],
 450:['car','automobile'],454:['bicycle'],475:['fire engine'],482:['helicopter'],488:['hut'],492:['steam locomotive'],500:['motorcycle'],
 508:['pickup truck'],512:['racing car'],520:['sailboat'],551:['true toad'],608:['piano'],618:['oak'],622:['willow tree'],
 700:['labrador retriever'],732:['bass fish'],735:['tuna fish'],852:['black eyed susan'],888:['birch tree'],909:['grapefruit']
}
def roots(n):
    desired=defaultdict(list)
    for r in rows:
        i=r['id'];domain=DOMAINS.get(r['category'])
        if domain is None or (i in block_roots and i not in terms):continue
        for s in terms.get(i,[r['prompt']]):
            desired[s].append((domain,i))
    anchors=defaultdict(set)
    for key,names in n.names.items():
        for s in names:
            for dom,i in desired.get(s,[]):
                if n.dom[key]==dom and (n.first.get(s)==key or i in terms):
                    anchors[key].add(i)
    return anchors
def walker(n,anchors):
    @lru_cache(None)
    def nearest(node,limit):
        if node in anchors:return [(i,(node,)) for i in anchors[node]]
        if limit<=0:return []
        answers=[]
        for p in n.parents[node]:
            if n.dom[p]==n.dom[node]:
                answers.extend((i,(node,)+path) for i,path in nearest(p,limit-1))
        if not answers:return []
        k=min(len(path) for i,path in answers)
        return [(i,path) for i,path in answers if len(path)==k]
    return nearest

def proposals(n,directs):
    anchors=roots(n);walk=walker(n,anchors)
    print('registered anchors',len(anchors),len(set.union(*anchors.values())))
    bad=[];cand={}
    for w,s in n.first.items():
        if w in directs or not grammar(w) or w in drop or len(w)<3 or len(w.split())>3 or w in n.latin:continue
        if w in old['words'] and w not in candidates:continue
        paths=walk(s,4)
        if not paths:continue
        i,path=paths[0]
        if any(j!=i for j,_ in paths[1:]):bad.append((w,'competing roots',[j for j,_ in paths]));continue
        prior=candidates.get(w)
        if prior and prior[0]!=i:bad.append((w,'old root',i,prior[0]));continue
        rootwords=n.names[path[-1]]
        end=any(w.endswith(' '+k) for k in rootwords+(rows[i]['prompt'],))
        if not end and not prior and len(path)>2:continue
        cand[w]=dict(term=w,id=i,old=bool(prior),origin='wordnet',path=path,depth=len(path)-1,domain=n.dom[s],ending=end)
    return cand,bad

if __name__=='__main__':
    n=Nouns();directs,_=direct();cand,bad=proposals(n,directs)
    print('candidates',len(cand),'conflicting',len(bad))
    print(Counter((c['old'],c['ending']) for c in cand.values()))
    print(Counter(c['domain'] for c in cand.values()))
    print(Counter(c['depth'] for c in cand.values()))
    d=defaultdict(list)
    for w,c in cand.items():d[c['id']].append(w)
    for i in sorted(d):
        print(i,rows[i]['prompt'],len(d[i]),', '.join(d[i][:10]))
    stream('out/taxonomy.jsonl',cand.values())
    stream('out/refused.jsonl',bad)
