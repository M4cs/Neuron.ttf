# Varcast · original robot riders

A CPU-only procedural source for training and evaluating the joint foreground model. No rendered targets, drawing programs or lookup of a source record are required at font runtime. The source has six robot drawings and six motorcycle designs, each defined by fresh project-authored paths and articulated geometry. The generator uses the existing unibank 16 inks. There are no imported images or outside assets.

## Frozen design ledger

`plan.json` fixes four train and two held-out designs on each axis. `freeze.json` committed the cross-product groups before any augmentation. The selection digest is `45c86a3c24133a0b1267e04f2de34a1e8a7d5a7c63c78c09042b4710bcd45047`.

| Split | Pairs | Interpretation |
|---|---:|---|
| train | 12 | All four familiar bodies and chassis occur three times each |
| test_pair | 4 | Relay with scrambler, lens with cruiser, foundry with scooter, kestrel with dart |
| test_robot | 8 | Survey or kettle riding familiar machines |
| test_bike | 8 | Familiar rider on tourer or orbit |
| test_both | 4 | Neither source design appears in training |

Relay has a rectangular visor and trailing scarf. Lens is a spherical sensor with a coiled pack. Foundry is a heavy industrial chassis. Kestrel has a wedge helmet and winged shoulders. Survey is a binocular observer and Kettle is a boiler with a dial. The motorcycle families differ in axle positions, wheel sizes, frame engineering, body panels, seat heights, handlebar hard points and footpegs. The two held-out families are a luggage-equipped touring motorcycle and a hubless electric design.

Color, lean, articulation and mirror variants do not increase the original design count. Shared drawing primitives, limbs, controls and kinematics mean held-out designs are related to the training family. Keep robot riding at pine lake excluded from joint training when assessing that transfer. Backgrounds never enter the foreground generator.

## API

Import from the parent diffusion directory with Python 3.11, NumPy and Node 22 or later in PATH. The worker uses one persistent hidden Node process per Python process. `close()` retires it explicitly and process exit also closes it.

```python
import varcast as v
from varcast.contact import contact
row = dict(color="silver", paint=0, light="daylight", cx=52, cy=38,
           floor=60, view="profile", facing="left")
row.update(v.sample_controls(5))
robot, bike = v.TRAIN_PAIRS[0]
idx, parts, anchors = v.render(row, seed=5, robot=robot, bike=bike)
assert v.geometry(row, 5, robot, bike) == anchors
assert all(contact(parts, anchors).values())
v.close()
```

Supply both IDs explicitly for tests. Omitting IDs selects train-only designs. Only the five pose fields in `POSE_VALUES` vary when sampling controls. Explicit row values take precedence. Both arrays are uint8 [128,192], with 16 transparent in idx. In parts, 0 is clear, 1–14 are rider anatomy and 15–34 are gear. `PARTS` documents each ID. Anchors are in 96×64 coordinates. The 192×128 sampling grid is evaluated directly. Facing right mirrors geometry and masks. Low and high camera views are outside this version.

## Checks

```
node verify.mjs
node pilot.mjs
node audit.mjs
python -B sanity.py
```

The proof scripts write only to pilot/. Use the original sibling detailstudy and designstudy modules for raster primitives and the caststudy sheet helper for PNGs. The first proof shows one pairing per design at common silver, red paint, daylight and fixed pose. `pairs.png` shows all 36 combinations, ordered as the source ledger. `fit.png` illustrates the 12 allowed training pairs. Cream and ground stripes in those sheets are neutral display aids. Actual outputs are transparent.

The exhaustive controlled motion audit covered 36 pairings × 216 pose settings at fixed silver color, red bike, profile and daylight. All 7,776 samples satisfied all eleven visible-mask, contact and border checks. Every pair had 216 distinct indexed outputs with at least 121 distinct binary silhouettes. These are distinct byte patterns, not a claim about perceptually distinct poses. The Python smoke check replays 54 proof entries and their mirrored variants. Its ordered image-plus-part digest is `b6a7bd3e9edb49ce987b0e9737d2f49b12247356965b392497b49ba4e7c06505`.

The standalone `contact.py` tests four-neighbor adjacency within a ten-output-pixel radius of each grip, near peg and seat. The projected far foot can be obscured by the bike and is excluded. A knockout check on all 36 pairs erased each target grip, peg or seat in turn and eliminated the associated hit in all 144 tests. Contact measures adjacent projected labels. Independent model predictions or paired observations are needed to assess a generated image. Applying these tests to the source masks alone cannot establish generated contact or generalization.
