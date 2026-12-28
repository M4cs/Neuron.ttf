"""Audit the published Harbor 85 against one independently fitted student.

Use --web pointing at a Glyphs checkout of 5597260. Add --frames NAME to
save a NumPy reference under broad/demo-tests for the public browser check.
This script does not train, change the checkout or fetch any source data.
"""
from pathlib import Path
import argparse
import json
import re
import zipfile

from wide_demo import checked_source, check, digest, np, read, meaning, Image, sha, OUTPUT

PROGRAM = 'd8a266adb5b3a3e24e7b277065dd559819b1e033d2cd4b8a2775ede81485ae9e'
TRANSPORT = '659e9d636119796a121ffe3a3bec08b3e08ebf41167b63e0e8bf636c62239a0f'


def views(model, seeds):
    """Exercise the editor's seed permutation against the native routing data."""
    order = []
    for i in range(64):
        selector = (15*(i//2)%32)^((i&1)<<3)
        alternate = (selector>>3 ^ selector>>4 ^ i)&1
        order.append(selector | alternate<<6)
    check(seeds == order, 'Unexpected New view cycle')
    bits = []
    for seed in seeds:
        tape = model.text(model.prior['prompts'][0], seed).split('|')[1]
        bits.append((seed & 31, model.alphabet.index(tape[3]) // 16))
    check(len(set(bits)) == 64, 'Unexpected cycle length')
    check(all(a[1] != b[1] for a,b in zip(bits,bits[1:]+bits[:1])), 'View bit repeated')
    hist = {}
    for bank in model.b['byScene']:
        for i, lookup in enumerate(bank):
            count = len({(lookup[a],b) for a,b in bits})
            check(count == 2*len(set(lookup)), 'Selector reachability')
            if i == 0 or count in (2,4):
                check(count == len({(lookup[a],b) for a,b in bits[:count]}), 'Duplicate early selector')
            if i == 0:
                hist[count] = hist.get(count,0) + 1
    return hist


def verify(web, key, filename=None):
    m, plan, built, fixture = checked_source(key)
    folder = web/'site/neuron/harbor'
    data = read(web/'source/press/showcase/art/latent-release.json')['harbor']
    check(not fixture and built['font'] == data['ttf'] == PROGRAM, 'TTF pin')
    check(digest(folder/'Harbor.woff2') == TRANSPORT, 'WOFF2 pin')
    for name, stamp in data['files'].items():
        f = folder/name
        check(f.resolve().is_relative_to(folder) and digest(f) == stamp, name)
    with zipfile.ZipFile(folder/'Neuron-Harbor.zip') as archive:
        check(sha(archive.read('Neuron-Harbor.ttf')) == PROGRAM, 'Offline TTF')
        for row in archive.read('SHA256SUMS.txt').decode('ascii').splitlines():
            stamp, name = row.split('  ',1)
            check(sha(archive.read(name)) == stamp, name)
    editor = (folder/'index.html').read_text('utf8')
    spec = json.loads(re.search('<script type="application/json" id="metadata">(.*?)</script>', editor, re.S)[1])
    prompts = spec['prompts']
    check(len(prompts) == len(plan['classes']) == 85, 'Subject count')
    for i, text in enumerate(prompts):
        check(meaning(m.b, text)[0] == i, ('Subject picker', i, text))
    hist = views(m, spec['viewSeeds'])
    inputs = (folder/'inputs.txt').read_text('ascii').splitlines()
    check(len(inputs) == len(data['picks']) == 20, 'Picker length')
    frames = np.empty((20,17,128,192,3),dtype=np.uint8)
    for i,(line,r) in enumerate(zip(inputs,data['picks'],strict=True)):
        check(line == m.text(r['prompt'], r['seed']) and r['line'] == sha(line.encode()), i)
        label, cue = meaning(m.b, r['prompt'])
        check(plan['classes'][label] == r['label'] and cue > 0 and m.b['atmospheres'][cue-1] == r['cue'], i)
        check(r['cue'] not in plan['additions'][label]['fallbacks'], ('Approximate match',i))
        for step, (_, expected) in enumerate(m.sample(line)):
            actual = m.font.shape(line,step)
            check(np.array_equal(actual,expected), ('Native frame',i,step))
            frames[i,step] = m.palette[expected]
            if step == 16 or (i < 6 and step in (0,4,8,12)):
                name = r['file'] if step == 16 else f'pass-{i}-{step}.png'
                with Image.open(folder/name) as pic:
                    check(np.array_equal(frames[i,step],np.asarray(pic.convert('RGB'))), name)
        check(step == 16 and sha(frames[i,16].tobytes()) == r['pixels'], ('RGB',i))
    if filename:
        check(re.fullmatch(r'[a-z0-9-]+\.npy',filename), 'Use a new lowercase .npy basename')
        dest = OUTPUT/filename
        check(dest.resolve() == dest, dest)
        with dest.open('xb') as stream:
            np.save(stream,frames,allow_pickle=False)
        print(dest,digest(dest))
    print(json.dumps(dict(font=PROGRAM, viewsPerSubject=hist, prompts=len(prompts), frames=340,
                          pixels=sha(frames.tobytes()), publishedCaptures=44)))


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--web', type=Path, required=True)
    cli.add_argument('--build', default='harbor85-16')
    cli.add_argument('--frames')
    opt = cli.parse_args()
    verify(opt.web.resolve(),opt.build,opt.frames)
