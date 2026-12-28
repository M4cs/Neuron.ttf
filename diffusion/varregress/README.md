# Did the pelican ride a bicycle?

The released Ultra did draw the pelican on a bicycle under a rainbow. At the same prompt, vartone emitted exactly its solo pelican in the mountains. The early varstride pilot restored the cycling controls with a meadow backdrop. Its rider is small, the body looks mechanical and the frame can resemble a motorbike. It still misses the rainbow valley.

[Ultra versus vartone](out/pelican.png) · [Ultra versus varstride](trial-varstride/pelican.png) · [12 paired prompts](out/pairs.png) · [12 paired prompts with the pilot](trial-varstride/pairs.png)

## Native evidence

Fixed input is `a pelican riding a bicycle in a rainbow valley`. Column counts below are RGB cells that change when deleting the indicated word. Each column holds its own noise and controls fixed.

| Deleted word | Ultra 96×64 | vartone 192×128 | varstride 192×128 |
| --- | ---: | ---: | ---: |
| pelican | 1,278 | 16,323 | 874 |
| riding | 2,381 | 0 | 23,770 |
| bicycle | 1,272 | 0 | 23,770 |
| rainbow | 4,866 | 0 | 0 |
| valley | 4,866 | 0 | 0 |

Ultra selected pelican, action-bicycle, sitting, rainbowvalley. Without riding, the ordinary bicycle appears beside the bird. Without bicycle it chooses a horse instead. Without rainbow the scene becomes mountains. Without valley it becomes sky. Vartone consumes “riding a bicycle” as a generic action and has no pelican merge or matching place. Full and solo vartone outputs agree exactly at seeds 0, 1, 7, 15, 31 and 107. Varstride emits primary and secondary noun 771 for cycling template 1431. Its meadow comes from the default setting.

## Scope and limitations

The exploratory matrix requests 12 actors on three vehicles in two settings. It includes deliberate contrasts and familiar cases. Each row is a full native render, scored on selected controls. Ultra's bicycle template uses sitting, its car and motorcycle templates use driving. Cat, dog, tiger and rabbit portrait variants count as the original actor. In newer fonts, generic riding can count as a verb even when a motorcycle substitutes for a bicycle. Cycling matches both bicycle and riding. Explicit place matches exclude defaults.

| Selected controls out of 72 | Ultra | vartone | varstride |
| --- | ---: | ---: | ---: |
| Actor | 72 | 72 | 72 |
| Vehicle motion | 72 | 36 | 48 |
| Requested vehicle | 72 | 24 | 48 |
| Requested setting | 72 | 36 | 36 |
| All four | 72 | 12 | 24 |
| Bicycle in the 24 bicycle requests | 24 | 0 | 24 |

The separate 12 prompts include 100 single-word deletions. Excluding a, an, the, in, by and at gives 53 other deletions. RGB changed on 50 for Ultra, 24 for vartone and 38 for varstride. A changed frame can reflect a different default or segmentation. An unchanged frame can reflect redundancy. These diagnostics do not establish anatomy, contact, realism or broad language accuracy. Compare the pictures for those limitations. No held language test cases were loaded.

## Reproduce

Run in this directory with Python 3.11, NumPy, fontTools, uharfbuzz 0.57.0 (HarfBuzz 15.0.0), and Node 22 with zlib.crc32 for proof sheets. Existing siblings legacycoverage, latent, scenestudy and ../../research/unification-v1.json are required. LEGACY_DIFFUSION defaults to ~/glyphs/Neuron.ttf/diffusion. Candidate folders contain the original build files including Latent.ttf, Selector.ttf, metadata, routing and numerical reference tables. Only CPU is used.

```
python -B test_headers.py
python -B compare.py --model vartone --out out --proof
python -B compare.py --model varstride --out trial-varstride --proof
python -B compare.py --model ../latent/detail/varwings --out trial-wings --proof --focus
node verify.mjs
```

The last comparison is a template for an additional compatible model when present. Omit --focus for the matrix and all 12 probes. Use a new output name for each model. The stable machine keys vartone and fullVartone mean the right-hand candidate. See checks.json for its actual name and source file hashes. The proof sheets label the model explicitly.

Ultra uses seed 0107, its released noise.txt and PLAY 16. Its compact parser agrees with the traced full font at the parser, portrait and camera boundaries. Each cell's placement and COLR palette color are checked. The candidate uses seed 0, the build's tape generator and PLAY 8. Its selector is checked against the reference including two noun glyphs when present. Every full output is decoded from native glyph positions and COLR/CPAL, then checked against the independent numerical reverse loop. The candidate receives the prompt and tape only. Seed numbers across architectures do not imply a common random tape.

Each full comparison shaped 194 distinct inputs per font. Matrix CSV carries per-frame hashes and field scores. Ablations JSONL carries candidate tokens, full routes and deletion details. Controls and seeds JSON record prompts and exact input and output hashes. The JS proof writer draws the verified RGB grids at integer scale. No font, website or model files are modified.
