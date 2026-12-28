"""Deterministic predeclared design. A text only renders once per seed."""
from pathlib import Path
import json,hashlib
P=Path(__file__).resolve().parent/'panel.json'
assert hashlib.sha256(P.read_bytes()).hexdigest()=='28d2aee01b0a7c8a64d3f932706afb7a97b7a5e89b99a9c5c6c3d8cc4c4055c5'
suite=json.loads(P.read_bytes())
def article(s):
    return s if s in suite['mass'] else ('an ' if s[0] in 'aeiou' else 'a ')+s
def sentence(who,action='',what='',color='',where='',objColor='',quant=None):
    actor=article((color+' '+who).strip())
    obj='' if not what else (article((objColor+' '+what).strip()) if quant is None else (quant+' '+what).strip())
    return ' '.join(z for z in (actor,action,obj,where) if z)
def matrix():
    for who in suite['actors']:
        for act,props in suite['actions'].items():
            for what in props:
                caption=sentence(who,act,what)
                yield dict(text=caption,actor=who,verb=act,object=what,alone=sentence(who),omitObject=sentence(who,act),omitVerb=sentence(who,'',what),swap=sentence(who,act,props[(props.index(what)+1)%len(props)]))
def quantity():
    for who in suite['pluralActors']:
        for act in ('eating','holding'):
            for what in suite['actions'][act]:
                if what not in suite['plurals']:continue
                pl=suite['plurals'][what]
                yield dict(actor=who,verb=act,object=what,single=sentence(who,act,what),plural=sentence(who,act,pl,quant=''),double=sentence(who,act,pl,quant='two'))
def colors():
    for who,act,what,tone,place,suffix in suite['details']:
        yield dict(actor=who,verb=act,object=what,color=tone,place=place,text=sentence(who,act,what,tone,suffix),omitPlace=sentence(who,act,what,tone),omitColor=sentence(who,act,what,where=suffix))
def propColor():
    for who,act,what,tone in suite['objectColor']:
        yield dict(actor=who,verb=act,object=what,color=tone,text=sentence(who,act,what,objColor=tone),shift=sentence(who,act,what,color=tone),omitColor=sentence(who,act,what))
def prompts(focus=False):
    allTexts=suite['focus'][:]
    if not focus:
        for name in ('examples','variants','secondary'):allTexts.extend(suite[name])
        for group,keys in [(matrix,'text alone omitObject omitVerb swap'),(quantity,'single plural double'),(colors,'text omitPlace omitColor'),(propColor,'text shift omitColor')]:
            for row in group():
                allTexts.extend(row[key] for key in keys.split())
    return tuple(dict.fromkeys(allTexts))
