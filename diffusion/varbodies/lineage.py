"""Offline chain-of-custody check only. Never imported by field or place."""
import hashlib, json, os, tarfile
from pathlib import Path
from collections import Counter

HERE = Path(__file__).resolve().parent
D = HERE.parent
TEACHER = D / 'legacyteacher'
STABLE = Path(os.environ.get('LEGACY_DIFFUSION', Path.home()/'glyphs/Neuron.ttf/diffusion'))
LEDGER = '6fba8c365f8e5955167b8ba4cb84817061523dc49171062173469ce37e142534'

def sha(p):
    with p.open('rb') as fp:
        return hashlib.file_digest(fp, 'sha256').hexdigest()

def get(p):
    return json.loads(p.read_bytes())

def rows(p):
    return [json.loads(x) for x in p.read_bytes().splitlines()]

def audit():
    assert sha(TEACHER/'files.json') == LEDGER
    inventory = get(TEACHER/'files.json')
    names = ['README.md','audit.py','audit.json','teacher.py','distill.py','native.json',
             'out/manifest.json','approved.jsonl','provenance.jsonl','out/foreground.u8',
             'out/rows.jsonl','notices/Fluent-LICENSE.txt','notices/WordNet-LICENSE.txt']
    relevant = {n:sha(TEACHER/n) for n in names}
    assert relevant == {n:inventory[n] for n in names}
    history = get(TEACHER/'audit.json')['lineage']
    stable = {n:sha(STABLE/n) for n in history['sha']}
    assert stable == history['sha'] and len(stable) == 12
    plan = get(HERE/'landmarks.json')
    assert history['notices'] == plan['notices']
    for n,h in history['notices'].items():
        for root in (STABLE/'atlas/data',STABLE/'expand/data',TEACHER/'notices',HERE/'notices'):
            assert sha(root/n) == h
    info = get(TEACHER/'out/manifest.json')
    assert info['source_model'] == stable['hd/out/Neuron.ttf']
    assert history['rows'] == relevant['provenance.jsonl']
    assert info['rows'] == relevant['out/rows.jsonl']
    files = ['latent/varsemantic.py','latent/detail/vardata/nouns/lexicon.json',
             'latent/detail/vardata/nouns/noun.json','latent/detail/vardata/nouns/noun.npz',
             'wondercast/out2x/rows.jsonl']
    inputs = {n:sha(D/n) for n in files}
    model = get(D/files[2])
    assert model['labels'] == inputs[files[1]]
    assert model['checkpoint'] == inputs[files[3]] == plan['model']
    assert model['supervision'] == relevant['out/foreground.u8'] == info['files']['foreground.u8']['sha256']
    assert plan['palette'] == info['palette'] and info['transparent'] == 16
    metadata = rows(TEACHER/'provenance.jsonl')
    labels = get(D/files[1])
    allowed = rows(TEACHER/'approved.jsonl')
    bank = rows(TEACHER/'out/rows.jsonl')
    assert len(allowed) == len(bank) == len(labels) == len(metadata) == model['n'] == 1091
    atlas = get(STABLE/'atlas/out/vocab.json')['objects']
    extra = get(STABLE/'expand/out/inventory.json')
    base = get(STABLE/'ultra/corpus/shapes.json')
    studio = get(STABLE/'expand/out/extra84.json')
    subjects = get(STABLE/'hd/out/subjects.json')
    assert len(atlas) == 1099
    with tarfile.open(STABLE/'atlas/data/iconify-json-fluent-emoji-flat-1.2.6.tgz') as tf:
        icons = json.load(tf.extractfile('package/icons.json'))['icons']
    for i,r in enumerate(metadata):
        j,s = r['sourceId'],r['name']
        assert r['id'] == labels[i]['id'] == bank[i]['id'] == i
        assert all(t['name']==s and t['sourceId']==j for t in (labels[i],bank[i],allowed[i]))
        assert subjects[j] == s and 1 <= j <= len(atlas)+len(extra)
        if j <= len(atlas):
            assert atlas[j-1][0] == s and s in icons and r['origin']=='Fluent'
            shape = base[s]
        else:
            spec = extra[j-1-len(atlas)]
            assert spec['name'] == s and spec['source']=='studio' and r['origin']=='Studio'
            shape = studio[s]
        encoded = json.dumps(shape,sort_keys=True,separators=(',',':'),allow_nan=False,ensure_ascii=False)+'\n'
        assert shape[0] == 84 and hashlib.sha256(encoded.encode()).hexdigest()==r['sample84']
    for face in plan['faces']:
        i = face['id']
        src = metadata[i]
        assert all(face[k]==src[k] for k in ('id','name','sourceId','origin'))
        assert face['sample84SHA256']==src['sample84']
        assert face['noun']==labels[i]['prompt']==bank[i]['prompt']
    counts = Counter(r['origin'] for r in metadata)
    chosen = Counter(r['origin'] for r in plan['faces'])
    assert counts == history['counts'] and chosen == {'Fluent':8,'Studio':24}
    summary = dict(stable=stable, teacherLedger=LEDGER, teacher=relevant, inputs=inputs,
                   notices=plan['notices'], verifiedShapes=counts, portraits=chosen)
    dest = HERE/'sources.json'
    if dest.exists():
        assert summary == get(dest), 'A frozen input changed. Review digests before updating this audit.'
    else:
        dest.write_bytes((json.dumps(summary,sort_keys=True,indent=2)+'\n').encode())
    print('Checked 12 Stable digests, 1,091 source identities and illustration digests, both notices across four copies.')
    print('Selected portraits',dict(chosen))

if __name__ == '__main__':
    audit()
