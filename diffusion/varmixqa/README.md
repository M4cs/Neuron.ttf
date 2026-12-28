# Varstudent joint denoiser audit

Varstudent learned from 8,424 extra animal scenes. Its largest gain in this comparison comes from cleaner scenery. On 368 native frames with matching prompts and references, whole-image exact color improved on 367 frames. The absolute gain for visible faces was 0.030 percentage points. In the [native sheet](run/native.png), the bicycle spokes, fine whiskers and small eye highlights still often disappear. The [control sheet](run/control.png) compares the same animals with training-style pose and background metadata. The [wording sheet](run/wording.png) isolates a location routing failure.

## Two different questions

- The font received only text and noise for 26 frozen animal/action prompts at seeds 0–15. Both fonts passed 416/416 final-frame comparisons to a numerical implementation. Both also passed 48/48 follow-up wording checks. Native HarfBuzz 15.0.0 through uharfbuzz 0.57.0 also matched the stand-alone Selector.ttf against the expected actuator, world, stamps and tint for every row. These are final decoded palette indices, without an HTML or browser rendering test.
- The original 416 rows selected the intended noun and action. Three beach prompts interpreted “at the beach” as sea cliffs on all 48 tapes. This was a recognized alternate route. Changing only that phrase to “on a beach” selected beach in 48/48 cases. Owl driving used an older Cast character in both conditions. Those 16 primary and 16 follow-up renders remain in the routing records and visual examples. No matched artwork was inferred for them. The main native table uses the other 23 original prompts with all requested fields matched. The corrected 400-row set adds just the two non-owl beach prompts in their alternate wording. It scored 84.931% → 85.368% palette accuracy. Separate seaCliffs scores use a fresh procedural reconstruction from the older selected plan. Its stochastic scene details can differ substantially from the learned world.
- In a separate numerical comparison, each held row supplied semantic and pose controls to the existing learned field model, which produced a 32 × 48 condition grid. Both samplers received the same grid and same tape with seed 6400 plus the local row offset. No source pixel or target code is in test_transfer.npz. Regenerating the held artwork after inference reproduced the full SHA-256 for all 936 labels. Only 35/936 grids matched any of the 32 scene header choices with their recorded caption, or 44 after the wording correction. Only one grid was present in the original 416 native samples. This is a test of the reverse model with additional controls. It gives no direct guarantee about a user's prompt.
- The original 50,000 training images and their assignments form the exact prefix of the 58,424-row student training arrays. Appended labels and assignments match the frozen new training archive. The 936 scenes share zero full pixel hashes with either training group. The old training ledger contains 535 owl/driving examples, including 64 from Cast and 471 from the joint expansion. The remaining 25 pairs, 900 controlled scenes, lack pair matches in the denoiser training ledger and score 85.031% → 85.527%. Component teachers already knew the assets and poses. These are held combinations within a finite authored representation.

## Fidelity to matched original art

Each pair below compares Varbeasts with Varstudent, using eight-step reverse sampling. A higher value is better except for extra isolated pixels.

| Panel | Palette | Exact edge F1 | Visible head | Foreground and gear | Background | Extra isolated pixels/frame |
|---|---:|---:|---:|---:|---:|---:|
| 368 matching native | 85.046 → 85.484% | .72493 → .73188 | 79.170 → 79.200% | 84.228 → 84.337% | 85.393 → 85.971% | 76.26 → 67.25 |
| 936 metadata controls | 85.079 → 85.576% | .72535 → .73347 | 79.041 → 79.082% | 84.394 → 84.542% | 85.388 → 86.042% | 79.62 → 70.59 |

| 936 controlled labels | Palette | Exact edge F1 | Extra isolated pixels/frame |
|---|---:|---:|---:|
| Varbeasts mode | 85.638% | .73283 | 74.01 |
| Varbeasts independent | 85.156% | .72627 | 80.61 |
| Varbeasts full | 85.079% | .72535 | 79.62 |
| Varstudent mode | 85.909% | .73714 | 69.49 |
| Varstudent independent | 85.592% | .73317 | 72.97 |
| Varstudent full | 85.576% | .73347 | 70.59 |

Mode takes each condition's highest-count training symbol. Independent draws from the exported context-free histogram with the same temperature .48, eight levels and rolls as the full eight-step sampler. It shares the fitted histogram. Full adds learned neighbor corrections. Mode wins these reconstruction scores. Full slightly improves edge agreement and speckles over the student's independent sampling while losing a small amount of exact color. None of these scores measures perceptual preference or meaningful seed diversity. Repeated design and scene choices correlate the observations.

Scores use the project's 16-color 192 × 128 palette. Exact edge F1 pools each pixel where either right or lower neighbor differs. Tolerant F1 averages per-image matches within one pixel in both axes. Extra speckles are pixels differing from all eight neighbors, whose target is different and itself not isolated. The art also contains intentional isolated highlights. Foreground and head support come from the matched teacher, excluding foreground occluders for visible heads. The eye and grip/foot contact windows cover ±4 pixels at supplied anchors where visible or on the foreground. They measure local color retention only. They cannot establish anatomical correctness. Check [aggregate results](run/scores.json), row-wise CSVs, routing logs, overlap and reachability records for exact denominators. Win/tie/loss counts favor the method named before “-vs-”.

## Reproduction

Use Python 3.11 with NumPy, uharfbuzz, Pillow and Node 22+. The project checkout must supply the sibling frozen component banks, Varmix, varworld, latent scripts, latent/detail/{varbeasts,varstudent} and their source plans, vardata/mixture, vardata/joint50, unibank and varjoint50bank. No GPU, downloads or model training. Use the Python-compatible installed Pillow ahead of any other Python version's package path. The local test used the project packages directory for uharfbuzz, then omitted that path for reference.py to load Python 3.11 Pillow.

```text
node verify.mjs
python -B native.py --out replay
python -B reverse.py --out replay
python -B reference.py --out replay
python -B audit.py --out replay
python -B score.py --out replay
python -B proof.py --out replay
```

Compare replay with run, excluding wall timings and locally regenerated NPZ caches. Byte hashes for model inputs and raw output arrays are in the checks and numerical records. Varbeasts Latent.ttf SHA-256 is b347a351f4ad4616a0d6502da4ee6d4b0a485513f82213985bbbae23c6bf70e5, 40,956,120 bytes. Varstudent is f0c564d560b83b2bdc754787a09db621ec8a136dafbd73cb15671c95c2158bb9, 41,281,428 bytes. Same Selector.ttf digest 62e2800bb447cf4d05e1d735f7fd0169677e1b9d583b435a515d6c2415fb1c80. Local single-threaded median shape plus readout 18.52 and 17.90 ms, p95 25.02 and 23.65 ms. A single warm run per model has timing uncertainty. The native script accepts other paired models with compatible plans. The numerical and history checks specifically target these 1,536-site experiments.
