# Varweather

Six original training environments for the offline Unified teacher. Each setting has four authored layouts. The first three are for training and the fourth is reserved for a design transfer check. Eight deterministic seeds per layout each receive two light treatments. The result is 192 seeded compositions and 384 native 192 × 128 frames. The palettes, image coordinates and training-row conventions follow Wonderworld.

[All 24 layouts](layouts.png) · [Daylight and sunset](lighting.png) · [Contact landmarks](contact.png)

| Setting | Training layouts | Held layout | Ground |
|---|---|---|---|
| snowy mountains | Glacial divide, Saddle pass, White needle | Sentinel crags | snow |
| desert | Sand bridge, Twin buttes, Golden erg | Split canyon | sand |
| forest | Cathedral grove, Forked oak, Birch lane | Fallen cedar | moss |
| meadow | Mill fields, Hawthorn bank, Orchard vale | Lonesome oak | grass |
| beach | Crescent cove, Twin islands, Tidal stacks | Lagoon mouth | sand |
| workshop | Joinery, Potting shed, Clock loft | Bookbinder | wood |

## Use

From the parent diffusion directory run this with the built data present.

```python
import varweather as vw
rows, images = vw.load("train")
assert images.shape == (288, 128, 192)
assert images.dtype.name == "uint8" and images.max() == 15
r = rows[0]
contact = vw.support(r, scale=2)["center"]
assert contact == [96, 104]
rgb = vw.PALETTE[images[0]]
```

* `load("test_design")` gives 96 held views. `load(None)` reads the entire corpus in ID order for auditing. Use only the train split for fitting. The split is assigned by layout in [plan.json](plan.json) before seed or light expansion.
* The row ID indexes the full array. Pair training rows and images by the local array index or by zipping them. Fields include the six canonical `setting` strings above, `prompt`, an expanded descriptive `caption`, `design`, `layout`, `source`, `split`, `variant`, `seed`, `tone`, `light`, anchors and image hash. Tone 0 is daylight and tone 1 is sunset. No optional foreground objects are supplied.
* The image uses the 16 opaque Unified ink labels. The public row coordinates refer to the 96 × 64 stage. `horizon` is the approximate far ground, waterline or wall/floor join. The contact anchors are (34, 52), (48, 52) and (62, 52). Metadata inside `features` uses 192 × 128 pixels. The safe strip [64, 102, 129, 107) is a half-open rectangle. Each render checks that the strip still matches the support layer after foreground details have been drawn. This verifies the floor beneath actors. Objects and contrast elsewhere may still affect actor visibility.
* The generator runs only while preparing training data. It does not run at font shaping time. These previews depict training inputs. The model's reconstruction and generation fidelity need separate measurements.

## Build and verify

From this directory run these commands with Python, Pillow and NumPy. The verified environment was Python 3.13.13, NumPy 2.3.4 and Pillow 13.0.0.

```
python -B build.py
python -B audit.py
python -B sheet.py
```

The builder checks the original split hash, draws the full schedule, validates the contact strip and compares any existing outputs byte-for-byte. It will stop before replacing a changed file. The audit verifies both split loads, frame digests, palette bounds, disjoint source identities and all pairwise distances. It also compares the built manifest to [freeze.json](freeze.json). [include.txt](include.txt) lists the portable source and QA set. The approximately 9.7 MB of regenerable arrays and rows under `out2x` stay local.

## Audit

All 384 frames and 192 seed IDs have disjoint training and held partitions. The 18 training layouts contribute 144 seeded compositions and the six held layouts contribute 48. Every seed occurs once under each light. Across all 73,536 unordered pairs, zero pairs changed fewer than 1% of raw labels. The nearest pair is workshop rows 331 and 333 at 10.89% different labels. Among the 27,648 training-to-held comparisons the minimum is 42.46%, rows 331 and 381.

Minimum label differences within each setting are reported below. The first comparison fixes the layout and light and changes the seed. The second compares training layouts with the held design.

| Setting | Same layout and light | Across split |
|---|---:|---:|
| snowy mountains | 36.94% | 46.16% |
| desert | 33.37% | 43.89% |
| forest | 51.86% | 59.61% |
| meadow | 38.94% | 49.73% |
| beach | 38.29% | 48.90% |
| workshop | 10.89% | 42.46% |

[Detailed report](audit.json) also measures Jaccard distance on the set of changed adjacent-label boundaries, distinguishing horizontal from vertical. This proxy is invariant to bijective palette permutations. Matched light pairs have median edge distance 7.79%, despite a median raw label change of 82.62%. Changing the seed while holding layout and light fixed gives median edge distance 82.06%. The measurement is sensitive to texture and single-cell shifts. It does not count independent designs or measure scene recognition. Workshop variations have the smallest changes because they retain fixed room geometry.

## Provenance and limits

The placement recipes and pixel paths were written for this study. The only inherited visual specification is Wonderworld's shared 16-color palette. No external illustrations, icon packs, reference photographs or pretrained generators were used. The QA sheets use Pillow's default text face outside the actual samples. No lettering is in the training arrays.

The [rock renderer](rock.py) constructs lit alpine ridges, layered fir boughs, falling snow, sandstone formations, dunes and ribbed cacti. The [green renderer](green.py) draws deciduous canopies, bark, shafts of light, flowers and farm features. The [coastal and interior renderer](edge.py) handles fronds, breakers, reflections, joinery, windows and furniture. They share the [integer drawing utilities](ink.py). Light pairs share the seed but may shift sun height and cloud occlusion. Each setting reuses drawing primitives across its four layouts. The test measures transfer between compositions of familiar motifs. It cannot demonstrate a new artist, an unseen category or general free-form language understanding.
