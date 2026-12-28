# Wonderworld

An original indexed-pixel source set for the offline Unified landscape experiment. Every setting has six authored layout recipes, three lighting or atmospheric choices and 16 seeded variations. Each scene has two matched states with the optional object switched off or on. The paired states share every pixel outside the annotated optional layer. They also share the same seed at both resolutions. This generator runs during dataset preparation only.

| Setting | Optional object | Lighting or palette |
| --- | --- | --- |
| Deep space | Ringed planet | Violet, aqua, rose |
| Autumn Japanese village | Vermilion torii gate | Afternoon, sunset, moonlight |
| Tokyo at night | Crescent moon | Blue hour, midnight, neon dusk |
| Underwater reef | Sunken arch | Aquamarine, sunbeams, twilight |
| Floating citadel | Pale moon | Daylight, sunset, dawn |
| Pine mountain lake | Lake cabin | Daylight, sunset, moonlight |
| Rainy harbor | Moored sailboat | Dusk, night, overcast |

All paths, compositions and palette-index operations are original. No external media or pretrained image model supplied the artwork. Each source is a layout family sharing one renderer with the other layouts in that setting. This gives 42 layouts, 672 seeded variations before lighting, and **4,032 paired-resolution frames**. The split measures transfer across layouts within a setting. It cannot establish unseen artists, unseen categories or unconstrained language interpretation.

## Reproduce

From this directory run the following commands with Node and Python plus NumPy.

```powershell
node freeze.mjs
node build.mjs
python -B audit.py
node review.mjs
```

The first command verifies the immutable design assignment. The build checks the same schedule before drawing. On a sealed directory it validates input hashes and outputs. The review writes `artwork.png` in table order, one example per layout, and `pair-review.png` comparing optional-object states. The first four columns of the artwork sheet belong to training, the fifth to calibration and the last to evaluation.

`include.txt` lists the portable sources and reports. The `out2x` and `out` directories contain 146,401,283 bytes of regenerable local data. The native 192×128 and 96×64 raster passes evaluate paths directly on their respective grids. The latter disagrees with simple even-pixel decimation at 17.134% of labels. Both use the same 16 opaque Unified inks.

| Split | Layout indices | Layouts | Frames per resolution |
| --- | --- | ---: | ---: |
| train | 0, 1, 2, 3 | 28 | 2,688 |
| calibration | 4 | 7 | 672 |
| test_design | 5 | 7 | 672 |

## Python access

From the parent directory use the split-aware reader. The default verifies all sealed files and input paths. The `id` of a row indexes the full array, while position within a selected split indexes its returned array.

```python
import wonderworld as ww
rows, high = ww.load('train', scale=2)
small_rows, low = ww.load('train', scale=1)
assert high.shape == (2688, 128, 192)
assert [r['id'] for r in rows] == [r['id'] for r in small_rows]
parts, depth, prop = ww.layers('train', scale=2)
print(rows[0]['caption'], ww.support(rows[0], scale=2))
```

Use `ww.load(None)` to inspect the complete archive. Metadata fields `world`, `layout`, `tone`, `variant` and `prop` are the integer or Boolean controls. Human labels include `setting`, `design`, `light`, `object`, `prompt` and `caption`. The prop flag pairs absence and presence of the listed object, including its reflection when visible. The raw labels, source paint, masks and generated metadata are references for offline fitting and evaluation. An independent generation pass should never use target imagery, masks, hashes or target-specific feature coordinates.

Each `scenes.u8` file contains raw contiguous row-major arrays. `rows.jsonl` aligns with the frames. `layers.z` has independent zlib-compressed little-endian uint16 blocks indexed by each row's byte offset and length. Bits 0–5 encode the visible semantic part, bits 6–8 give the coarse depth class, and bit 9 identifies the optional object and its visible reflections. Class names appear in `plan.json`. The layers are categorical annotations for compositing. They are not metric 3D depth.

Nominal `anchors`, `floor`, `horizon` and `cx` use 96×64 coordinates. Detailed `features` use stage coordinates of 192×128. The safe rectangle suggests a placement area and may contain a small amount of foliage or coral. The source images draw no required actors. Use `ww.support(row, scale)` for pixel-aligned support positions. The audit adjusts 162 of 10,368 rounded support queries to avoid leaf or rain decoration and verifies ground at both scales. In space the coordinates indicate free drift, with no floor and a null horizon.

## Checks

The independent audit checks all 8,126,496 unordered full-frame pairs per resolution, including calibration and design holdouts. Every pair differs in at least 1% of palette labels. A fixed permutation divides labels into disjoint 96-position groups. At most 245 changes leave at least 11 of 256 high-resolution groups equal. At most 61 changes leave at least 3 of 64 low-resolution groups equal. Equal groups have identical fingerprints. All matching candidates are compared on the original labels, so fingerprint collisions cannot hide a positive.

Each of 2,016 paired controls changes at least 290 labels at 192 and 72 labels at 96. Colors, part labels and depth outside the optional mask match exactly. Mean within-layout label changes across all 16 variant pairs range from 28.4% in Tokyo to 50.6% on the reef at full resolution. The audit also reports coarse edge variation between adjacent tile histograms. Procedural texture and moving light can contribute to these changes. Distinct-frame counts are not design counts.

| Resolution | SHA-256 of scenes.u8 |
| --- | --- |
| 192×128 | `f628296550dabc062d5bc7a7803cea03172f9046d865b62d29e450ee6a43d7f8` |
| 96×64 | `7dbb03d7d96d9c90589a94d24bb015457004000c4d59d31bf5ecd3199550a708` |

