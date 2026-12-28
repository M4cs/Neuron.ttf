"""Native glyph, mask, and independent latent trajectory checks for a Unified pair."""
import hashlib
import json
from pathlib import Path
import statistics
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'latentweb'), str(HERE.parent / 'latent')]
from tape import tape, line
from infer import Sampler, Font

def digest(data):
    return hashlib.sha256(data).hexdigest()

def config(name):
    root = (HERE / name).resolve()
    assert root != HERE and root.is_relative_to(HERE)
    results = HERE / 'check' / root.name
    results.mkdir(parents=True, exist_ok=True)
    m = json.loads((root / 'build.json').read_bytes())
    assert digest(line(m['first'], m['seed'], True).encode()) == m['lineDigest']
    for sample in m['seeds']:
        assert digest(tape(sample['value'], True).encode()) == sample['digest']
    folders = {}
    for width in (96, 192):
        model = m['models'][str(width)]
        folders[width] = HERE.parent / 'latent/detail' / (m['pair'] + ('96' if width == 96 else ''))
        assert digest((folders[width] / 'Latent.ttf').read_bytes()) == model['source']
        assert digest((root / 'site' / model['raw']).read_bytes()) == model['source']
        assert digest((root / 'site' / model['web']).read_bytes()) == model['woff2']
    return root, results, m, folders

def run(name):
    root, results, m, folders = config(name)
    pair = {width: Sampler(folder, folder) for width, folder in folders.items()}
    for model in pair.values():
        assert model.draw.shape == (m['edition']['conditions'],81,32)
        for j in (1,2,3):assert np.array_equal(model.draw[:,:,::4],model.draw[:,:,j::4])
        assert model.prior['boundaryRows'] == m['edition']['boundaryRows']
    samples = [(c['prompt'], m['seed']) for c in m['cases']]
    # Exercise all three backdrops and ten pose choices of the
    # opening pair, including the boundary where its first character wraps.
    samples += [(m['first'], seed) for seed in (*range(32), 32, 5218, 999999999)]
    samples += [(phrase,999999999) for phrase in (
        'the blue frog steering a car in the mountains at dusk', 'an android fishing',
        'vixen riding a motorcycle by the ocean at night from above',
        'a lonely silver robot fishing in a cherry grove at sunset from below')]
    # The frozen chart spans every supported character/action row and every view.
    g=pair[192].meta['composition']
    for i,h in enumerate(g['subjects']):
        j=(17*i)%len(g['settings'])
        samples.append((h['phrase']+' '+g['settings'][j]['phrase'],i%32))
    # Carry exact test captions into the revised program without normalization.
    p=HERE.parent.parent/'research/unification-v1.json'
    panel=json.loads(p.read_bytes())
    assert len(panel['prompts'])==64
    for row in panel['prompts']:
        try:pair[192].parse(row['prompt'])
        except ValueError:continue
        samples.append((row['prompt'],panel['seeds'][0]))
    samples = sorted(set(samples))
    frames, variants = {}, set()
    for phrase, seed in samples:
        text = line(phrase, seed, True)
        numerics = {}
        for width, sampler in pair.items():
            assert sampler.text(phrase, seed) == text
            sampler.test(text)
            numerics[width] = list(sampler.sample(text))
            masks = [int(np.count_nonzero(z == sampler.mask)) for z, _ in numerics[width]]
            assert masks[0] == 1536 and masks[-1] == 0
            assert all(a > b for a, b in zip(masks, masks[1:]))
        for (z, _), (zz, _) in zip(numerics[96], numerics[192], strict=True):
            assert np.array_equal(z, zz), (phrase, seed)
        if phrase == m['first']:
            variants.add(digest(numerics[192][-1][1].tobytes()))
            if seed == m['seed']:
                frames = {'masked': masks, 'stages': {
                  w: [digest(pix.tobytes()) for _, pix in steps] for w, steps in numerics.items()}}
    assert frames
    summary = dict(edition=m['edition'], pair=m['pair'], sources={w: v['source'] for w, v in m['models'].items()},
                   samples=samples, opening=frames, uniqueOpeningRasters=len(variants),
                   exactLatentsPerFont=len(samples)*1536*9,
                   exactDecodedSites=len(samples)*9*(96*64 + 192*128),
                   medianHarfBuzzMs={w: round(statistics.median(s.font.times),3) for w,s in pair.items()})
    (results / 'native.json').write_text(json.dumps(summary, indent=2)+'\n', encoding='utf8', newline='\n')
    print(len(samples),'lines, 9 stages, identical latent sequences at both resolutions', flush=True)
    print(summary['exactLatentsPerFont'],'exact states per font,',summary['exactDecodedSites'],'exact decoded sites, masks',frames['masked'])
    print('HarfBuzz median ms', summary['medianHarfBuzzMs'])

if __name__ == '__main__':
    run(sys.argv[1] if len(sys.argv) > 1 else 'unified')
