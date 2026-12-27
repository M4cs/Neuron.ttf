"""Refresh the training label dictionary without changing any model weights."""
from pathlib import Path
import json,sys,shutil
corpus=Path(__file__).resolve().parents[1]/'expand'/'out'
def save(p,d):p.write_bytes((json.dumps(d,separators=(',',':'),ensure_ascii=True)+'\n').encode())
def read(p):return json.loads(p.read_bytes())
def refresh(out):
    language=read(corpus/'vocab.json')
    spec=read(out/'spec.json')
    settings=read(corpus.parents[1]/'scenic'/'settings.json')
    if len(spec['scenes'])>97:settings.update(read(corpus.parents[1]/'scenic'/'supplement.json'))
    previous=read(out/'language.json')
    n=len(language['objects'])
    language['objects'].extend(previous['objects'][n:])
    assert [k[0] for k in language['objects']]==spec['subjects'][1:]
    language['sceneInks']={}
    for name,row in settings.items():
        slot='s'+str(len(language['scenes']))
        language['scenes'].append(name)
        language['sceneInks'][name]=row['palette']
        for alias in row['aliases']:
            if alias not in language['words'] or language['words'][alias][0][0]=='s' or language['words'][alias][1]==2:
                language['words'][alias]=[slot,0]
        language['words']['scene of '+name.replace('-',' ').replace('_',' ')]=[slot,0]
    assert language['scenes']==spec['scenes'][1:]
    for key,entry in previous['words'].items():
        if entry[0][0]=='o' and int(entry[0][1:])>=n:language['words'][key]=entry
    spec['model']='Neuron Ultra' if spec['w']==96 else 'Neuron XL'
    save(out/'spec.json',spec)
    save(out/'language.json',language)
    print(out,len(language['objects']),len(language['words']),len(language['scenes']))
if __name__=='__main__':
    for p in sys.argv[1:]:refresh(Path(p))
