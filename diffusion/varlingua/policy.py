"""Source-only stress test. Do not use proposed terms, legacy aliases or held labels to select."""
from strict import ordinary_inflections,edits
from rank import metrics
from model import *

def run():
    data,_=frozen();known=dict(data);model=Model.load()
    # Give the deterministic matcher the exact same edit inventory and English veto.
    edges=collections.defaultdict(list)
    for w,y in data:
        for q in forms(w):edges[q].append(w)
    dictionary_words=dictionary()|ordinary_inflections()
    def predict(w):
        if w in dictionary_words or not 5<=len(w)<=SETTINGS['maxLength']:return None
        source=edges.get(w,())
        if not source:return None
        tags={known[s] for s in source}
        if len(tags)!=1:return None
        tag=next(iter(tags))
        safe=any(s[0]==w[0] and not (s.endswith('s') and w.endswith('s') and known.get(s[:-1])==tag) for s in source)
        if not safe:return None
        for rival in edits(w):
            if (rival in dictionary_words or rival in known) and known.get(rival)!=tag:return None
        return tag
    ledger=collections.defaultdict(list)
    for suite,w,expected,*_ in rows(OUT/'tests.jsonl'):
        identified=predict(w)
        ranked=model.read(w)
        endorsed=identified if guard(ranked) and ranked[0]==identified else None
        ledger[suite].append((expected,identified,endorsed))
    report={}
    for suite,entries in ledger.items():
        truth,traditional,learned=map(list,zip(*entries))
        report[suite]=dict(rules=metrics(truth,traditional),learned_filter=metrics(truth,learned))
        print(suite,len(entries),report[suite]['rules']['accepted'],report[suite]['learned_filter']['accepted'],report[suite]['learned_filter']['wrong_label'])
    write(OUT/'policy.json',report)
if __name__=='__main__':run()
