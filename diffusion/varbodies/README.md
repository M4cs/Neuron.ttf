# Animal faces from the trained noun field

This offline experiment projects 32 known frontal portraits onto the Wondercast coordinate system. The input is one decoded neural probability field. Geometry and ID selection are authored. The output contains only the projected head and transparency. It does not generate actions, infer gaze, merge a body or execute in the browser.

From the parent diffusion directory, NumPy is sufficient for the placement path.

```python
import varbodies as vb
from varbodies.field import load

lexicon, field = load()
noun = "fennec fox"
prob = field(vb.FACE_IDS[noun])
head = vb.place(prob, noun, 53, 22, radius=11, facing="left", scale=2)
joints = vb.anchors(noun, 53, 22)
assert head.shape == (128, 192, 17)
assert joints["neck"] == [53, 31]
```

For a batched estimate from `latent/varsemantic.py`, pass `fields[vb.FACE_IDS[noun]]` directly to `place`. Nouns are exact lowercase prompt names, their hyphenated slugs or integer field IDs. Unknown labels raise a key error. In particular, the old canonical dog and tiger fields depict full bodies. Breed names and large cat names stay distinct.

The input is normalized 64 × 96 × 17 probability data. Labels 0–15 use the shared palette and 16 denotes transparency. The eye midpoint maps to (x, y) on the 96 × 64 stage. Head width is 2 × radius + 1 at that scale. Above the eye line the projector preserves the width scale. Below it the vertical scale places the central chin just below the neck. At radius 11 the neck is (x, y + 9). The area filter integrates source probabilities before choosing modes. A right-facing request mirrors the frontal field. The 192 readout resolves the same field at a finer spacing.

Wondercast's existing face-to-neck offsets range from −3 to +3 horizontally and +4 to +8 vertically. Align the torso to the returned neck when using these heads. The tests below cover heads and target anchor coordinates only. A successful pose or physical contact still requires an integrated body test.

## Reproduction

From this folder run these commands with the local training workspace present.

```
python -B lineage.py
python -B freeze.py
python -B qa.py --torch
```

The first command audits Stable and the approved sources. The second checks the manually reviewed eye and jaw geometry on the frozen neural outputs. The third uses Pillow and NumPy to draw the QA grid. The optional PyTorch comparison replays the original CPU forward pass. The scripts assume Python 3.11+ with assertions enabled. See [sources](SOURCES.md) for paths and full notices.

## Checks

[QA grid](qa.png) shows the 96 crop on the left and 192 crop on the right. Blue guides indicate the eye line and orange guides mark the neck. Thin outlines can vanish at 96. [Measurements](qa.json) cover all 32 portraits at both scales.

* The CPU NumPy replay matched all 196,608 PyTorch labels. Maximum absolute probability error was 0.00000614.
* All 2,944 placements across 46 distinct face-center and facing combinations from 2,240 training rows passed. The tests check for dark mode labels (0 or 1) within one 96-scale cell of both eye guides, greater than half opaque mass at the neck, and a clear canvas edge. These are coarse checks of placement, independent of expression and anatomy.
* Horizontal mirror parity, unit probability mass and transparent input were also tested. Empty fields stay empty for every noun.
* Each scale has 32 distinct colored portraits. At 96 the panther, snow leopard and cheetah share an outer mask, leaving 30 unique silhouettes. At 192 all masks differ, but the snow leopard and cheetah masks differ by only nine cells. No independent-design generalization is measured.

Only the files in [include.txt](include.txt) belong in this private helper package. Keep the two full notices. No Stable assets, teacher targets or fitted weights are bundled here.
