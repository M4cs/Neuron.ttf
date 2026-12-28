# VarSeat

A separate set of 44 project-original training poses and 11 held poses. The native 192×128 body labels contain **no mounts, heads, reins, saddles or other props**. The rider and carrier are independent factors, with fixed shared registration landmarks.

![Rider study](showcase.png)

These composites preview the source labels and independent portrait predictions. They do not show learned font output. See [all pose families](pilot.png) and [the fourteen held mount designs](held.png).

## Training

The training API depends on NumPy and Pillow. From the diffusion directory run the following.

```python
import varseat
rows, z = varseat.load('train')
assert z.shape == (44, 2, 128, 192)
r = varseat.controls(action='riding', design='wizard', gesture=0)
rear, front = varseat.render(r)
```

The key order is action, gesture, design and color. Action is always riding. The same eleven types and natural colors as Varhandling are available. Train on gestures 0–3, covering a steady seat, gallop, raised off-hand balance and a tucked pose. Gesture 4 is a held forward seat for each body type. This is a pose holdout within known body designs. IDs are global. Split rows retain the global ID. `load('test')` returns the held rows. `load('all')` regenerates all 55 pairs.

Both layers are uint8. Palette indices 0–15 use the Unified palette. Index 16 is transparent. In depth order use background, rear rider, independent mount, portrait and foreground rider. Rear includes the far leg and arm, torso and tail or cloak. Front includes the near leg crossing the mount, the grip and near arm. The external 72×64 portrait starts at `face - [36,32]`. Face coordinates are even native pixel values. The common seat, hand and foot anchors are `saddleBack = [96,70]`, `hand = [72,66]`, `foot = [92,94]`. Each is also present under `anchors` together with elbows, knees, grip points, hip and neck.

## QA

The four training files are `__init__.py`, `pose.py`, `art.py` and `ink.py`. The geometry, apparel and anatomy are original to this project. The drawing primitives and palette are shared with Varhandling. [freeze.json](freeze.json) records source, row, pixel and split digests.

[The audit](audit.json) checks the 55 paired layers for connectivity, frame clearance, distinctness and registration against all 56 Varmounts silhouettes. All 3,080 pairings cover the hand and foot across every pixel of each 5×5 contact window. At least 18 of 25 seat-window pixels overlap. All 154 pairings of held riders and held carriers are included. Across 6,720 combinations including portrait alternates the mount eye and its 5×5 neighborhood remain visible. These checks establish contact at the authored registration points. They do not establish biomechanical realism, successful inference on new poses or visibility after font compression. Large sleeves or plumes can still hide parts of the animal.

The preview-only scripts read Varmounts, Wonderworld and Varweather fixtures and CPU predictions from the existing Varhandling portrait helper. They use nearest-neighbor reduction from the native 80×72 crop. Preserve the [Microsoft](notices/Fluent-LICENSE.txt) and [WordNet](notices/WordNet-LICENSE.txt) notices for the normalized legacy bear preview, as described in the [portrait source ledger](../varbodies/SOURCES.md). All body-only training labels are independent of those preview sources.

Run inside this directory in the existing CPU project environment to reproduce the previews and validation.

```powershell
python -B preview.py
python -B showcase.py
python -B audit.py --check
```

The temporary head cache stays local. The private package files are enumerated in [include.txt](include.txt).

