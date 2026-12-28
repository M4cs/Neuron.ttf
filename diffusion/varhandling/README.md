# Varhandling

A project-original set of 528 body poses for independently composited portraits and objects. The **440 training rows** cover eleven silhouettes, eight actions and five authored poses. **88 held rows** use a sixth pose for every silhouette and action. The holdout tests pose registration. It does not test unseen designs or unseen actions.

![Held teacher registrations](showcase.png)

The sheet combines source body labels with separately predicted portraits, small sample objects and independent scene artwork. These are registration previews. They are not outputs sampled from a font. [All 88 held poses](held.png) use a flat background for closer inspection.

## Training API

The training path uses only NumPy and Pillow. From the diffusion directory run the following Python.

```python
import varhandling as vh
rows, layers = vh.load('train')
assert layers.shape == (440, 2, 128, 192)
example = vh.controls(action='eating', design='wizard', gesture=0)
back, front = vh.render(example)
assert example == rows[0]
```

- Use keys `action, gesture, design, color` with the existing factorized field teacher. Each silhouette has one natural coat color. Color is therefore confounded with design in this set. Expose other colors through independent transfers.
- Layer 0 contains the torso, clothing, tail, feet, arms, wrist and palm shapes behind the object. Layer 1 contains only the fingers or equivalent contact surfaces crossing in front of the object. Palette indices 0–15 match Unified. Index 16 is transparent. Scene art, object shapes, portraits, text and assigned noun IDs are absent from both layers.
- Compose the background, rear body, independent portrait, object, then front fingers. The portrait's 80×72 stamp starts at `face - [40,36]`. The 48×48 object stamp starts at `prop - [24,24]`. All landmarks use native top-left-origin pixel coordinates, in x,y order. Both stamp centers lie on a four-pixel grid. Neither stamp needs clipping.
- Each row has `face`, `prop`, `contact`, `contacts`, `contactMode`, `twoHands`, `split`, `id` and `anchors`. The primary fingertip point `contact` remains defined on release. The list `contacts` contains actual active fingertips only. There is one for extended one-handed poses, two for close grips and none after throwing. The open hand remains in the rear plane on release. Every `anchors` value is a pair. Use `mouth`, `neck`, `hip`, `nearShoulder`, `farShoulder`, `nearElbow`, `farElbow`, `nearGrip`, `farGrip`, `nearFoot`, `farFoot`, `contact` and `farContact` as auxiliary targets where helpful. The lip point approximates the leading edge of the portrait and is not a separate learned mouth.
- Body designs are wizard, robot, fox, rabbit, cat, red panda, toad, dog, bear, bird and pelican. The bird preview uses the kingfisher. The pelican body gives long-beaked portraits additional reach. Expressions, head dimensions and visibility differ across portrait variants. The robot's portrait is a visor, supported by the body socket.
- Actions are eating, holding, drinking, carrying, throwing, catching, reading and lifting. Motion is drawn from a shared authored side-facing skeleton. Arm sweeps, planted feet, robe pleats, chest, coat and feather contours change with the chosen form. The held gesture uses a forward lean and a planted lead foot. No tables, chairs or scenery are part of the training layers.

## Registration checks

All 528 paired arrays are distinct. Every rear silhouette is a single eight-connected component. No body ink reaches the frame edge. All 902 active fingertips hit both front ink and the matching preview prop. Every one of the 1,152 alternate portrait/body combinations has an overlapping attachment area. A connected silhouette does not establish anatomical realism. The grip fixtures are sized for these hands, so these checks alone cannot establish transfer.

A second check pairs 66 eating poses with all 12 training objects in the separately authored VarSnacks berry pilot. Both hands overlap in all 792 combinations. The visible fingers occlude 17.81% of the object on average, with a range of 12.08–25.10%. There are 157 nonzero mouth-landmark gaps. The mean across all pairings is 0.319 native pixels and the maximum is 4.243. The 132 held-pose pairs have 13 gaps. These measurements concern placement of source labels. They do not predict final decoder quality. Thin handles, narrow items and unusual silhouettes may miss the generic fingers, and a portrait can obscure part of an arm or lose detail during tile quantization.

## Learned correction

[The shared mask predictor](TRANSFER.md) is the preferred offline correction. It uses the object silhouette alone and reports side effects across all eight actions. The per-noun study below is an earlier placement baseline.

## Independent shape and alignment tests

The larger frozen VarSnacks bank has 43 nouns with three training designs and one held design per noun. The 129 training designs crossed with 66 eating poses yield 8,514 pairs in [snacks.json](snacks.json). Every pair touches at least one hand, and 8,322 touch both. Errors concentrate in tapered carrots, cucumbers and pizza slices.

The separate [registration pilot](registration.json) uses fixed object-center adjustments from the nine possible offsets of −4, 0 and +4 pixels on each axis. The loss rewards at least eight pixels of overlap per hand, a short mouth gap, and minimal intrusion into an area above and inward from the mouth. It penalizes displacement from the nominal center. The profile comes from body poses 0–4 only. The general and per-noun rules also use only training object silhouettes. The per-silhouette control sees each evaluated object's outline. This last control has access to held shapes during placement and is only a capacity diagnostic.

| Variant | Both hands | Mouth hit | Mouth gap, px | Object occluded |
|---|---:|---:|---:|---:|
| Center | 95.14% | 80.97% | 0.469 | 20.08% |
| One shared offset | 97.89% | 80.97% | 0.477 | 26.58% |
| One offset per noun | 100% | 81.18% | 0.358 | 23.76% |
| Observed silhouette | 100% | 91.12% | 0.147 | 22.19% |

These numbers use the 473 combinations of 43 held object designs and the held pose for each of 11 body types. The per-noun metadata `trainOnlyByNoun` is an optional additive offset to the eating prop center in native pixels. This is a placement study with known identities. No training rows were revised, and the native font has not applied these corrections.

## Provenance and reproduction

The four files `__init__.py`, `pose.py`, `art.py`, `ink.py` fully define the body labels. They are original procedural work for this experiment. No downloaded assets or third-party art enter the body generator. The native arrays are regenerated on demand. The train and test digests and source hashes are in [freeze.json](freeze.json).

The remaining Python scripts are offline checks. The CPU portrait preview reads the existing Wondercast roles checkpoint, the aviary and muzzles teachers, and the previously approved Varbodies field for the bear. The latter stems from Microsoft Fluent UI Emoji Flat and uses the legacy helper's normalization. Preserve the [Microsoft notice](notices/Fluent-LICENSE.txt) and [WordNet notice](notices/WordNet-LICENSE.txt) with those preview derivatives. See the existing [Varbodies ledger](../varbodies/SOURCES.md). Project-original sample props in `props.py` and test-design scenery from Wonderworld and Varweather are used only by preview and audit scripts. Neither is imported by the training API.

Run these commands from this directory in the existing CPU diffusion environment with local source checkpoints. The last three commands use VarSnacks. Only the first of those three needs its small rough berry pilot. The full bank has a separate report.

```powershell
python -B portraits.py
python -B display.py
python -B audit.py --check
python -B crosscheck.py --pilot
python -B crosscheck.py
python -B register.py
```

Private source inclusion is listed in [include.txt](include.txt). Exclude local portrait caches and scratch previews.

