# Optional Neuron settings

The second set adds 32 independent distributions of scene labels. It imports the drawing primitives and sky mapping from `fields.py`. The original scene list and its aliases remain unchanged.

The new module exposes `supplement.extra`, `supplement.settings`, `landscape(scene, seed)` and `sample(scene, seed, width, height, rng)`. Keep the order of the 32 IDs in `supplement.json` when adding them after the original 96 scene labels. Each of the 480 terms maps to one setting. The eight space-separated RGB values in a palette follow ink order. The 256 new RGB values are distinct within this set. A 0 in the source label field exposes the configured sky.

Use the module only at training time. It returns a 192 × 108 plane of categorical labels, then samples at 72 × 48 or 96 × 64. Each location has a fixed composition with bounded seed variation in lighting, ridges, weather, water or detail. This keeps foreground objects legible and makes the setting visible around a driver or rider.

## Test from the press directory

Use Python, NumPy and Pillow. The vocabulary argument must be a vocabulary **before** adding the new terms. Omit it to check the original 48 settings and internal uniqueness only.

```powershell
python diffusion/scenic/supplement_check.py --base diffusion/sixxl/out/vocab.json --strict
python diffusion/scenic/supplement_check.py --base diffusion/sixhd/out/vocab.json --size 96 --strict
```

The test writes `check/addition-72.png`, `check/addition-96.png` and matching JSON files beneath `diffusion/scenic/`. The contact sheets depict the projected training targets. They can differ from a finished model rendering. For each scene the checker uses 128 seeds and checks that every resulting image is different. The alignment score averages the fraction of seeds voting for the most common ink at each pixel. The image preview rounds a mixture of 86% modal ink and 14% mean ink. The border metric measures luminance variation along the top fifth and outermost tenth on both sides.

| Target | Mean alignment | Lowest alignment | Largest share of cells below 50% agreement | Lowest edge luminance deviation |
| --- | ---: | ---: | ---: | ---: |
| 72 × 48 | 95.65% | 86.28% | 3.04% | 38.14 |
| 96 × 64 | 95.73% | 86.48% | 3.68% | 37.92 |

The supplement had no exact alias collisions against the pre-extension XL and Ultra vocabularies or the new riding and driving props. A future tokenizer can still prefer a longer phrase over an individual word.
