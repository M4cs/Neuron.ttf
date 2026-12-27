"""Exercise real parser fonts and require identical meanings at each size."""
from pathlib import Path
from parse import Parser
import csv, sys

HERE = Path(__file__).resolve().parent
CASES = [
    ('a cow jumping over the moon', ['cow', 'crescent-moon'], 'jumping over', 'starrysky'),
    ('a blue toad driving a car', ['blue toad', 'convertible'], 'driving', 'highway'),
    ('two frogs hugging', ['frog', 'frog'], 'hugging', 'room'),
    ('a mother reading a book to her daughter', ['woman', 'action-open-book', 'girl'], 'reading together', 'library'),
    ('a bird dreaming of a blue toad driving a red car', ['bird', 'action-thought-bubble', 'blue toad', 'red convertible'], 'driving', 'bedroom'),
    ('a fox painting a cow jumping over the moon', ['fox', 'action-easel', 'cow', 'crescent-moon'], 'jumping over', 'artstudio'),
    ('a blue rabbit riding a bike racing a red turtle on a skateboard', ['blue rabbit', 'action-bicycle', 'red turtle', 'action-skateboard'], 'side by side', 'park'),
    ('a panda driving a taxi with a passenger wearing a hat', ['panda', 'action-taxi', 'person', 'top-hat'], 'sharing a taxi', 'downtown'),
    ('a blue toad wearing a gold crown driving a red car', ['blue toad', 'gold crown', 'red convertible'], 'driving with headwear', 'highway'),
]

def run(paths):
    assert __debug__
    parsers = [Parser(path) for path in paths]
    assert len(parsers) > 1
    for key in ('words', 'objects', 'scenes', 'colors', 'lights'):
        assert all(p.vocab[key] == parsers[0].vocab[key] for p in parsers), key
    n = 0
    for name in ['challenge.psv', 'blind-108.psv']:
        with (HERE / name).open(encoding='utf-8-sig') as stream:
            for row in csv.DictReader(stream, delimiter='|'):
                text = row['prompt']
                decoded = [p.parse(text) for p in parsers]
                assert all(value == decoded[0] for value in decoded), (text, decoded)
                n += 1
    for text, actors, relation, scene in CASES:
        for p in parsers:
            out = p.explain(text)
            assert out['subjects'][:len(actors)] == actors and relation in out['layout'] and out['setting'] == scene, (text, out)
    print('PASS', n, 'prompt comparisons and', len(CASES), 'semantic fixtures across', len(paths), 'sizes.')

if __name__ == '__main__':
    run(sys.argv[1:] or [HERE.parent / model / 'out' for model in ('xl', 'hd', 'max')])
